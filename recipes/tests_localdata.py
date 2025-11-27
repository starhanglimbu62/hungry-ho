from django.test import TestCase, Client


class LocalRecipesViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_home_renders_with_local_data(self):
        # Ensure home index works using the local dataset
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        # Home page displays a random sample of recipes - check for any recipe content
        # Check that the page contains recipe-related content
        self.assertContains(response, 'Featured Recipes')
        # Since homepage uses random.sample(), just verify page structure exists
        self.assertContains(response, 'View Recipe')

    def test_view_meal_renders_details(self):
        # Use one of the sample ids present in data/local_recipes.json
        response = self.client.get('/recipes/meal/ind_026/')
        self.assertEqual(response.status_code, 200)
        # Should include the recipe name in the details page
        self.assertContains(response, 'Uttapam')
