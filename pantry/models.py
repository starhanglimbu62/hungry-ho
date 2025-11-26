from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from users.models import User
from nutrition.models import MealPlan


class Ingredient(models.Model):
    """Food ingredient master list"""
    CATEGORY_CHOICES = [
        ('grain', 'Grain'),
        ('vegetable', 'Vegetable'),
        ('protein', 'Protein'),
        ('dairy', 'Dairy'),
        ('spice', 'Spice'),
        ('oil', 'Oil'),
        ('sauce', 'Sauce'),
        ('other', 'Other'),
    ]
    
    name_english = models.CharField(max_length=200, unique=True)
    name_nepali = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(unique=True)
    
    # Nutrition per 100g
    calories_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    protein_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    carbs_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    fat_per_100g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    fiber_per_100g = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    
    # Classification
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, default='other')
    local_measurement_units = models.JSONField(default=list, help_text="mana, pathi, dharni, pau, etc.")
    
    # Availability
    seasonal_months = models.JSONField(default=list, help_text="Months when available")
    average_price_npr_per_kg = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    common_vendors = models.JSONField(default=list)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name_english']
        indexes = [
            models.Index(fields=['category']),
        ]
    
    def __str__(self):
        return self.name_english

    @property
    def name(self):
        """Compatibility property: prefer English name, fall back to Nepali."""
        return self.name_english or self.name_nepali or ''
    
    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.name_english)[:200]
        super().save(*args, **kwargs)


class PantryItem(models.Model):
    """User's pantry inventory"""
    LOCATION_CHOICES = [
        ('fridge', 'Fridge'),
        ('freezer', 'Freezer'),
        ('pantry', 'Pantry'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pantry_items')
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    
    # Quantity tracking
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    unit = models.CharField(max_length=50, help_text="kg, g, mana, pathi, cups, etc.")
    
    # Tracking
    purchase_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=100, choices=LOCATION_CHOICES, blank=True)
    
    # Cost tracking
    purchase_price_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    vendor = models.CharField(max_length=200, blank=True)
    
    # Metadata
    is_available = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-last_updated']
        indexes = [
            models.Index(fields=['user', 'is_available']),
            models.Index(fields=['expiry_date']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.ingredient.name_english}"


class GroceryList(models.Model):
    """Shopping list generated from meal plan or manual"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='grocery_lists')
    meal_plan = models.ForeignKey(MealPlan, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=200)
    created_date = models.DateField(default=timezone.now)
    due_date = models.DateField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_completed = models.BooleanField(default=False)
    total_estimated_cost_npr = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_actual_cost_npr = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-due_date', '-created_date']
        indexes = [
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.name}"


class GroceryListItem(models.Model):
    """Item in a grocery list"""
    grocery_list = models.ForeignKey(GroceryList, on_delete=models.CASCADE, related_name='items')
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    
    quantity_needed = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    unit = models.CharField(max_length=50)
    
    is_purchased = models.BooleanField(default=False)
    actual_price_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    purchased_at = models.DateTimeField(null=True, blank=True)
    quantity_purchased = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    
    notes = models.CharField(max_length=200, blank=True)
    priority = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ('grocery_list', 'ingredient')
        ordering = ['-priority', 'ingredient__category']
    
    def __str__(self):
        return f"{self.grocery_list.name} - {self.ingredient.name_english}"