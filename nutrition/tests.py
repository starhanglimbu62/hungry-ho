"""
Unit tests for MealPlanGenerator and related APIs.
Run with: python manage.py test nutrition.tests
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from datetime import date, timedelta
import json

from nutrition.services.mealplan_generator import MealPlanGenerator
from nutrition.models import MealPlan, Meal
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

        Recipe.objects.create(name='Breakfast Test', meal_type='breakfast', calories=250, carbs=40, protein=8, fat=5)
        Recipe.objects.create(name='Lunch Test', meal_type='lunch', calories=450, carbs=60, protein=15, fat=12)
        Recipe.objects.create(name='Dinner Test', meal_type='dinner', calories=400, carbs=55, protein=20, fat=10)

    def test_generator_initialization(self):
        gen = MealPlanGenerator(user=self.user)
        self.assertEqual(gen.user, self.user)

    def test_generate_without_persistence(self):
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(start_date=date.today(), days=2, meals_per_day=2, persist=False)
        self.assertIn('plan', result)
        self.assertIn('mealplan_id', result)
        self.assertIsNone(result['mealplan_id'])
        self.assertEqual(len(result['plan']), 2)
        self.assertEqual(len(result['plan'][0]['meals']), 2)

    def test_generate_with_persistence(self):
        gen = MealPlanGenerator(user=self.user)
        start_date = date.today()
        result = gen.generate(start_date=start_date, days=3, meals_per_day=2, persist=True)
        self.assertIsNotNone(result['mealplan_id'])
        mealplan = MealPlan.objects.get(id=result['mealplan_id'])
        self.assertEqual(mealplan.user, self.user)
        self.assertEqual(mealplan.start_date, start_date)
        self.assertEqual(mealplan.days.count(), 3)
        self.assertEqual(Meal.objects.filter(meal_plan_day__meal_plan=mealplan).count(), 6)

    def test_meal_type_rotation(self):
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(start_date=date.today(), days=1, meals_per_day=3, persist=False)
        meal_types = [m['meal_type'] for m in result['plan'][0]['meals']]
        self.assertEqual(meal_types, ['breakfast', 'lunch', 'dinner'])

    def test_recipe_selection(self):
        for i in range(3):
            Recipe.objects.create(name=f'Lunch Recipe {i}', meal_type='lunch', calories=300 + i * 10, carbs=50, protein=10, fat=5)
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(start_date=date.today(), days=2, meals_per_day=1, persist=False)
        recipes = [m['recipe'] for day in result['plan'] for m in day['meals']]
        self.assertEqual(len(recipes), 2)
        for recipe in recipes:
            self.assertIsInstance(recipe, Recipe)

    def test_date_incrementing(self):
        start_date = date(2025, 11, 25)
        gen = MealPlanGenerator(user=self.user)
        result = gen.generate(start_date=start_date, days=4, meals_per_day=1, persist=False)
        dates = [day['date'] for day in result['plan']]
        self.assertEqual(dates, [start_date + timedelta(days=i) for i in range(4)])


class MealPlanAPITestCase(TestCase):
    """Test MealPlan API endpoints."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='apitest', email='api@example.com', password='apipass')
        for i, meal_type in enumerate(['breakfast', 'lunch', 'dinner']):
            Recipe.objects.create(name=f'{meal_type.capitalize()} Recipe {i}', meal_type=meal_type, calories=200 + i * 50, carbs=40 + i * 5, protein=10 + i * 2, fat=5 + i)

    def test_generate_endpoint_unauthorized(self):
        response = self.client.post('/api/mealplans/generate/', data=json.dumps({'days': 3}), content_type='application/json')
        self.assertIn(response.status_code, [401, 403])

    def test_generate_endpoint_authorized(self):
        self.client.login(username='apitest', password='apipass')
        payload = json.dumps({'start_date': date.today().isoformat(), 'days': 2, 'meals_per_day': 2})
        response = self.client.post('/api/mealplans/generate/', data=payload, content_type='application/json')
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.assertIn('days', data)
        self.assertEqual(len(data['days']), 2)

    def test_generate_invalid_date_format(self):
        self.client.login(username='apitest', password='apipass')
        payload = json.dumps({'start_date': 'invalid-date', 'days': 3, 'meals_per_day': 2})
        response = self.client.post('/api/mealplans/generate/', data=payload, content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_generate_invalid_days(self):
        self.client.login(username='apitest', password='apipass')
        payload = json.dumps({'start_date': date.today().isoformat(), 'days': 31, 'meals_per_day': 2})
        response = self.client.post('/api/mealplans/generate/', data=payload, content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_list_meal_plans_user_isolation(self):
        self.client.login(username='apitest', password='apipass')
        MealPlanGenerator(user=self.user).generate(start_date=date.today(), days=2, meals_per_day=2, persist=True)

        other_user = User.objects.create_user(username='other', email='other@example.com', password='other')
        MealPlanGenerator(user=other_user).generate(start_date=date.today(), days=2, meals_per_day=2, persist=True)

        response = self.client.get('/api/mealplans/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        items = data if isinstance(data, list) else data.get('results', [])
        for plan in items:
            self.assertEqual(plan['user'], self.user.id)
