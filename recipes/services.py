from typing import List, Optional

from django.db.models import Q

from recipes.models import Recipe
from pantry.models import PantryItem


class RecipeDiscoveryEngine:
    """Simple recipe discovery utility aligned with the Recipe model."""

    def __init__(self, queryset=None):
        self.queryset = queryset if queryset is not None else Recipe.objects.all()

    def find(self, meal_type: Optional[str] = None, cuisine_region: Optional[str] = None, keywords: Optional[List[str]] = None):
        qs = self.queryset
        if meal_type:
            qs = qs.filter(meal_type__icontains=meal_type)
        if cuisine_region:
            qs = qs.filter(Q(country__icontains=cuisine_region) | Q(region__icontains=cuisine_region))
        if keywords:
            keyword_q = Q()
            for kw in keywords:
                if not kw:
                    continue
                keyword_q |= (
                    Q(name__icontains=kw)
                    | Q(description__icontains=kw)
                    | Q(emotion_tags__icontains=kw)
                    | Q(meal_type__icontains=kw)
                )
            if keyword_q:
                qs = qs.filter(keyword_q)
        return qs.distinct()[:50]


class RecipeSuggestionService:
    """Suggest recipes using pantry item name matching and optional emotion tags."""

    def _pantry_names(self, user):
        names = []
        for item in PantryItem.objects.filter(user=user, is_available=True).select_related('ingredient'):
            ing = item.ingredient
            name = (getattr(ing, 'name_english', '') or getattr(ing, 'name_nepali', '') or '').strip().lower()
            if name:
                names.append(name)
        # Deduplicate while preserving order
        seen = set()
        out = []
        for n in names:
            if n not in seen:
                seen.add(n)
                out.append(n)
        return out

    def get_suggestions(self, user, emotion: str = '', limit: int = 10):
        """Return Recipe objects ranked by pantry name overlap (and emotion tag boost)."""
        pantry_names = self._pantry_names(user)
        qs = Recipe.objects.prefetch_related('ingredients').all()
        if emotion:
            emotion_qs = qs.filter(Q(emotion_tags__icontains=emotion) | Q(name__icontains=emotion) | Q(description__icontains=emotion))
            # Prefer emotion matches but don't require them when none exist
            if emotion_qs.exists():
                qs = emotion_qs

        scored = []
        for recipe in qs:
            ingredient_names = [(ri.name or '').strip().lower() for ri in recipe.ingredients.all() if (ri.name or '').strip()]
            if pantry_names:
                matching = [n for n in ingredient_names if any(p in n or n in p for p in pantry_names)]
            else:
                matching = []
            missing = [n for n in ingredient_names if n not in matching]
            match_ratio = (len(matching) / len(ingredient_names)) if ingredient_names else 0.0
            # If user has pantry items, only include recipes with at least one match
            if pantry_names and not matching:
                continue
            scored.append({
                'recipe': recipe,
                'matching_ingredients': matching,
                'missing_ingredients': missing,
                'match_ratio': round(match_ratio, 2),
            })

        scored.sort(key=lambda x: (-x['match_ratio'], -len(x['matching_ingredients']), x['recipe'].name.lower()))
        return scored[:limit]

    def suggest_recipes_by_emotion_and_pantry(self, user, emotion: str = '', limit: int = 10):
        """Compatibility wrapper returning scored suggestion dicts."""
        return self.get_suggestions(user=user, emotion=emotion, limit=limit)


class EatOutSuggestionService:
    # Placeholder for external API integration (e.g., Yelp)
    def get_suggestions(self, location='Nepal'):
        return [{"name": "Local Restaurant", "rating": 4.5, "location": location}]


class RecipeFilter:
    """Filter recipes based on user dietary, allergy, and preference constraints."""

    @staticmethod
    def filter_by_preferences(user):
        qs = Recipe.objects.all()

        # Diet type -> use boolean flags / simple exclusions where possible
        diet_type = getattr(user, 'diet_type', None)
        if diet_type == 'vegetarian':
            qs = qs.filter(is_vegetarian=True)
        elif diet_type == 'vegan':
            qs = qs.filter(is_vegan=True)
        elif diet_type == 'gluten_free':
            qs = qs.filter(is_gluten_free=True)
        # Other diet types (keto/paleo/halal/hindu etc.) don't have direct flags in Recipe;
        # we apply ingredient/allergen name filtering below.

        # Allergies / disliked ingredients (match ingredient names)
        allergies = [a.strip().lower() for a in (getattr(user, 'allergies', []) or []) if str(a).strip()]
        disliked = [d.strip().lower() for d in (getattr(user, 'disliked_ingredients', []) or []) if str(d).strip()]
        for term in allergies + disliked:
            qs = qs.exclude(ingredients__name__icontains=term)

        # Cooking skill -> difficulty
        skill = getattr(user, 'cooking_skill', None)
        difficulty_map = {
            'beginner': ['easy'],
            'intermediate': ['easy', 'medium'],
            'advanced': ['easy', 'medium', 'hard'],
        }
        allowed = difficulty_map.get(skill)
        if allowed:
            qs = qs.filter(difficulty__in=allowed)

        # Preferred cuisines (soft preference)
        preferred_cuisines = [c.strip() for c in (getattr(user, 'preferred_cuisine_regions', []) or []) if str(c).strip()]
        if preferred_cuisines:
            cuisine_q = Q()
            for cuisine in preferred_cuisines:
                cuisine_q |= Q(country__icontains=cuisine) | Q(region__icontains=cuisine)
            preferred_qs = qs.filter(cuisine_q)
            if preferred_qs.exists():
                qs = preferred_qs

        return qs.distinct()

    @staticmethod
    def filter_by_meal_type(recipes_qs, meal_type):
        meal_mapping = {
            'breakfast': ['breakfast'],
            'lunch': ['lunch', 'main'],
            'dinner': ['dinner', 'main'],
            'snack': ['snack', 'appetizer'],
        }
        meal_types = meal_mapping.get(meal_type, [meal_type])
        q = Q()
        for mt in meal_types:
            q |= Q(meal_type__icontains=mt)
        return recipes_qs.filter(q)

    @staticmethod
    def filter_by_prep_time(recipes_qs, max_minutes=60):
        # Recipe model uses total_time/prep_time ints (minutes)
        return recipes_qs.filter(Q(total_time__lte=max_minutes) | Q(prep_time__lte=max_minutes))

    @staticmethod
    def filter_by_calories(recipes_qs, min_cal=0, max_cal=1000):
        return recipes_qs.filter(calories__gte=min_cal, calories__lte=max_cal)

    @staticmethod
    def get_recipe_count(user):
        return RecipeFilter.filter_by_preferences(user).count()

    @staticmethod
    def validate_preferences(user):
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
