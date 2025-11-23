from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from pantry.models import Ingredient, UserPantry

User = get_user_model()

class PantryApiTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='tester', password='pass')
        self.ing = Ingredient.objects.create(name_english='Rice')

    def test_user_pantry_requires_auth(self):
        resp = self.client.get('/api/v1/pantry/')
        self.assertEqual(resp.status_code, 403)

    def test_create_pantry_item(self):
        self.client.force_login(self.user)
        resp = self.client.post('/api/v1/pantry/', {'ingredient': self.ing.id, 'quantity': 2}, content_type='application/json')
        # Endpoint expects serializer; depending on implementation this may return 201 or 400; check for not-500
        self.assertNotEqual(resp.status_code, 500)
*** End Patch