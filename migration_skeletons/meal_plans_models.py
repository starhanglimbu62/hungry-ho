from django.db import models

class MealPlan(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='meal_plans')
    name = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()

    daily_calorie_target = models.IntegerField()
    daily_protein_target = models.IntegerField()
    daily_carbs_target = models.IntegerField()
    daily_fat_target = models.IntegerField()

    is_active = models.BooleanField(default=True)
    generation_algorithm = models.CharField(max_length=50)
    optimization_score = models.DecimalField(max_digits=5, decimal_places=2, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class MealPlanDay(models.Model):
    meal_plan = models.ForeignKey(MealPlan, on_delete=models.CASCADE, related_name='days')
    date = models.DateField()
    day_number = models.IntegerField()

    total_calories = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_protein = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_carbs = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_fat = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_cost_npr = models.DecimalField(max_digits=8, decimal_places=2, default=0)

class Meal(models.Model):
    meal_plan_day = models.ForeignKey(MealPlanDay, on_delete=models.CASCADE, related_name='meals')
    recipe = models.ForeignKey('recipes.Recipe', on_delete=models.CASCADE)
    meal_type = models.CharField(max_length=50)
    servings_multiplier = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    ingredient_substitutions = models.JSONField(default=dict)
    cooking_notes = models.TextField(blank=True)
    order = models.IntegerField()
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True)
