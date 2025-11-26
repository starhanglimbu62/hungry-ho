import json
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from unittest.mock import patch, MagicMock


@override_settings(GOOGLE_CLIENT_ID='test-client-123')
class GoogleSignInTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch('urllib.request.urlopen')
    def test_valid_token_succeeds(self, mock_urlopen):
        info = {
            'email': 'alice@example.com',
            'email_verified': 'true',
            'aud': 'test-client-123',
            'iss': 'https://accounts.google.com',
        }

        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps(info).encode('utf-8')
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        resp = self.client.post('/api/auth/google/', {'id_token': 'valid-token'}, format='json')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('token', data)
        self.assertIn('user', data)

    @patch('urllib.request.urlopen')
    def test_invalid_audience_rejected(self, mock_urlopen):
        info = {
            'email': 'bob@example.com',
            'email_verified': 'true',
            'aud': 'other-client',
            'iss': 'https://accounts.google.com',
        }

        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps(info).encode('utf-8')
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        resp = self.client.post('/api/auth/google/', {'id_token': 'bad-aud'}, format='json')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertIn('error', data)

    @patch('urllib.request.urlopen')
    def test_unverified_email_rejected(self, mock_urlopen):
        info = {
            'email': 'carol@example.com',
            'email_verified': 'false',
            'aud': 'test-client-123',
            'iss': 'https://accounts.google.com',
        }

        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps(info).encode('utf-8')
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        resp = self.client.post('/api/auth/google/', {'id_token': 'unverified'}, format='json')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertIn('error', data)
