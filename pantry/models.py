from django.db import models
from users.models import User

class Ingredient(models.Model):
    name = models.CharField(max_length=100)
    nutrition_data = models.JSONField(default=dict)  # e.g., {"calories": 100, "protein": 5}

class UserPantry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.FloatField()
    expiry = models.DateField(null=True)