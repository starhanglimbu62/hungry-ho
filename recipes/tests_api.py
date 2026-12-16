from django.test import TestCase

from recipes.models import Recipe


class RecipesApiTest(TestCase):
    def setUp(self):
        Recipe.objects.create(name='Test Dal Bhat', calories=500, meal_type='lunch')

    def test_recipes_list(self):
        resp = self.client.get('/api/recipes/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        # DRF pagination may return dict with results
        items = data['results'] if isinstance(data, dict) and 'results' in data else data
        self.assertIsInstance(items, list)
        self.assertTrue(len(items) >= 1)
