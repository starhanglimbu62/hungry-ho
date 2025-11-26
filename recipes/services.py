from typing import List, Optional

from recipes.models import Recipe


class RecipeDiscoveryEngine:
    """Minimal recipe discovery engine.

    - filters recipes by meal_type, cuisine_region, and simple keywords
    - designed as a small, testable utility to be improved later
    """

    def __init__(self, queryset=None):
        self.queryset = queryset if queryset is not None else Recipe.objects.all()

    def find(self, meal_type: Optional[str] = None, cuisine_region: Optional[str] = None, keywords: Optional[List[str]] = None):
        qs = self.queryset
        if meal_type:
            qs = qs.filter(meal_type=meal_type)
        if cuisine_region:
            qs = qs.filter(cuisine_region__iexact=cuisine_region)
        if keywords:
            for kw in keywords:
                qs = qs.filter(name_english__icontains=kw) | qs.filter(name_nepali__icontains=kw)
        return qs.distinct()[:50]
from .models import Recipe, RecipeIngredient
from pantry.models import PantryItem
from rest_framework.exceptions import APIException


class RecipeSuggestionService:
    """Suggest recipes based on user's pantry contents.

    This is a simple utility that finds recipes whose required ingredients
    are all present in the user's pantry (exact-match). It's a conservative
    starting implementation and can be extended to allow substitutions.
    """

    def get_pantry_ingredient_ids(self, user):
        return list(PantryItem.objects.filter(user=user).values_list('ingredient__id', flat=True))

    def get_suggestions(self, user, cuisine_region: str = None, limit: int = 5):
        try:
            pantry_item_ids = set(self.get_pantry_ingredient_ids(user))
            if not pantry_item_ids:
                return []

            recipes = Recipe.objects.all()
            if cuisine_region:
                recipes = recipes.filter(cuisine_region__iexact=cuisine_region)

            suggestions = []
            for recipe in recipes:
                required_ids = set(recipe.ingredients.values_list('ingredient__id', flat=True))
                if required_ids and required_ids.issubset(pantry_item_ids):
                    suggestions.append({'recipe': recipe, 'required_ingredients': list(required_ids)})
                if len(suggestions) >= limit:
                    break

            return suggestions
        except Exception as e:
            raise APIException(str(e))


class EatOutSuggestionService:
    # Placeholder for external API integration (e.g., Yelp)
    def get_suggestions(self, location='Nepal'):
        # Mock data for now
        return [{"name": "Local Restaurant", "rating": 4.5, "location": location}]


class RecipeFilter:
    """Filter recipes based on user dietary, allergy, and preference constraints."""
    
    @staticmethod
    def filter_by_preferences(user):
        """
        Get recipes matching user's dietary + taste preferences.
        
        Filtering logic:
        1. Diet type (vegetarian, vegan, etc.)
        2. Allergies (exclude recipes with allergens)
        3. Disliked ingredients
        4. Cooking difficulty matches skill level
        5. Preferred cuisines (if any - optional, don't exclude if not matching)
        
        Args:
            user: User instance with preferences
            
        Returns:
            QuerySet of Recipe objects matching user preferences
        """
        from django.db.models import Q
        
        qs = Recipe.objects.all()
        
        # 1. Filter by diet type (if recipe_type is set)
        if hasattr(user, 'diet_type') and user.diet_type:
            diet_filters = RecipeFilter._get_diet_filters(user.diet_type)
            if diet_filters and Recipe.objects.filter(recipe_type__isnull=False).exclude(recipe_type='').exists():
                qs = qs.exclude(**diet_filters)
        
        # 2. Filter out recipes with user's allergies
        if hasattr(user, 'allergies') and user.allergies:
            for allergen in user.allergies:
                # Exclude recipes that contain this allergen
                qs = qs.exclude(
                    Q(ingredients__ingredient__name_english__icontains=allergen) |
                    Q(ingredients__ingredient__name_nepali__icontains=allergen)
                )
        
        # 3. Filter out disliked ingredients
        if hasattr(user, 'disliked_ingredients') and user.disliked_ingredients:
            for ingredient in user.disliked_ingredients:
                qs = qs.exclude(
                    Q(ingredients__ingredient__name_english__icontains=ingredient) |
                    Q(ingredients__ingredient__name_nepali__icontains=ingredient)
                )
        
        # 4. Filter by cooking skill (if difficulty_level is set)
        if hasattr(user, 'cooking_skill') and user.cooking_skill:
            difficulty_map = {
                'beginner': ['easy'],
                'intermediate': ['easy', 'medium'],
                'advanced': ['easy', 'medium', 'hard'],
            }
            allowed_difficulties = difficulty_map.get(user.cooking_skill, ['easy', 'medium'])
            # Only filter if recipes have difficulty set
            if Recipe.objects.filter(difficulty_level__isnull=False).exclude(difficulty_level='').exists():
                qs = qs.filter(difficulty_level__in=allowed_difficulties)
        
        # 5. Filter by preferred cuisines (optional preference - don't exclude if not matching)
        # Instead, prefer matching cuisines but don't eliminate non-matching ones
        if hasattr(user, 'preferred_cuisine_regions') and user.preferred_cuisine_regions:
            # Try to find recipes with preferred cuisines
            cuisine_q = Q()
            for cuisine in user.preferred_cuisine_regions:
                cuisine_q |= Q(cuisine_region__icontains=cuisine)
            
            preferred_qs = qs.filter(cuisine_q)
            # If we found preferred cuisines, use them; otherwise use all
            if preferred_qs.exists():
                qs = preferred_qs
        
        # Remove duplicates and return
        return qs.distinct()
    
    @staticmethod
    def _get_diet_filters(diet_type):
        """
        Get exclusion filters for recipe_type based on diet_type.
        
        Returns dict for exclude() or empty dict
        """
        diet_exclusions = {
            'vegetarian': ['meat', 'chicken', 'fish', 'seafood'],
            'vegan': ['meat', 'chicken', 'fish', 'seafood', 'dairy', 'eggs', 'honey'],
            'pescatarian': ['meat', 'chicken'],
            'hindu': ['beef'],
            'muslim': [],  # Assuming halal is handled separately or all halal
            'keto': ['high-carb', 'sugar-rich'],
            'paleo': ['grains', 'dairy', 'legumes'],
            'gluten_free': ['wheat', 'gluten'],
            'dairy_free': ['dairy'],
        }
        
        excluded_types = diet_exclusions.get(diet_type, [])
        if excluded_types:
            return {'recipe_type__in': excluded_types}
        return {}
    
    @staticmethod
    def filter_by_meal_type(recipes_qs, meal_type):
        """
        Filter recipes by meal type (breakfast, lunch, dinner, snack).
        
        Args:
            recipes_qs: QuerySet of recipes
            meal_type: 'breakfast', 'lunch', 'dinner', 'snack'
            
        Returns:
            Filtered QuerySet
        """
        meal_mapping = {
            'breakfast': ['breakfast'],
            'lunch': ['lunch', 'main'],
            'dinner': ['dinner', 'main'],
            'snack': ['snack', 'appetizer'],
        }
        
        meal_types = meal_mapping.get(meal_type, [meal_type])
        return recipes_qs.filter(meal_type__in=meal_types)
    
    @staticmethod
    def filter_by_prep_time(recipes_qs, max_minutes=60):
        """
        Filter recipes by maximum prep time.
        
        Args:
            recipes_qs: QuerySet of recipes
            max_minutes: Maximum preparation time
            
        Returns:
            Filtered QuerySet
        """
        # Assuming Recipe model has prep_time_minutes field
        if hasattr(recipes_qs.model, 'prep_time_minutes'):
            return recipes_qs.filter(prep_time_minutes__lte=max_minutes)
        return recipes_qs
    
    @staticmethod
    def filter_by_calories(recipes_qs, min_cal=0, max_cal=1000):
        """
        Filter recipes by calorie range.
        
        Args:
            recipes_qs: QuerySet of recipes
            min_cal: Minimum calories per recipe
            max_cal: Maximum calories per recipe
            
        Returns:
            Filtered QuerySet
        """
        return recipes_qs.filter(calories__gte=min_cal, calories__lte=max_cal)
    
    @staticmethod
    def get_recipe_count(user):
        """Get count of recipes available to user based on preferences."""
        qs = RecipeFilter.filter_by_preferences(user)
        return qs.count()
    
    @staticmethod
    def validate_preferences(user):
        """
        Validate that user's preferences don't result in empty recipe set.
        
        Returns:
            (is_valid: bool, available_count: int, message: str)
        """
        # If there are no recipes in the DB at all, treat validation as inconclusive
        total_recipes = Recipe.objects.count()
        if total_recipes == 0:
            return True, 0, "No recipes in database to validate against."

        available_count = RecipeFilter.get_recipe_count(user)

        if available_count == 0:
            diet = getattr(user, 'diet_type', 'selected')
            return False, 0, f"No recipes available for {diet} diet with current preferences."

        if available_count < 10:
            return True, available_count, f"Only {available_count} recipes available. Consider widening preferences."

        return True, available_count, f"{available_count} recipes available."