import os
import sys
import urllib.request
import hashlib
import numpy as np
from PIL import Image
import io
import cv2

# Optional import - onnxruntime may be unavailable at runtime
try:
    import onnxruntime as ort
except Exception:
    ort = None

MODEL_URLS = [
    # Primary (previous): github raw (may 404 if upstream reorganized)
    "https://github.com/onnx/models/raw/main/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx",
    # Raw.githubusercontent alternative
    "https://raw.githubusercontent.com/onnx/models/main/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx",
]
MODEL_FILENAME = "emotion-ferplus-8.onnx"
DEFAULT_MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
DEFAULT_MODEL_PATH = os.path.join(DEFAULT_MODEL_DIR, MODEL_FILENAME)

# FER+ labels from model zoo
EMOTION_LABELS = [
    'neutral', 'happiness', 'surprise', 'sadness',
    'anger', 'disgust', 'fear', 'contempt'
]


class EmotionModel:
    """ONNX-based emotion recognition wrapper.

    - Downloads model file automatically into `emotions/models/` if missing.
    - Uses OpenCV Haar cascades to detect the largest face; if not found, uses whole image.
    - Runs inference with onnxruntime and returns top emotion+confidence.

    This class is defensive: if onnxruntime or other deps are missing it will indicate not available.
    """

    def __init__(self, model_path: str = None):
        self.model_path = model_path or DEFAULT_MODEL_PATH
        self.session = None
        self.input_name = None
        self.output_name = None

    def available(self) -> bool:
        return ort is not None and os.path.exists(self.model_path)

    def ensure_model(self, force_download=False) -> bool:
        # Create models dir
        if not os.path.exists(DEFAULT_MODEL_DIR):
            os.makedirs(DEFAULT_MODEL_DIR, exist_ok=True)

        if os.path.exists(self.model_path) and not force_download:
            return True

        # Attempt to download model from a list of candidate URLs
        for url in MODEL_URLS:
            try:
                print(f"Attempting to download emotion model from {url} to {self.model_path}")
                urllib.request.urlretrieve(url, self.model_path)
                print("Download succeeded")
                return True
            except Exception as e:
                print(f"Download attempt failed for {url}: {e}")

        # If automatic download fails, explain how to manually provide the model
        print("Automatic model download failed. To enable local ONNX inference, manually place the file at:", self.model_path)
        print("You can download a suitable FER+ ONNX model from the ONNX Model Zoo and save it as 'emotion-ferplus-8.onnx' in the 'emotions/models/' directory.")
        return False

    def load(self) -> bool:
        if ort is None:
            print("onnxruntime not available in environment")
            return False

        if not os.path.exists(self.model_path):
            ok = self.ensure_model()
            if not ok:
                return False

        try:
            self.session = ort.InferenceSession(self.model_path, providers=['CPUExecutionProvider'])
            # introspect names
            inputs = self.session.get_inputs()
            outputs = self.session.get_outputs()
            if len(inputs):
                self.input_name = inputs[0].name
            if len(outputs):
                self.output_name = outputs[0].name
            return True
        except Exception as e:
            print(f"Failed to create ONNX runtime session: {e}")
            self.session = None
            return False

    def _detect_face(self, image_np_gray: np.ndarray):
        # Use OpenCV Haar cascades for face detection
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            cascade = cv2.CascadeClassifier(cascade_path)
            faces = cascade.detectMultiScale(image_np_gray, scaleFactor=1.1, minNeighbors=5, minSize=(48, 48))
            if len(faces) == 0:
                return None
            # choose largest face
            faces = sorted(faces, key=lambda r: r[2] * r[3], reverse=True)
            return faces[0]
        except Exception:
            return None

    def _preprocess(self, image_bytes: bytes):
        # Load image with PIL, convert to grayscale
        img = Image.open(io.BytesIO(image_bytes)).convert('L')  # L = grayscale
        # Convert to numpy
        arr = np.array(img)
        # Detect face
        face = self._detect_face(arr)
        if face is not None:
            x, y, w, h = face
            arr = arr[y:y + h, x:x + w]
        # Resize to 64x64
        arr = cv2.resize(arr, (64, 64), interpolation=cv2.INTER_AREA)
        # Convert to float32 and normalize to [0,1]
        arr = arr.astype(np.float32) / 255.0
        # The FER+ model expects NCHW, single channel
        input_tensor = arr[np.newaxis, np.newaxis, :, :]
        return input_tensor

    def predict(self, image_bytes: bytes):
        if not self.session:
            ok = self.load()
            if not ok:
                return None

        try:
            inp = self._preprocess(image_bytes)
            print(f"[DEBUG] Input shape: {inp.shape}, min: {np.min(inp):.3f}, max: {np.max(inp):.3f}, mean: {np.mean(inp):.3f}")
            ort_inputs = {self.input_name: inp}
            outputs = self.session.run(None, ort_inputs)
            print(f"[DEBUG] Raw outputs count: {len(outputs)}, output[0] shape: {outputs[0].shape}")
            # The model returns logits for 8 classes
            logits = outputs[0]
            print(f"[DEBUG] Logits: {logits}")
            # convert to probabilities
            exps = np.exp(logits - np.max(logits))
            probs = exps / exps.sum(axis=1, keepdims=True)
            print(f"[DEBUG] Probabilities: {probs[0]}")
            top_idx = int(np.argmax(probs[0]))
            emotion = EMOTION_LABELS[top_idx]
            confidence = float(probs[0][top_idx])
            print(f"[DEBUG] Top emotion: {emotion} (idx={top_idx}) with confidence: {confidence}")
            return {'emotion': emotion.capitalize(), 'confidence': round(confidence, 3)}
        except Exception as e:
            print(f"EmotionModel prediction failed: {e}")
            import traceback
            traceback.print_exc()
            return None


# Convenience singleton
_default_model = None


def get_default_model():
    global _default_model
    if _default_model is None:
        _default_model = EmotionModel()
    return _default_model
