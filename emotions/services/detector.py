"""Emotion detection service.

Pipeline:
1. Decode base64/image bytes.
2. Detect a face (OpenCV Haar cascade) and crop to the face.
3. Predict emotion with the local FER+ ONNX model when available.
4. Fall back to a lightweight OpenCV smile heuristic.
5. Fall back to a neutral default.

This keeps facial recognition fully local (no external API required) while
remaining safe to run when optional ML dependencies are missing.
"""

from __future__ import annotations

import base64
import binascii
import io
import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

try:
    from PIL import Image, UnidentifiedImageError
except Exception:  # pragma: no cover
    Image = None
    UnidentifiedImageError = Exception

try:
    import cv2
except Exception:  # pragma: no cover - depends on environment
    cv2 = None

try:
    import onnxruntime as ort
except Exception:  # pragma: no cover - optional dependency
    ort = None


EMOTION_LABELS = [
    "neutral",
    "happiness",
    "surprise",
    "sadness",
    "anger",
    "disgust",
    "fear",
    "contempt",
]

# Model sources. The first reachable source is used.
MODEL_URLS = [
    "https://github.com/onnx/models/raw/main/validated/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx",
    "https://github.com/onnx/models/raw/main/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx",
    "https://raw.githubusercontent.com/onnx/models/main/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx",
]


class EmotionDetectionError(ValueError):
    """Raised when the input image cannot be processed."""


@dataclass
class EmotionResult:
    emotion: str
    confidence: float
    face_detected: bool
    source: str

    def as_dict(self) -> dict:
        return {
            "emotion": self.emotion,
            "confidence": round(float(self.confidence), 3),
            "face_detected": self.face_detected,
            "source": self.source,
        }


def _clamp_confidence(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def decode_image_base64(image_base64: str) -> bytes:
    """Decode a base64 image payload (optionally a data URL)."""
    if not image_base64 or not isinstance(image_base64, str):
        raise EmotionDetectionError("image_base64 is required")

    payload = image_base64.strip()
    if "," in payload and payload.lower().startswith("data:"):
        payload = payload.split(",", 1)[1]

    # Add padding if missing.
    padding = (-len(payload)) % 4
    if padding:
        payload += "=" * padding

    try:
        data = base64.b64decode(payload, validate=False)
    except (binascii.Error, ValueError) as exc:
        raise EmotionDetectionError("Invalid base64 image data") from exc

    if not data:
        raise EmotionDetectionError("Empty image payload")
    # Basic size guard (10MB)
    if len(data) > 10 * 1024 * 1024:
        raise EmotionDetectionError("Image is too large (max 10MB)")
    return data


def _load_image_gray(image_bytes: bytes):
    """Load image bytes into a grayscale numpy array."""
    if Image is None or np is None:
        raise EmotionDetectionError("Image processing dependencies are not installed (Pillow/numpy)")
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("L")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise EmotionDetectionError("Unsupported or corrupted image") from exc

    arr = np.array(image)
    if arr.size == 0:
        raise EmotionDetectionError("Image contains no data")
    return arr


def detect_face(gray) -> tuple[Optional[tuple[int, int, int, int]], int]:
    """Return (largest_face_box, face_count). Box is x,y,w,h."""
    if cv2 is None:
        return None, 0
    try:
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(cascade_path)
        if detector.empty():
            return None, 0
        faces = detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(48, 48),
        )
    except Exception:
        logger.exception("Face detection failed")
        return None, 0

    if len(faces) == 0:
        return None, 0
    # largest face
    x, y, w, h = max(faces, key=lambda r: r[2] * r[3])
    return (int(x), int(y), int(w), int(h)), int(len(faces))


def _crop_face(gray, face: Optional[tuple[int, int, int, int]]):
    if not face:
        return gray
    x, y, w, h = face
    # add a small margin for better FER+ performance
    margin = int(0.15 * max(w, h))
    x1 = max(0, x - margin)
    y1 = max(0, y - margin)
    x2 = min(gray.shape[1], x + w + margin)
    y2 = min(gray.shape[0], y + h + margin)
    cropped = gray[y1:y2, x1:x2]
    return cropped if cropped.size else gray


class FERPlusModel:
    """Lazy-loaded FER+ ONNX model for facial emotion recognition."""

    def __init__(self, model_path: Optional[str] = None):
        import os

        default_dir = os.path.join(os.path.dirname(__file__), "..", "models")
        # Prefer Django-configured path when available.
        try:
            from django.conf import settings  # type: ignore

            configured = getattr(settings, "EMOTION_MODEL_PATH", None)
            base_dir = getattr(settings, "BASE_DIR", None)
            if configured:
                model_path = model_path or str(configured)
            elif base_dir:
                default_dir = os.path.join(str(base_dir), "emotions", "models")
        except Exception:
            pass

        self.model_path = model_path or os.path.abspath(os.path.join(default_dir, "emotion-ferplus-8.onnx"))
        self._session = None
        self._input_name = None

    @property
    def is_runtime_available(self) -> bool:
        return ort is not None and cv2 is not None

    def _ensure_model(self) -> bool:
        import os
        import urllib.request

        if os.path.exists(self.model_path):
            return True
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        for url in MODEL_URLS:
            try:
                logger.info("Downloading FER+ emotion model from %s", url)
                urllib.request.urlretrieve(url, self.model_path)
                if os.path.exists(self.model_path) and os.path.getsize(self.model_path) > 1024:
                    return True
            except Exception:
                logger.warning("Could not download emotion model from %s", url)
        return os.path.exists(self.model_path)

    def load(self) -> bool:
        if self._session is not None:
            return True
        if not self.is_runtime_available:
            return False
        if not self._ensure_model():
            return False
        try:
            self._session = ort.InferenceSession(
                self.model_path,
                providers=["CPUExecutionProvider"],
            )
            self._input_name = self._session.get_inputs()[0].name
            return True
        except Exception:
            logger.exception("Failed to load FER+ ONNX model")
            self._session = None
            return False

    def predict(self, face_gray) -> Optional[EmotionResult]:
        if not self.load() or self._session is None or np is None or cv2 is None:
            return None
        try:
            resized = cv2.resize(face_gray, (64, 64), interpolation=cv2.INTER_AREA)
            arr = resized.astype(np.float32)
            # FER+ expects pixel values in [0, 255] for the common onnx model.
            if arr.max() <= 1.0:
                arr = arr * 255.0
            tensor = arr[np.newaxis, np.newaxis, :, :]
            outputs = self._session.run(None, {self._input_name: tensor})
            logits = np.array(outputs[0]).reshape(-1)
            exps = np.exp(logits - np.max(logits))
            probs = exps / exps.sum()
            idx = int(np.argmax(probs))
            label = EMOTION_LABELS[idx] if idx < len(EMOTION_LABELS) else "neutral"
            confidence = _clamp_confidence(float(probs[idx]))
            return EmotionResult(
                emotion=label.capitalize(),
                confidence=confidence,
                face_detected=True,
                source="ferplus-onnx",
            )
        except Exception:
            logger.exception("FER+ prediction failed")
            return None


_model: Optional[FERPlusModel] = None


def get_model() -> FERPlusModel:
    global _model
    if _model is None:
        _model = FERPlusModel()
    return _model


def _heuristic_predict(face_gray, face_detected: bool) -> EmotionResult:
    """Simple OpenCV fallback: smile detection -> Happiness, else Neutral."""
    if cv2 is None:
        return EmotionResult("Neutral", 0.5, face_detected, "default")

    try:
        smile_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_smile.xml"
        )
        if smile_cascade.empty():
            return EmotionResult("Neutral", 0.55, face_detected, "face-detected" if face_detected else "default")

        # Smile detection works better on the lower part of the face.
        h, w = face_gray.shape[:2]
        lower_face = face_gray[int(h * 0.45):h, :]
        smiles = smile_cascade.detectMultiScale(
            lower_face,
            scaleFactor=1.7,
            minNeighbors=22,
            minSize=(25, 25),
        )
        if len(smiles) > 0:
            confidence = min(0.9, 0.6 + 0.05 * len(smiles))
            return EmotionResult("Happiness", confidence, face_detected, "opencv-heuristic")
    except Exception:
        logger.exception("Heuristic emotion detection failed")

    if face_detected:
        return EmotionResult("Neutral", 0.6, True, "face-detected")
    return EmotionResult("Neutral", 0.5, False, "default")


def analyze_emotion(image_base64: str) -> EmotionResult:
    """Analyze a base64-encoded image and return the detected emotion."""
    image_bytes = decode_image_base64(image_base64)
    gray = _load_image_gray(image_bytes)

    face, face_count = detect_face(gray)
    face_crop = _crop_face(gray, face)
    face_detected = face is not None

    # Prefer ML model when available.
    model = get_model()
    prediction = model.predict(face_crop)
    if prediction is not None:
        prediction.face_detected = face_detected or face_count > 0
        # If no face was detected, lower confidence slightly to be honest.
        if not prediction.face_detected:
            prediction.confidence = _clamp_confidence(prediction.confidence * 0.85)
            prediction.source = f"{prediction.source}+no-face"
        return prediction

    # Heuristic fallback.
    result = _heuristic_predict(face_crop, face_detected)
    if face_count > 1:
        # keep result but note multiple faces in logs only
        logger.info("Multiple faces detected (%s); used largest face", face_count)
    return result
