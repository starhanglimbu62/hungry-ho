from django.test import TestCase
from users.models import User  # Updated to use the swapped User model
from .models import Recipe, RecipeIngredient
from pantry.models import UserPantry, Ingredient
from .services import RecipeSuggestionService

class RecipeSuggestionServiceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.service = RecipeSuggestionService()

        # Create ingredients
        self.fish = Ingredient.objects.create(name="fish")
        self.chicken = Ingredient.objects.create(name="chicken")

        # Add fish to pantry
        UserPantry.objects.create(user=self.user, ingredient=self.fish, quantity=1)

        # Create recipes
        self.recipe_with_fish = Recipe.objects.create(name="Fish Curry", mood_category="happy", calories=200)
        self.recipe_with_chicken = Recipe.objects.create(name="Chicken Curry", mood_category="happy", calories=300)

        # Add ingredients to recipes
        RecipeIngredient.objects.create(recipe=self.recipe_with_fish, ingredient=self.fish, quantity=1)
        RecipeIngredient.objects.create(recipe=self.recipe_with_chicken, ingredient=self.chicken, quantity=1)

    def test_suggest_recipes_by_emotion_and_pantry(self):
        suggestions = self.service.suggest_recipes_by_emotion_and_pantry(self.user, "happy")
        self.assertEqual(len(suggestions), 1)
        self.assertEqual(suggestions[0]["recipe"].name, "Fish Curry")
