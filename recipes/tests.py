from django.test import TestCase
from users.models import User
from .models import Recipe, RecipeIngredient
from pantry.models import PantryItem, Ingredient
from .services import RecipeSuggestionService


class RecipeSuggestionServiceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.service = RecipeSuggestionService()

        self.fish = Ingredient.objects.create(name_english="fish", slug="fish-test")
        self.chicken = Ingredient.objects.create(name_english="chicken", slug="chicken-test")

        PantryItem.objects.create(user=self.user, ingredient=self.fish, quantity=1, unit="kg")

        self.recipe_with_fish = Recipe.objects.create(name="Fish Curry", emotion_tags="happy", calories=200)
        self.recipe_with_chicken = Recipe.objects.create(name="Chicken Curry", emotion_tags="happy", calories=300)

        RecipeIngredient.objects.create(recipe=self.recipe_with_fish, name="fish", quantity=1, unit="piece", order=0)
        RecipeIngredient.objects.create(recipe=self.recipe_with_chicken, name="chicken", quantity=1, unit="piece", order=0)

    def test_suggest_recipes_by_emotion_and_pantry(self):
        suggestions = self.service.suggest_recipes_by_emotion_and_pantry(self.user, "happy")
        self.assertEqual(len(suggestions), 1)
        self.assertEqual(suggestions[0]["recipe"].name, "Fish Curry")
        self.assertIn("fish", suggestions[0]["matching_ingredients"])
