import base64
import io

from django.test import TestCase
from PIL import Image
import numpy as np

from .services.detector import EmotionDetectionError, analyze_emotion, decode_image_base64


class EmotionDetectorServiceTest(TestCase):
    def _image_b64(self):
        img = Image.fromarray(np.full((64, 64, 3), 180, dtype=np.uint8), mode="RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        return base64.b64encode(buf.getvalue()).decode("ascii")

    def test_decode_image_base64_rejects_invalid_payload(self):
        with self.assertRaises(EmotionDetectionError):
            decode_image_base64("not-base64")

    def test_analyze_emotion_returns_structured_result(self):
        result = analyze_emotion(self._image_b64()).as_dict()
        self.assertIn("emotion", result)
        self.assertIn("confidence", result)
        self.assertIn("face_detected", result)
        self.assertIn("source", result)
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"], 1.0)
