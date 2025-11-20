from django.db import models

class Recipe(models.Model):
    name = models.CharField(max_length=200)
    mood_category = models.CharField(max_length=50)  # e.g., "comfort"
    calories = models.IntegerField()
    instructions = models.TextField()
    image_url = models.URLField(blank=True)
    nutrition = models.JSONField(default=dict)
    cuisine = models.CharField(max_length=50, default="General")  # e.g., Nepali, South Indian

class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    ingredient = models.ForeignKey('pantry.Ingredient', on_delete=models.CASCADE)
    quantity = models.FloatField()

class RecipeSuggestion(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.CASCADE)
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    suggested_on = models.DateTimeField(auto_now_add=True)

# Sample data for South Indian and Nepali cuisines
SAMPLE_RECIPES = [
    {
        "name": "Masala Dosa",
        "mood_category": "energizing",
        "calories": 250,
        "instructions": "Prepare dosa batter, make masala filling, and cook on a hot pan.",
        "image_url": "https://example.com/masala_dosa.jpg",
        "nutrition": {"carbs": 50, "protein": 6, "fat": 5},
        "cuisine": "South Indian",
    },
    {
        "name": "Momo",
        "mood_category": "comfort",
        "calories": 300,
        "instructions": "Prepare dough, make filling, shape momos, and steam.",
        "image_url": "https://example.com/momo.jpg",
        "nutrition": {"carbs": 40, "protein": 10, "fat": 8},
        "cuisine": "Nepali",
    },
    # Add more recipes as needed
]

# Function to populate sample recipes
def populate_sample_recipes():
    for recipe_data in SAMPLE_RECIPES:
        Recipe.objects.get_or_create(**recipe_data)