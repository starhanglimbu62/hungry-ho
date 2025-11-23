from django.db import models

class PantryItem(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='pantry_items')
    ingredient = models.ForeignKey('recipes.Ingredient', on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)
    purchase_date = models.DateField(null=True)
    expiry_date = models.DateField(null=True)
    location = models.CharField(max_length=100, blank=True)
    purchase_price_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    vendor = models.CharField(max_length=200, blank=True)
    is_available = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    last_updated = models.DateTimeField(auto_now=True)

class GroceryList(models.Model):
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='grocery_lists')
    meal_plan = models.ForeignKey('meal_plans.MealPlan', on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=200)
    created_date = models.DateField(auto_now_add=True)
    is_completed = models.BooleanField(default=False)
    total_estimated_cost_npr = models.DecimalField(max_digits=10, decimal_places=2, default=0)

class GroceryListItem(models.Model):
    grocery_list = models.ForeignKey(GroceryList, on_delete=models.CASCADE, related_name='items')
    ingredient = models.ForeignKey('recipes.Ingredient', on_delete=models.CASCADE)
    quantity_needed = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)
    is_purchased = models.BooleanField(default=False)
    actual_price_npr = models.DecimalField(max_digits=8, decimal_places=2, null=True)
    purchased_at = models.DateTimeField(null=True)
    notes = models.CharField(max_length=200, blank=True)
    priority = models.IntegerField(default=0)
