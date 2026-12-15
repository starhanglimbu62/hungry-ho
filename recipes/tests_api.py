from django.test import TestCase

from recipes.models import Recipe
from users.models import User


class RecipesApiTest(TestCase):
    def setUp(self):
        Recipe.objects.create(name='Test Dal Bhat', calories=500, meal_type='lunch', emotion_tags='happy')

    def test_recipes_list(self):
        resp = self.client.get('/api/recipes/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        items = data['results'] if isinstance(data, dict) and 'results' in data else data
        self.assertIsInstance(items, list)
        self.assertTrue(len(items) >= 1)

    def test_recipe_suggestions_public_emotion_filter(self):
        resp = self.client.get('/api/recipes/suggestions/?emotion=happy')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('data', data)
        self.assertGreaterEqual(data['count'], 1)


class SavedRecipeModelSmokeTest(TestCase):
    def test_saved_recipe_unique_constraint_import(self):
        # Smoke test to ensure model module is importable in this test context.
        from recipes.models import SavedRecipe  # noqa: F401
        self.assertTrue(True)
