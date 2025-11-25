from django.db import models
from django.utils.text import slugify
from users.models import User


class Recipe(models.Model):
    name_english = models.CharField(max_length=200)
    name_nepali = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(unique=True)

    # Categorization
    meal_type = models.CharField(max_length=50, blank=True)
    cuisine_region = models.CharField(max_length=100, blank=True)
    recipe_type = models.CharField(max_length=50, blank=True)
    difficulty_level = models.CharField(max_length=20, blank=True)
    preparation_time_minutes = models.IntegerField(default=0)
    cooking_time_minutes = models.IntegerField(default=0)

    # Nutrition (per serving)
    serving_size_g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    servings_count = models.IntegerField(default=1)
    calories = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    protein_g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    carbs_g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fat_g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fiber_g = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    sugar_g = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    sodium_mg = models.DecimalField(max_digits=8, decimal_places=2, null=True)

    # Cultural context
    seasonal_availability = models.JSONField(default=list)
    festival_association = models.JSONField(default=list)
    occasions = models.JSONField(default=list)

    # Recipe details
    description = models.TextField(blank=True)
    cooking_instructions = models.TextField(blank=True)
    tips_and_tricks = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)

    # Cost and availability
    estimated_cost_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    ingredient_availability = models.CharField(max_length=50, blank=True)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    popularity_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=models.functions.Now)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = self.name_english or 'recipe'
            self.slug = slugify(base)[:200]
        super().save(*args, **kwargs)


class Ingredient(models.Model):
    name_english = models.CharField(max_length=200, blank=True)
    name_nepali = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(unique=True)

    # Nutrition per 100g
    calories_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    protein_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    carbs_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fat_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    # Classification
    category = models.CharField(max_length=100, blank=True)
    local_measurement_units = models.JSONField(default=list)

    # Availability
    seasonal_months = models.JSONField(default=list)
    average_price_npr_per_kg = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    common_vendors = models.JSONField(default=list)

    def __str__(self):
        return self.name_english


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ingredients')
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)
    is_optional = models.BooleanField(default=False)
    preparation_notes = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = ('recipe', 'ingredient')