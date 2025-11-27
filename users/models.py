from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class User(AbstractUser):
    email = models.EmailField(unique=True)
    # Email verification flag
    email_confirmed = models.BooleanField(default=False)

    # Body metrics
    height_cm = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    current_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    target_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    age = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(150)])
    gender = models.CharField(
        max_length=20, 
        choices=[('male','Male'),('female','Female'),('other','Other')], 
        null=True, 
        blank=True
    )
    activity_level = models.CharField(
        max_length=30, 
        choices=[('sedentary','Sedentary'),('light','Light'),('moderate','Moderate'),('active','Active'),('very_active','Very Active')], 
        default='moderate',
        null=True, 
        blank=True
    )

    # Goals and preferences
    PRIMARY_GOALS = [
        ('lose_weight', 'Lose Weight'),
        ('gain_muscle', 'Gain Muscle'),
        ('maintain', 'Maintain Weight'),
        ('improve_health', 'Improve Health'),
    ]
    primary_goal = models.CharField(max_length=50, choices=PRIMARY_GOALS, default='maintain')
    dietary_restrictions = models.JSONField(default=list, help_text="e.g., ['vegetarian', 'gluten-free']")
    cultural_preferences = models.JSONField(default=dict, help_text="Regional and cultural preferences")
    target_calories = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(800), MaxValueValidator(5000)])
    target_protein_g = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    target_carbs_g = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    target_fat_g = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(0)])

    # Diet types (EatThisMuch-style)
    DIET_TYPE_CHOICES = [
        ('omnivore', 'Omnivore (No Restrictions)'),
        ('vegetarian', 'Vegetarian'),
        ('vegan', 'Vegan'),
        ('pescatarian', 'Pescatarian'),
        ('hindu', 'Hindu (No Beef)'),
        ('muslim', 'Muslim (Halal)'),
        ('keto', 'Keto'),
        ('paleo', 'Paleo'),
        ('gluten_free', 'Gluten Free'),
        ('dairy_free', 'Dairy Free'),
    ]
    diet_type = models.CharField(max_length=50, choices=DIET_TYPE_CHOICES, blank=True, null=True)

    # Allergies and dislikes
    allergies = models.JSONField(default=list, blank=True, help_text="e.g., ['peanuts', 'shellfish']")
    disliked_ingredients = models.JSONField(default=list, blank=True, help_text="Ingredients user doesn't like")
    favorite_foods = models.JSONField(default=list, blank=True, help_text="Favorite foods and ingredients user prefers")

    # Settings
    preferred_cuisine_regions = models.JSONField(default=list, help_text="['Kathmandu', 'Newari', 'Thakali']")
    meal_count_per_day = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(6)])
    budget_per_day_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    
    # Cooking skill level
    COOKING_SKILL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced Chef'),
    ]
    cooking_skill = models.CharField(max_length=20, choices=COOKING_SKILL_CHOICES, default='intermediate')
    
    # Budget level
    BUDGET_CHOICES = [
        ('low', 'Low (Budget-friendly)'),
        ('medium', 'Medium'),
        ('high', 'High (Premium ingredients)'),
    ]
    budget_level = models.CharField(max_length=20, choices=BUDGET_CHOICES, default='medium')
    
    # Onboarding status
    is_setup_complete = models.BooleanField(default=False)
    preferences_updated_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} ({self.email})"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    dietary_preferences = models.JSONField(default=list)
    allergies = models.JSONField(default=list)
    bio = models.TextField(blank=True)