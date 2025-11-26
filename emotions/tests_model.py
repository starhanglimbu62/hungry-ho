import base64
import os
from django.test import TestCase
from django.conf import settings


class EmotionModelTests(TestCase):
    def test_model_available_and_predict(self):
        """Basic smoke test for EmotionModel (will skip if onnxruntime or model missing).

        The test will load a small example image shipped with tests (if present) and assert the API returns a JSON payload.
        """
        from .model import get_default_model
        model = get_default_model()

        # check availability
        if not model.load():
            self.skipTest('ONNX model or runtime not available')

        # Use a tiny sample image (blank) to exercise path
        img = open(os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png'), 'rb').read()
        out = model.predict(img)
        self.assertIsNotNone(out)
        self.assertIn('emotion', out)
        self.assertIn('confidence', out)
