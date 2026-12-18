from django.test import TestCase

from .services.detector import get_model


class EmotionModelTests(TestCase):
    def test_model_loads_or_skips_cleanly(self):
        """Smoke test: model loader should not crash; prediction is optional in CI/dev."""
        model = get_model()
        loaded = model.load()
        if not loaded:
            self.skipTest("FER+ model/runtime not available in this environment")

        # Minimal 64x64 grayscale input
        import numpy as np

        face = np.zeros((64, 64), dtype=np.uint8)
        result = model.predict(face)
        self.assertIsNotNone(result)
        data = result.as_dict()
        self.assertIn("emotion", data)
        self.assertIn("confidence", data)
