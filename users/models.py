from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)
    health_goals = models.JSONField(default=list)  # e.g., ["weight_loss", "muscle_gain"]

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    dietary_preferences = models.JSONField(default=list)  # e.g., ["vegan", "gluten_free"]
    allergies = models.JSONField(default=list)