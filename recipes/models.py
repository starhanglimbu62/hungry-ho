from django.db import models

class Recipe(models.Model):
    name = models.CharField(max_length=200)
    mood_category = models.CharField(max_length=50)  # e.g., "comfort"
    calories = models.IntegerField()
    instructions = models.TextField()
    image_url = models.URLField(blank=True)
    nutrition = models.JSONField(default=dict)

class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    ingredient = models.ForeignKey('pantry.Ingredient', on_delete=models.CASCADE)
    quantity = models.FloatField()

class RecipeSuggestion(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.CASCADE)
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    suggested_on = models.DateTimeField(auto_now_add=True)