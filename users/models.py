from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    email = models.EmailField(unique=True)

    # Body metrics
    height_cm = models.DecimalField(max_digits=5, decimal_places=2, null=True)
    current_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True)
    target_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True)
    age = models.IntegerField(null=True)
    gender = models.CharField(max_length=20, choices=[('male','Male'),('female','Female'),('other','Other')], null=True)
    activity_level = models.CharField(max_length=30, choices=[('sedentary','Sedentary'),('light','Light'),('moderate','Moderate'),('active','Active')], null=True)

    # Goals and preferences
    primary_goal = models.CharField(max_length=50, default='maintain')
    dietary_restrictions = models.JSONField(default=list)
    cultural_preferences = models.JSONField(default=dict)
    target_calories = models.IntegerField(null=True)
    target_protein_g = models.IntegerField(null=True)
    target_carbs_g = models.IntegerField(null=True)
    target_fat_g = models.IntegerField(null=True)

    # Settings
    preferred_cuisine_regions = models.JSONField(default=list)
    meal_count_per_day = models.IntegerField(default=3)
    budget_per_day_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    dietary_preferences = models.JSONField(default=list)
    allergies = models.JSONField(default=list)
    bio = models.TextField(blank=True)