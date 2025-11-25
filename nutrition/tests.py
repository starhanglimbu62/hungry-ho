"""
Unit tests for MealPlanGenerator and related APIs.
Run with: python manage.py test nutrition.tests
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from datetime import date, timedelta
import json

from nutrition.services.mealplan_generator import MealPlanGenerator
from nutrition.models import MealPlan, MealPlanDay, Meal
from recipes.models import Recipe


User = get_user_model()


class MealPlanGeneratorTestCase(TestCase):
    """Test MealPlanGenerator functionality."""

    def setUp(self):
        """Create test user and recipes."""
        self.user = User.objects.create_user(
            username='testgen',
            email='testgen@example.com',
            password='testpass'
        )

        # Create test recipes with different meal types
        self.breakfast_recipe = Recipe.objects.create(
            name_english='Breakfast Test',
            meal_type='breakfast',
            recipe_type='breakfast',
            slug='breakfast-test',
            calories=250,
            carbs_g=40,
            protein_g=8,
            fat_g=5,
        )

        self.lunch_recipe = Recipe.objects.create(
            name_english='Lunch Test',
            meal_type='lunch',
            recipe_type='lunch',
            slug='lunch-test',
            calories=450,
            carbs_g=60,
            protein_g=15,
            fat_g=12,
        )

        self.dinner_recipe = Recipe.objects.create(
            name_english='Dinner Test',
            meal_type='dinner',
            recipe_type='dinner',
            slug='dinner-test',
            calories=400,
            carbs_g=55,
            protein_g=20,
            fat_g=10,
        )

    def test_generator_initialization(self):
        """Test that generator initializes with a user."""
        gen = MealPlanGenerator(user=self.user)
        self.assertEqual(gen.user, self.user)

    def test_generate_without_persistence(self):
        """Test generating a plan without saving to DB."""
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(
            start_date=date.today(),
            days=2,
            meals_per_day=2,
            persist=False
        )

        self.assertIn('plan', result)
        self.assertIn('mealplan_id', result)
        self.assertIsNone(result['mealplan_id'])

        # Check plan structure
        plan = result['plan']
        self.assertEqual(len(plan), 2)
        self.assertEqual(len(plan[0]['meals']), 2)

    def test_generate_with_persistence(self):
        """Test generating a plan with DB persistence."""
        gen = MealPlanGenerator(user=self.user)
        start_date = date.today()
        result = gen.generate(
            start_date=start_date,
            days=3,
            meals_per_day=2,
            persist=True
        )

        # Verify result
        self.assertIn('plan', result)
        self.assertIn('mealplan_id', result)
        self.assertIsNotNone(result['mealplan_id'])

        # Verify DB entries
        mealplan = MealPlan.objects.get(id=result['mealplan_id'])
        self.assertEqual(mealplan.user, self.user)

        days = mealplan.days.all()
        self.assertEqual(len(days), 3)

        # Verify meals
        all_meals = Meal.objects.filter(meal_plan_day__meal_plan=mealplan)
        self.assertEqual(all_meals.count(), 6)  # 3 days × 2 meals

    def test_meal_type_rotation(self):
        """Test that meal types rotate correctly."""
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(
            start_date=date.today(),
            days=1,
            meals_per_day=3,
            persist=False
        )

        meals = result['plan'][0]['meals']
        meal_types = [m['meal_type'] for m in meals]

        # Should follow MEAL_TYPES order
        self.assertEqual(meal_types, ['breakfast', 'lunch', 'dinner'])

    def test_recipe_selection(self):
        """Test that generator selects recipes correctly."""
        # Create multiple lunch recipes
        lunch_recipes = []
        for i in range(3):
            recipe = Recipe.objects.create(
                name_english=f'Lunch Recipe {i}',
                meal_type='lunch',
                recipe_type='lunch',
                slug=f'lunch-recipe-{i}',
                calories=300 + i * 10,
                carbs_g=50,
                protein_g=10,
                fat_g=5,
            )
            lunch_recipes.append(recipe)

        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(
            start_date=date.today(),
            days=2,
            meals_per_day=1,
            persist=False
        )

        # Get all recipes from the plan
        recipes = [m['recipe'] for day in result['plan'] for m in day['meals']]

        # Should have 2 recipes (one per day)
        self.assertEqual(len(recipes), 2)

        # All should be valid Recipe objects
        for recipe in recipes:
            self.assertIsInstance(recipe, Recipe)

    def test_date_incrementing(self):
        """Test that days increment correctly."""
        start_date = date(2025, 11, 25)
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(
            start_date=start_date,
            days=4,
            meals_per_day=1,
            persist=False
        )

        dates = [day['date'] for day in result['plan']]
        expected_dates = [
            start_date,
            start_date + timedelta(days=1),
            start_date + timedelta(days=2),
            start_date + timedelta(days=3),
        ]

        self.assertEqual(dates, expected_dates)


class MealPlanAPITestCase(TestCase):
    """Test MealPlan API endpoints."""

    def setUp(self):
        """Set up test client and users."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='apitest',
            email='api@example.com',
            password='apipass'
        )

        # Create test recipes
        for i, meal_type in enumerate(['breakfast', 'lunch', 'dinner']):
            Recipe.objects.create(
                name_english=f'{meal_type.capitalize()} Recipe {i}',
                meal_type=meal_type,
                recipe_type=meal_type,
                slug=f'{meal_type}-{i}',
                calories=200 + i * 50,
                carbs_g=40 + i * 5,
                protein_g=10 + i * 2,
                fat_g=5 + i,
            )

    def test_generate_endpoint_unauthorized(self):
        """Test that unauthenticated users cannot access generate endpoint."""
        response = self.client.post(
            '/api/mealplans/generate/',
            data=json.dumps({'days': 3}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_generate_endpoint_authorized(self):
        """Test generating meal plan via API."""
        self.client.login(username='apitest', password='apipass')

        payload = json.dumps({
            'start_date': date.today().isoformat(),
            'days': 2,
            'meals_per_day': 2
        })

        response = self.client.post(
            '/api/mealplans/generate/',
            data=payload,
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.assertIn('days', data)
        self.assertEqual(len(data['days']), 2)

    def test_generate_invalid_date_format(self):
        """Test API error handling for invalid date format."""
        self.client.login(username='apitest', password='apipass')

        payload = json.dumps({
            'start_date': 'invalid-date',
            'days': 3,
            'meals_per_day': 2
        })

        response = self.client.post(
            '/api/mealplans/generate/',
            data=payload,
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)

    def test_generate_invalid_days(self):
        """Test API validation for days parameter."""
        self.client.login(username='apitest', password='apipass')

        # Days > 30
        payload = json.dumps({
            'start_date': date.today().isoformat(),
            'days': 31,
            'meals_per_day': 2
        })

        response = self.client.post(
            '/api/mealplans/generate/',
            data=payload,
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)

    def test_list_meal_plans_user_isolation(self):
        """Test that users only see their own meal plans."""
        self.client.login(username='apitest', password='apipass')

        # Create a meal plan for this user
        gen = MealPlanGenerator(user=self.user)
        gen.generate(
            start_date=date.today(),
            days=2,
            meals_per_day=2,
            persist=True
        )

        # Create another user and their meal plan
        other_user = User.objects.create_user(
            username='other',
            email='other@example.com',
            password='other'
        )
        other_gen = MealPlanGenerator(user=other_user)
        other_gen.generate(
            start_date=date.today(),
            days=2,
            meals_per_day=2,
            persist=True
        )

        # Get meal plans as apitest user
        response = self.client.get('/api/mealplans/')
        self.assertEqual(response.status_code, 200)

        data = response.json()
        # Should only see apitest's plan(s)
        if isinstance(data, list):
            for plan in data:
                self.assertEqual(plan['user'], self.user.id)
