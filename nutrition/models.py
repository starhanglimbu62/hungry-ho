from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from users.models import User
from recipes.models import Recipe


class MealPlan(models.Model):
    ALGORITHM_CHOICES = [
        ('ai_optimized', 'AI Optimized'),
        ('user_custom', 'User Custom'),
        ('template', 'Template'),
        ('random', 'Random'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_plans')
    name = models.CharField(max_length=200, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    daily_calorie_target = models.IntegerField(default=0, validators=[MinValueValidator(800), MaxValueValidator(5000)])
    daily_protein_target = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    daily_carbs_target = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    daily_fat_target = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    is_active = models.BooleanField(default=True)
    generation_algorithm = models.CharField(max_length=50, choices=ALGORITHM_CHOICES, blank=True)
    optimization_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(100)])

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.name or self.start_date}"


class MealPlanDay(models.Model):
    meal_plan = models.ForeignKey(MealPlan, on_delete=models.CASCADE, related_name='days')
    date = models.DateField()
    day_number = models.IntegerField(default=1, validators=[MinValueValidator(1)])

    total_calories = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_protein = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_carbs = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_fat = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_cost_npr = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    
    class Meta:
        unique_together = ('meal_plan', 'date')
        ordering = ['date']
    
    def __str__(self):
        return f"{self.meal_plan.user.username} - {self.date}"


class Meal(models.Model):
    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
    ]
    
    meal_plan_day = models.ForeignKey(MealPlanDay, on_delete=models.CASCADE, related_name='meals')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    meal_type = models.CharField(max_length=50, choices=MEAL_TYPE_CHOICES)
    
    servings_multiplier = models.DecimalField(max_digits=5, decimal_places=2, default=1.0, validators=[MinValueValidator(0.1)])
    ingredient_substitutions = models.JSONField(default=dict)
    cooking_notes = models.TextField(blank=True)
    order = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['meal_plan_day', 'order']
    
    def __str__(self):
        recipe_name = getattr(self.recipe, 'name', None) or f"Recipe #{self.recipe_id}"
        return f"{recipe_name} - {self.meal_type}"