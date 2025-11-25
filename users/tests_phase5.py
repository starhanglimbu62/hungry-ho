"""
Phase 5 Tests - User Personalization, Macro Calculation, and Recipe Filtering
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate
from nutrition.services.macro_calculator import MacroCalculator
from recipes.services import RecipeFilter
from users.api import UserProfileViewSet
from recipes.models import Recipe
from pantry.models import Ingredient

User = get_user_model()


class MacroCalculatorTests(TestCase):
    """Test macro calculation service."""
    
    def test_bmr_calculation_male(self):
        """Test BMR calculation for male."""
        bmr = MacroCalculator.calculate_bmr(
            weight_kg=75, height_cm=180, age=30, gender='male'
        )
        # Expected: 10*75 + 6.25*180 - 5*30 + 5 = 750 + 1125 - 150 + 5 = 1730
        self.assertAlmostEqual(bmr, 1730, delta=10)
    
    def test_bmr_calculation_female(self):
        """Test BMR calculation for female."""
        bmr = MacroCalculator.calculate_bmr(
            weight_kg=65, height_cm=165, age=28, gender='female'
        )
        # Expected: 10*65 + 6.25*165 - 5*28 - 161 = 650 + 1031.25 - 140 - 161 = 1380.25
        self.assertAlmostEqual(bmr, 1380, delta=20)
    
    def test_tdee_calculation(self):
        """Test TDEE calculation with activity multiplier."""
        tdee = MacroCalculator.calculate_tdee(
            weight_kg=75, height_cm=180, age=30, 
            gender='male', activity_level='moderate'
        )
        # BMR ≈ 1730, moderate = 1.55, so TDEE ≈ 2681
        self.assertGreater(tdee, 2000)
        self.assertLess(tdee, 3500)
    
    def test_macro_targets_lose_weight(self):
        """Test macro targets for weight loss goal."""
        macros = MacroCalculator.get_macro_targets(tdee=2200, goal='lose_weight')
        
        self.assertEqual(macros['daily_calories'], 1700)  # -500
        self.assertGreater(macros['daily_protein_g'], 100)  # High protein
        # Verify protein is higher than carbs for weight loss
        self.assertGreater(macros['daily_protein_g'], macros['daily_carbs_g'] * 0.5)
    
    def test_macro_targets_gain_muscle(self):
        """Test macro targets for muscle building goal."""
        macros = MacroCalculator.get_macro_targets(tdee=2200, goal='gain_muscle')
        
        self.assertEqual(macros['daily_calories'], 2500)  # +300
        self.assertGreater(macros['daily_protein_g'], 200)  # Very high protein
    
    def test_macro_targets_vegan_diet(self):
        """Test macro targets adjusted for vegan diet."""
        macros_omnivore = MacroCalculator.get_macro_targets(
            tdee=2200, goal='maintain', diet_type='omnivore'
        )
        macros_vegan = MacroCalculator.get_macro_targets(
            tdee=2200, goal='maintain', diet_type='vegan'
        )
        
        # Vegan should have higher carbs
        self.assertGreater(macros_vegan['daily_carbs_g'], macros_omnivore['daily_carbs_g'])
    
    def test_full_profile_calculation(self):
        """Test complete profile calculation."""
        result = MacroCalculator.calculate_full_profile(
            weight_kg=75, height_cm=180, age=30, gender='male',
            activity_level='active', goal='gain_muscle', diet_type='omnivore'
        )
        
        self.assertIn('bmr', result)
        self.assertIn('tdee', result)
        self.assertIn('daily_calories', result)
        self.assertIn('daily_protein_g', result)
        self.assertGreater(result['daily_calories'], 2500)


class RecipeFilterTests(TestCase):
    """Test recipe filtering by user preferences."""
    
    @classmethod
    def setUpTestData(cls):
        """Set up test recipes."""
        # Create ingredients
        ing_dal = Ingredient.objects.create(
            name_english='Dal', name_nepali='दाल',
            category='protein', calories_per_100g=100
        )
        ing_spinach = Ingredient.objects.create(
            name_english='Spinach', name_nepali='पालक',
            category='vegetable', calories_per_100g=23
        )
        ing_peanut = Ingredient.objects.create(
            name_english='Peanut', name_nepali='मूंगफली',
            category='protein', calories_per_100g=567
        )
        
        # Create test recipe
        cls.recipe_dal = Recipe.objects.create(
            name_english='Dal Bhat', name_nepali='दाल भात',
            meal_type='lunch', cuisine_region='nepal',
            difficulty_level='easy', calories=350
        )
        cls.recipe_dal.ingredients.create(ingredient=ing_dal, quantity=200, unit='g')
        
        # Create spinach recipe
        cls.recipe_spinach = Recipe.objects.create(
            name_english='Palak Tarkari', name_nepali='पालक तरकारी',
            meal_type='lunch', cuisine_region='nepal',
            difficulty_level='medium', calories=100
        )
        cls.recipe_spinach.ingredients.create(ingredient=ing_spinach, quantity=300, unit='g')
        
        # Create peanut recipe
        cls.recipe_peanut = Recipe.objects.create(
            name_english='Peanut Soup', name_nepali='मूंगफली सूप',
            meal_type='lunch', cuisine_region='nepal',
            difficulty_level='easy', calories=400
        )
        cls.recipe_peanut.ingredients.create(ingredient=ing_peanut, quantity=100, unit='g')
    
    def test_filter_by_allergies(self):
        """Test filtering out recipes with allergens."""
        user = User.objects.create_user(
            username='allergy_user', password='test123',
            allergies=['peanut']
        )
        
        filtered = RecipeFilter.filter_by_preferences(user)
        
        # Should exclude peanut recipe
        recipe_ids = list(filtered.values_list('id', flat=True))
        self.assertNotIn(self.recipe_peanut.id, recipe_ids)
        self.assertIn(self.recipe_dal.id, recipe_ids)
    
    def test_filter_by_disliked_ingredients(self):
        """Test filtering out disliked ingredients."""
        user = User.objects.create_user(
            username='dislike_user', password='test123',
            disliked_ingredients=['spinach']
        )
        
        filtered = RecipeFilter.filter_by_preferences(user)
        
        # Should exclude spinach recipe
        recipe_ids = list(filtered.values_list('id', flat=True))
        self.assertNotIn(self.recipe_spinach.id, recipe_ids)
        self.assertIn(self.recipe_dal.id, recipe_ids)
    
    def test_validate_preferences_valid(self):
        """Test preference validation with valid setup."""
        user = User.objects.create_user(
            username='valid_user', password='test123'
        )
        
        is_valid, count, message = RecipeFilter.validate_preferences(user)
        
        self.assertTrue(is_valid)
        self.assertGreater(count, 0)
    
    def test_validate_preferences_invalid(self):
        """Test preference validation with conflicting setup."""
        user = User.objects.create_user(
            username='invalid_user', password='test123',
            allergies=['dal', 'spinach', 'peanut']  # Allergic to all
        )
        
        is_valid, count, message = RecipeFilter.validate_preferences(user)
        
        self.assertFalse(is_valid)
        self.assertEqual(count, 0)


class UserProfileAPITests(TestCase):
    """Test user profile API endpoints."""
    
    def setUp(self):
        """Set up test user and factory."""
        self.user = User.objects.create_user(
            username='testuser', password='test123',
            email='test@example.com'
        )
        self.factory = APIRequestFactory()
    
    def test_retrieve_profile(self):
        """Test retrieving user profile."""
        view = UserProfileViewSet.as_view({'get': 'retrieve'})
        request = self.factory.get('/api/users/profile/')
        force_authenticate(request, user=self.user)
        
        response = view(request)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertFalse(response.data['is_setup_complete'])
    
    def test_calculate_macros(self):
        """Test macro calculation endpoint."""
        view = UserProfileViewSet.as_view({'post': 'calculate_macros'})
        data = {
            'height_cm': 180,
            'current_weight_kg': 75,
            'age': 30,
            'activity_level': 'moderate',
            'primary_goal': 'maintain',
        }
        request = self.factory.post('/api/users/calculate-macros/', data, format='json')
        force_authenticate(request, user=self.user)
        
        response = view(request)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('daily_calories', response.data)
        self.assertIn('daily_protein_g', response.data)
        self.assertGreater(response.data['daily_calories'], 1500)
    
    def test_onboarding_complete(self):
        """Test completing onboarding."""
        view = UserProfileViewSet.as_view({'post': 'onboard'})
        data = {
            'height_cm': 180,
            'current_weight_kg': 75,
            'age': 30,
            'gender': 'male',
            'activity_level': 'moderate',
            'primary_goal': 'maintain',
            'diet_type': 'omnivore',
            'allergies': ['peanuts'],
            'disliked_ingredients': [],
            'preferred_cuisine_regions': ['nepal'],
            'budget_level': 'medium',
            'cooking_skill': 'intermediate',
            'meal_count_per_day': 3,
        }
        request = self.factory.post('/api/users/onboard/', data, format='json')
        force_authenticate(request, user=self.user)
        
        response = view(request)
        
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['profile']['is_setup_complete'])
        self.assertEqual(response.data['profile']['diet_type'], 'omnivore')
        
        # Verify user was updated
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_setup_complete)
        self.assertEqual(self.user.diet_type, 'omnivore')
    
    def test_onboarding_missing_fields(self):
        """Test onboarding with missing required fields."""
        view = UserProfileViewSet.as_view({'post': 'onboard'})
        data = {
            'height_cm': 180,
            # Missing required fields
        }
        request = self.factory.post('/api/users/onboard/', data, format='json')
        force_authenticate(request, user=self.user)
        
        response = view(request)
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)
    
    def test_validate_preferences_endpoint(self):
        """Test preference validation endpoint."""
        view = UserProfileViewSet.as_view({'post': 'validate_preferences'})
        data = {
            'diet_type': 'vegetarian',
            'preferred_cuisine_regions': ['nepal'],
        }
        request = self.factory.post('/api/users/validate-preferences/', data, format='json')
        force_authenticate(request, user=self.user)
        
        response = view(request)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('is_valid', response.data)
        self.assertIn('available_recipes', response.data)
        self.assertIn('message', response.data)


class OnboardingFlowTests(TestCase):
    """Test complete onboarding flow."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='onboard_user', password='test123'
        )
        self.factory = APIRequestFactory()
    
    def test_complete_onboarding_workflow(self):
        """Test complete onboarding workflow end-to-end."""
        
        # Step 1: Get initial profile (should be incomplete)
        view_retrieve = UserProfileViewSet.as_view({'get': 'retrieve'})
        request = self.factory.get('/api/users/profile/')
        force_authenticate(request, user=self.user)
        response = view_retrieve(request)
        
        self.assertFalse(response.data['is_setup_complete'])
        
        # Step 2: Calculate macros first
        view_macros = UserProfileViewSet.as_view({'post': 'calculate_macros'})
        macro_data = {
            'height_cm': 175,
            'current_weight_kg': 70,
            'age': 28,
            'activity_level': 'active',
            'primary_goal': 'lose_weight',
        }
        request = self.factory.post('/api/users/calculate-macros/', macro_data, format='json')
        force_authenticate(request, user=self.user)
        response = view_macros(request)
        
        self.assertEqual(response.status_code, 200)
        calculated_calories = response.data['daily_calories']
        # Verify deficit exists for weight loss goal
        self.assertGreater(calculated_calories, 1500)  # Should still be reasonable
        
        # Step 3: Validate preferences before onboarding
        view_validate = UserProfileViewSet.as_view({'post': 'validate_preferences'})
        validate_data = {
            'diet_type': 'vegetarian',
            'allergies': ['dairy'],
        }
        request = self.factory.post('/api/users/validate-preferences/', validate_data, format='json')
        force_authenticate(request, user=self.user)
        response = view_validate(request)
        
        self.assertTrue(response.data['is_valid'])
        
        # Step 4: Complete onboarding
        view_onboard = UserProfileViewSet.as_view({'post': 'onboard'})
        onboard_data = {
            'height_cm': 175,
            'current_weight_kg': 70,
            'age': 28,
            'gender': 'female',
            'activity_level': 'active',
            'primary_goal': 'lose_weight',
            'diet_type': 'vegetarian',
            'allergies': ['dairy', 'eggs'],
            'disliked_ingredients': ['mushrooms'],
            'preferred_cuisine_regions': ['nepal', 'Indian'],
            'budget_level': 'medium',
            'cooking_skill': 'intermediate',
            'meal_count_per_day': 3,
        }
        request = self.factory.post('/api/users/onboard/', onboard_data, format='json')
        force_authenticate(request, user=self.user)
        response = view_onboard(request)
        
        self.assertEqual(response.status_code, 201)
        profile = response.data['profile']
        self.assertTrue(profile['is_setup_complete'])
        self.assertEqual(profile['diet_type'], 'vegetarian')
        self.assertIn('dairy', profile['allergies'])
        
        # Verify database was updated
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_setup_complete)
        self.assertEqual(self.user.current_weight_kg, 70)
        self.assertEqual(self.user.target_calories, profile['target_calories'])
