from django.db import models

class Recipe(models.Model):
    name_english = models.CharField(max_length=200)
    name_nepali = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)

    meal_type = models.CharField(max_length=50)
    cuisine_region = models.CharField(max_length=100)
    recipe_type = models.CharField(max_length=50)
    difficulty_level = models.CharField(max_length=20)
    preparation_time_minutes = models.IntegerField()
    cooking_time_minutes = models.IntegerField()

    serving_size_g = models.DecimalField(max_digits=8, decimal_places=2)
    servings_count = models.IntegerField(default=1)
    calories = models.DecimalField(max_digits=8, decimal_places=2)
    protein_g = models.DecimalField(max_digits=8, decimal_places=2)
    carbs_g = models.DecimalField(max_digits=8, decimal_places=2)
    fat_g = models.DecimalField(max_digits=8, decimal_places=2)
    fiber_g = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    sugar_g = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    sodium_mg = models.DecimalField(max_digits=8, decimal_places=2, null=True)

    seasonal_availability = models.JSONField(default=list)
    festival_association = models.JSONField(default=list)
    occasions = models.JSONField(default=list)

    description = models.TextField()
    cooking_instructions = models.TextField()
    tips_and_tricks = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)

    estimated_cost_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    ingredient_availability = models.CharField(max_length=50)

    created_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)
    is_verified = models.BooleanField(default=False)
    popularity_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Ingredient(models.Model):
    name_english = models.CharField(max_length=200)
    name_nepali = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)

    calories_per_100g = models.DecimalField(max_digits=8, decimal_places=2)
    protein_per_100g = models.DecimalField(max_digits=8, decimal_places=2)
    carbs_per_100g = models.DecimalField(max_digits=8, decimal_places=2)
    fat_per_100g = models.DecimalField(max_digits=8, decimal_places=2)

    category = models.CharField(max_length=100)
    local_measurement_units = models.JSONField(default=list)

    seasonal_months = models.JSONField(default=list)
    average_price_npr_per_kg = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    common_vendors = models.JSONField(default=list)

class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ingredients')
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)
    is_optional = models.BooleanField(default=False)
    preparation_notes = models.CharField(max_length=200, blank=True)
