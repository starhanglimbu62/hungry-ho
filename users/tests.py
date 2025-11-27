from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


class OnboardingFlowTest(TestCase):
    """Test the 7-step multi-step onboarding form."""
    
    def setUp(self):
        """Create a test user."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.onboard_url = reverse('onboard')
    
    def test_onboarding_page_loads(self):
        """Test that onboarding page requires login."""
        response = self.client.get(self.onboard_url)
        self.assertEqual(response.status_code, 302)  # Redirect to login
        
        # Login and try again
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.onboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'app/onboard.html')
    
    def test_onboarding_form_submission(self):
        """Test submitting the complete onboarding form."""
        self.client.login(username='testuser', password='testpass123')
        
        # Submit the form with all required fields
        form_data = {
            'gender': 'male',
            'age': '28',
            'height_cm': '175.5',
            'current_weight_kg': '75.0',
            'activity_level': 'moderate',
            'primary_goal': 'maintain',
            'diet_type': 'omnivore',
            'allergies': 'peanuts,shellfish,custom allergy',
            'favorite_foods': 'chicken,rice,pasta,custom food',
        }
        
        response = self.client.post(self.onboard_url, form_data, follow=True)
        
        # Should redirect to home after completion
        self.assertEqual(response.status_code, 200)
        
        # Refresh user from database
        self.user.refresh_from_db()
        
        # Verify all fields were saved
        self.assertEqual(self.user.gender, 'male')
        self.assertEqual(self.user.age, 28)
        self.assertEqual(self.user.height_cm, 175.5)
        self.assertEqual(self.user.current_weight_kg, 75.0)
        self.assertEqual(self.user.activity_level, 'moderate')
        self.assertEqual(self.user.primary_goal, 'maintain')
        self.assertEqual(self.user.diet_type, 'omnivore')
        
        # Verify allergies were saved (as list)
        self.assertIn('peanuts', self.user.allergies)
        self.assertIn('shellfish', self.user.allergies)
        self.assertIn('custom allergy', self.user.allergies)
        
        # Verify favorite foods were saved (as list)
        self.assertIn('chicken', self.user.favorite_foods)
        self.assertIn('rice', self.user.favorite_foods)
        self.assertIn('pasta', self.user.favorite_foods)
        self.assertIn('custom food', self.user.favorite_foods)
        
        # Verify setup is complete
        self.assertTrue(self.user.is_setup_complete)
    
    def test_favorite_foods_field_exists(self):
        """Test that the User model has favorite_foods field."""
        self.assertTrue(hasattr(self.user, 'favorite_foods'))
        
        # Test setting and retrieving favorite foods
        self.user.favorite_foods = ['chicken', 'rice', 'vegetables']
        self.user.save()
        
        self.user.refresh_from_db()
        self.assertEqual(self.user.favorite_foods, ['chicken', 'rice', 'vegetables'])
    
    def test_allergies_field(self):
        """Test that allergies are properly stored."""
        self.client.login(username='testuser', password='testpass123')
        
        form_data = {
            'gender': 'female',
            'age': '25',
            'height_cm': '165',
            'current_weight_kg': '60',
            'activity_level': 'light',
            'primary_goal': 'lose_weight',
            'diet_type': 'vegetarian',
            'allergies': 'peanuts,tree nuts',
            'favorite_foods': 'vegetables,fruits',
        }
        
        response = self.client.post(self.onboard_url, form_data, follow=True)
        
        self.user.refresh_from_db()
        self.assertEqual(self.user.diet_type, 'vegetarian')
        self.assertIn('peanuts', self.user.allergies)
        self.assertIn('tree nuts', self.user.allergies)
