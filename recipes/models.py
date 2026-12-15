from django.db import models

class Recipe(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    SPICE_LEVEL_CHOICES = [
        ('mild', 'Mild'),
        ('medium', 'Medium'),
        ('hot', 'Hot'),
        ('extra-hot', 'Extra Hot'),
    ]
    
    # Core fields
    recipe_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    
    # Location info
    country = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=100, blank=True)
    
    # Time info
    prep_time = models.IntegerField(default=0)
    cook_time = models.IntegerField(default=0)
    total_time = models.IntegerField(default=0)
    
    # Characteristics
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium')
    servings = models.IntegerField(default=4)
    spice_level = models.CharField(max_length=20, choices=SPICE_LEVEL_CHOICES, default='medium')
    
    # Tags and categories
    emotion_tags = models.TextField(blank=True)
    meal_type = models.TextField(blank=True)
    
    # Dietary info
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    
    # Nutrition
    calories = models.IntegerField(default=0)
    protein = models.IntegerField(default=0)
    carbs = models.IntegerField(default=0)
    fat = models.IntegerField(default=0)
    
    # Images
    image_prompt = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class RecipeIngredient(models.Model):
    UNIT_CHOICES = [
        ('g', 'grams'),
        ('kg', 'kilograms'),
        ('ml', 'milliliters'),
        ('l', 'liters'),
        ('tsp', 'teaspoons'),
        ('tbsp', 'tablespoons'),
        ('cup', 'cups'),
        ('oz', 'ounces'),
        ('lb', 'pounds'),
        ('piece', 'pieces'),
        ('slice', 'slices'),
        ('clove', 'cloves'),
        ('bunch', 'bunches'),
        ('pinch', 'pinch'),
        ('dash', 'dash'),
        ('to taste', 'to taste'),
    ]
    
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ingredients')
    name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, blank=True)
    notes = models.TextField(blank=True)
    
    # For meal DB ingredients that are stored as text
    original_text = models.TextField(blank=True)
    
    # Ordering
    order = models.IntegerField(default=0)
    
    def __str__(self):
        if self.unit:
            return f"{self.quantity} {self.unit} {self.name}"
        return f"{self.quantity} {self.name}"
    
    class Meta:
        ordering = ['order', 'id']


class SavedRecipe(models.Model):
    """A user's bookmarked/saved recipe."""

    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='saved_recipes',
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='saved_by',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['user', 'recipe'], name='unique_saved_recipe_per_user'),
        ]

    def __str__(self):
        return f"{self.user_id} saved {self.recipe_id}"
