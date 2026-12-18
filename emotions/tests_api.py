import base64, io
from django.test import TestCase
from PIL import Image
import numpy as np


class EmotionsApiTest(TestCase):
    def _make_image_base64(self):
        img = Image.fromarray(np.full((64, 64, 3), 180, dtype=np.uint8), mode='RGB')
        buf = io.BytesIO()
        img.save(buf, format='JPEG')
        return base64.b64encode(buf.getvalue()).decode('ascii')

    def test_analyze_emotion_missing_payload(self):
        resp = self.client.post('/api/emotions/analyze/', data='{}', content_type='application/json')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('image_base64', resp.json().get('error', ''))

    def test_analyze_emotion_returns_result(self):
        resp = self.client.post(
            '/api/emotions/analyze/',
            data='{"image_base64": "%s"}' % self._make_image_base64(),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('emotion', data)
        self.assertIn('confidence', data)
