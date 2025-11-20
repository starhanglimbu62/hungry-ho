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
    def get_suggestions(self, user, emotion):
        try:
            profile = UserProfile.objects.get(user=user)
            pantry_items = list(UserPantry.objects.filter(user=user).values_list('ingredient__id', flat=True))
            recipes = Recipe.objects.filter(mood_category=EMOTION_TO_CATEGORY.get(emotion, "balanced"))
            if profile.health_goals and "weight_loss" in profile.health_goals:
                recipes = recipes.filter(calories__lt=500)
            suggestions = []
            for recipe in recipes:
                required_ingredients = list(RecipeIngredient.objects.filter(recipe=recipe).values_list('ingredient__id', flat=True))
                # Only suggest recipes where every required ingredient is available in the user's pantry
                if required_ingredients:
                    if set(required_ingredients).issubset(set(pantry_items)):
                        suggestions.append(recipe)
            return suggestions[:5]
        except Exception as e:
            raise APIException(str(e))

class EatOutSuggestionService:
    # Placeholder for external API integration (e.g., Yelp)
    def get_suggestions(self, emotion, location='Nepal'):
        # Mock data for now
        return [{"name": "Local Restaurant", "rating": 4.5, "location": location}]