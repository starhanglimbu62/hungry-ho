from .models import Recipe, RecipeIngredient
from pantry.models import UserPantry
from users.models import UserProfile
from rest_framework.exceptions import APIException

EMOTION_TO_CATEGORY = {
    "happy": "energizing",
    "sad": "comfort",
    "angry": "calming",
    "neutral": "balanced",
}

class RecipeSuggestionService:
    def get_pantry_ingredients(self, user):
        """Fetch all ingredients available in the user's pantry."""
        return list(UserPantry.objects.filter(user=user).values_list('ingredient__name', flat=True))

    def get_suggestions(self, user, emotion, cuisine=None):
        """Suggest recipes based on user's pantry and detected emotion."""
        try:
            pantry_items = list(UserPantry.objects.filter(user=user).values_list('ingredient__id', flat=True))
            if not pantry_items:
                return []  # No suggestions if pantry is empty

            recipes = Recipe.objects.filter(mood_category=EMOTION_TO_CATEGORY.get(emotion, "balanced"))
            
            # Filter recipes by cuisine if specified
            if cuisine:
                recipes = recipes.filter(cuisine=cuisine)
                
            suggestions = []
            for recipe in recipes:
                required_ingredients = list(RecipeIngredient.objects.filter(recipe=recipe).values_list('ingredient__id', flat=True))
                print(f"DEBUG: Recipe: {recipe.name}, Required Ingredients: {required_ingredients}, Pantry Ingredients: {pantry_items}")
                if set(required_ingredients).issubset(set(pantry_items)):
                    suggestions.append({
                        "recipe": recipe,
                        "required_ingredients": required_ingredients,
                        "pantry_ingredients": pantry_items
                    })
                else:
                    print(f"Skipping recipe {recipe.name} due to missing ingredients")
            return suggestions[:5]
        except Exception as e:
            raise APIException(str(e))

    def suggest_recipes_by_emotion_and_pantry(self, user, emotion, cuisine=None):
        """Suggest recipes based on pantry ingredients and user emotion."""
        try:
            pantry_items = list(UserPantry.objects.filter(user=user).values_list('ingredient__id', flat=True))
            if not pantry_items:
                return []  # No suggestions if pantry is empty

            recipes = Recipe.objects.filter(mood_category=EMOTION_TO_CATEGORY.get(emotion, "balanced"))
            
            # Filter recipes by cuisine if specified
            if cuisine:
                recipes = recipes.filter(cuisine=cuisine)
                
            suggestions = []
            for recipe in recipes:
                required_ingredients = list(RecipeIngredient.objects.filter(recipe=recipe).values_list('ingredient__id', flat=True))
                print(f"DEBUG: Recipe: {recipe.name}, Required Ingredients: {required_ingredients}, Pantry Ingredients: {pantry_items}")
                if set(required_ingredients).issubset(set(pantry_items)):
                    suggestions.append({
                        "recipe": recipe,
                        "required_ingredients": required_ingredients,
                        "pantry_ingredients": pantry_items
                    })
                else:
                    print(f"Skipping recipe {recipe.name} due to missing ingredients")
            return suggestions[:5]
        except Exception as e:
            raise APIException(str(e))

class EatOutSuggestionService:
    # Placeholder for external API integration (e.g., Yelp)
    def get_suggestions(self, emotion, location='Nepal'):
        # Mock data for now
        return [{"name": "Local Restaurant", "rating": 4.5, "location": location}]