from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from users.models import User
from recipes.models import Recipe


class DailyLog(models.Model):
    """Daily tracking log for a user"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='daily_logs')
    date = models.DateField()
    
    # Weight tracking
    morning_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(20), MaxValueValidator(300)])
    
    # Nutrition totals
    total_calories_consumed = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_protein_consumed = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_carbs_consumed = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_fat_consumed = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    
    # Activity
    exercise_minutes = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    steps_count = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    calories_burned = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    
    # Wellness
    water_intake_ml = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    sleep_hours = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(24)])
    mood = models.CharField(max_length=50, blank=True, help_text="happy, sad, energetic, tired, etc.")
    energy_level = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    
    # Notes
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']
        indexes = [
            models.Index(fields=['user', 'date']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.date}"
    
    def net_calories(self):
        """Calculate net calories (consumed - burned)"""
        return self.total_calories_consumed - self.calories_burned


class FoodLog(models.Model):
    """Log of a single meal/food consumption"""
    MEAL_TYPES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
        ('beverage', 'Beverage'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='food_logs')
    daily_log = models.ForeignKey(DailyLog, on_delete=models.CASCADE, related_name='food_entries', null=True, blank=True)
    
    logged_at = models.DateTimeField()
    meal_type = models.CharField(max_length=50, choices=MEAL_TYPES)
    
    # Can be either a recipe or manual entry
    recipe = models.ForeignKey(Recipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='food_logs')
    
    # Serving adjustments
    servings = models.DecimalField(max_digits=5, decimal_places=2, default=1.0, validators=[MinValueValidator(0.1)])
    
    # Nutrition (calculated or manual)
    calories = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    protein_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    carbs_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    fat_g = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    
    # Manual entry support
    is_manual_entry = models.BooleanField(default=False)
    food_name = models.CharField(max_length=200, blank=True)
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-logged_at']
        indexes = [
            models.Index(fields=['user', 'logged_at']),
        ]
    
    def __str__(self):
        name = self.recipe.name_english if self.recipe else self.food_name
        return f"{self.user.username} - {self.meal_type} - {name}"


class ProgressPhoto(models.Model):
    """User progress photos for body transformation tracking"""
    PHOTO_TYPES = [
        ('front', 'Front'),
        ('side', 'Side'),
        ('back', 'Back'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress_photos')
    taken_at = models.DateTimeField()
    
    photo = models.ImageField(upload_to='progress_photos/%Y/%m/')
    photo_type = models.CharField(max_length=50, choices=PHOTO_TYPES)
    
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(20), MaxValueValidator(300)])
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-taken_at']
        indexes = [
            models.Index(fields=['user', 'taken_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.photo_type} - {self.taken_at.date()}"


class Measurement(models.Model):
    """Body measurements tracking"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='measurements')
    measured_at = models.DateTimeField()
    
    # Body measurements (all in cm)
    chest_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    waist_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    hips_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    thigh_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    bicep_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    calf_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    neck_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0)])
    
    # Body composition
    body_fat_percentage = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-measured_at']
        indexes = [
            models.Index(fields=['user', 'measured_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.measured_at.date()}"
