from django.db import models
from django.utils.text import slugify
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import User


class Recipe(models.Model):
    name_english = models.CharField(max_length=200)
    name_nepali = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(unique=True)

    # Categorization
    meal_type = models.CharField(max_length=50, blank=True)
    cuisine_region = models.CharField(max_length=100, blank=True, default='Kathmandu')
    recipe_type = models.CharField(max_length=50, blank=True)
    difficulty_level = models.CharField(max_length=20, blank=True)
    preparation_time_minutes = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    cooking_time_minutes = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    # Nutrition (per serving)
    serving_size_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    servings_count = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    calories = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    protein_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    carbs_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    fat_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    fiber_g = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    sugar_g = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    sodium_mg = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])

    # Cultural context
    seasonal_availability = models.JSONField(default=list)
    festival_association = models.JSONField(default=list)
    occasions = models.JSONField(default=list)
    # Mood/emotion category for recipe suggestions (e.g., "Happy", "Comforting")
    mood_category = models.CharField(max_length=100, blank=True, default='')

    # Recipe details
    description = models.TextField(blank=True)
    cooking_instructions = models.TextField(blank=True)
    tips_and_tricks = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)

    # Cost and availability
    estimated_cost_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    ingredient_availability = models.CharField(max_length=50, blank=True)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    popularity_score = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-popularity_score', '-created_at']
        indexes = [
            models.Index(fields=['cuisine_region', 'meal_type']),
            models.Index(fields=['popularity_score']),
        ]
    
    def __str__(self):
        return f"{self.name_english} ({self.name_nepali})"
    
    def get_total_time(self):
        return self.preparation_time_minutes + self.cooking_time_minutes

    def save(self, *args, **kwargs):
        if not self.slug:
            base = self.name_english or 'recipe'
            self.slug = slugify(base)[:200]
        super().save(*args, **kwargs)



class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ingredients')
    ingredient = models.ForeignKey('pantry.Ingredient', on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    unit = models.CharField(max_length=50)
    is_optional = models.BooleanField(default=False)
    preparation_notes = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = ('recipe', 'ingredient')
        ordering = ['ingredient__category']
    
    def __str__(self):
        return f"{self.recipe.name_english} - {self.ingredient.name_english}"