from datetime import timedelta, date
import random
from typing import List, Dict, Optional

from django.utils import timezone
from django.conf import settings

from recipes.models import Recipe
from nutrition.models import MealPlan, MealPlanDay, Meal


class MealPlanGenerator:
    """MealPlan generator with persistence and smart recipe selection.
    
    Generates meal plans by:
    1. Selecting recipes based on meal type and cuisine preferences
    2. Creating MealPlan, MealPlanDay, and Meal database records
    3. Tracking calories and nutrition per day
    """

    # Standard meal types in order
    MEAL_TYPES = ['breakfast', 'lunch', 'dinner']

    def __init__(self, user=None):
        self.user = user

    def _get_recipe_candidates(self, meal_type: str, limit: int = 10) -> List[Recipe]:
        """Get candidate recipes for a given meal type.

        Uses Recipe.meal_type text matching when available; falls back to any recipes.
        """
        base_qs = Recipe.objects.all()
        filtered = base_qs.filter(meal_type__icontains=meal_type).order_by('?')
        if filtered.exists():
            return list(filtered[:limit])

        # Fallback: any recipes
        return list(base_qs.order_by('?')[:limit])

    def _select_recipe(self, meal_type: str, exclude_recipes: List[int] = None) -> Optional[Recipe]:
        """Select a recipe for the given meal type, avoiding repetition."""
        exclude_recipes = exclude_recipes or []
        candidates = self._get_recipe_candidates(meal_type, limit=20)
        
        # Prioritize recipes not yet used in this plan
        available = [r for r in candidates if r.id not in exclude_recipes]
        if available:
            return random.choice(available)
        
        # Fall back to any candidate
        return random.choice(candidates) if candidates else None

    def generate(
        self,
        start_date: date,
        days: int = 7,
        meals_per_day: int = 3,
        persist: bool = True
    ) -> Dict:
        """Generate a meal plan and optionally persist it to the database.
        
        Args:
            start_date: First day of the meal plan
            days: Number of days to plan
            meals_per_day: Number of meals per day
            persist: If True, create MealPlan objects in DB
        
        Returns:
            Dict with keys 'plan' (list of day dicts) and 'mealplan_id' if persisted
        """
        plan_data = []
        used_recipe_ids = set()

        for day_index in range(days):
            day_date = start_date + timedelta(days=day_index)
            day_meals = []

            for meal_idx in range(meals_per_day):
                meal_type = self.MEAL_TYPES[meal_idx % len(self.MEAL_TYPES)]
                recipe = self._select_recipe(meal_type, exclude_recipes=list(used_recipe_ids))

                if recipe:
                    used_recipe_ids.add(recipe.id)
                    day_meals.append({
                        'meal_type': meal_type,
                        'recipe_id': recipe.id,
                        'recipe': recipe,
                    })

            plan_data.append({
                'date': day_date,
                'meals': day_meals,
            })

        # Persist to database if requested
        mealplan_id = None
        if persist and self.user:
            mealplan = self._persist_meal_plan(plan_data, start_date=start_date, days=days)
            mealplan_id = mealplan.id if mealplan else None

        return {
            'plan': plan_data,
            'mealplan_id': mealplan_id,
        }

    def _persist_meal_plan(self, plan_data: List[Dict], start_date: date = None, days: int = None) -> Optional[MealPlan]:
        """Create MealPlan and related objects in the database."""
        try:
            mealplan = MealPlan.objects.create(
                user=self.user,
                name=f"Meal plan ({start_date.isoformat()})" if start_date else "Meal plan",
                start_date=start_date,
                end_date=(start_date + timedelta(days=days - 1)) if (start_date and days) else None,
            )

            for i, day_data in enumerate(plan_data, start=1):
                day_obj = MealPlanDay.objects.create(
                    meal_plan=mealplan,
                    date=day_data['date'],
                    day_number=i,
                )

                for order, meal_data in enumerate(day_data.get('meals', [])):
                    recipe = meal_data.get('recipe')
                    if recipe:
                        Meal.objects.create(
                            meal_plan_day=day_obj,
                            recipe=recipe,
                            meal_type=meal_data['meal_type'],
                            order=order,
                        )

            return mealplan
        except Exception as e:
            print(f"Error persisting meal plan: {e}")
            return None
