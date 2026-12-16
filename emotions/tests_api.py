import base64

from django.test import TestCase


class EmotionsApiTest(TestCase):
    def test_analyze_emotion_missing_payload(self):
        resp = self.client.post('/api/emotions/analyze/', data='{}', content_type='application/json')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('image_base64', resp.json().get('error', ''))

    def test_analyze_emotion_returns_result(self):
        # tiny jpeg base64 to simulate an image payload
        img_bytes = base64.b64decode(
            b'/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDAREAAhEBAxEB/8QAFwABAQEBAAAAAAAAAAAAAAAAAAECA//EABUBAQEAAAAAAAAAAAAAAAAAAAAB/9oADAMBAAIQAxAAAAGf/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPwB//8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAgEBPwB//8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAwEBPwB//9k='
        )
        b64 = base64.b64encode(img_bytes).decode('ascii')
        resp = self.client.post(
            '/api/emotions/analyze/',
            data='{"image_base64": "%s"}' % b64,
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('emotion', data)
        self.assertIn('confidence', data)
