from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .utils import generate_email_token

User = get_user_model()


class AuthOnboardIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_confirm_onboard_flow(self):
        # Create an inactive user (simulating registration)
        user = User.objects.create(username='intuser', email='int@example.com', is_active=False)
        user.set_password('password123')
        user.save()

        # Generate email confirmation token and call confirm endpoint
        token = generate_email_token(user)
        url = reverse('api-confirm-email') + f'?token={token}'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertTrue(user.email_confirmed)

        # Create token and authenticate
        token_obj, _ = Token.objects.get_or_create(user=user)
        auth_client = APIClient()
        auth_client.credentials(HTTP_AUTHORIZATION=f'Token {token_obj.key}')

        # Post onboarding data
        onboarding_data = {
            'height_cm': '170.0',
            'current_weight_kg': '70.0',
            'age': 30,
            'gender': 'male',
            'activity_level': 'moderate',
            'primary_goal': 'maintain',
            'diet_type': 'omnivore',
            'budget_level': 'medium',
            'cooking_skill': 'intermediate',
            'meal_count_per_day': 3,
        }

        resp = auth_client.post('/api/users/onboard/', onboarding_data, format='json')
        self.assertIn(resp.status_code, (200, 201))

        user.refresh_from_db()
        self.assertTrue(user.is_setup_complete)
        # Ensure macro targets were set (if macro calculator ran)
        self.assertIsNotNone(getattr(user, 'target_calories', None))