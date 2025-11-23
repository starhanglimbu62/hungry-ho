from django.test import TestCase, Client
from recipes.models import Recipe

class RecipesApiTest(TestCase):
    def setUp(self):
        self.client = Client()
        Recipe.objects.create(name_english='Test Dal Bhat', slug='test-dal-bhat', calories=500)

    def test_recipes_list(self):
        resp = self.client.get('/api/v1/recipes/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIsInstance(data, list)
        self.assertTrue(len(data) >= 1)
*** End Patch