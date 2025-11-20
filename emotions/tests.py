# backend/emotions/tests.py
from django.test import TestCase
from .services import OpenCVEmotionService
import base64

class EmotionServiceTest(TestCase):
    def test_process_base64_image(self):
        # Sample base64 (replace with real test image base64)
        with open("path/to/test_image.jpg", "rb") as img_file:
            test_base64 = base64.b64encode(img_file.read()).decode('utf-8')
        service = OpenCVEmotionService()
        result = service.process_base64_image(test_base64)
        self.assertIn("emotion", result)
        self.assertIn("confidence", result)
        self.assertGreater(result["confidence"], 0)

    # Similar test for process_image_from_url