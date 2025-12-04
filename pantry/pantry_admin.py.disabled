from django.contrib import admin
from .models import Ingredient, PantryItem, GroceryList, GroceryListItem


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
	list_display = ('name_english', 'name_nepali', 'category', 'average_price_npr_per_kg')
	search_fields = ('name_english', 'name_nepali')
	list_filter = ('category',)


@admin.register(PantryItem)
class PantryItemAdmin(admin.ModelAdmin):
	list_display = ('user', 'ingredient', 'quantity', 'unit', 'location', 'is_available')
	list_filter = ('location', 'is_available')
	search_fields = ('ingredient__name_english', 'user__username')


@admin.register(GroceryList)
class GroceryListAdmin(admin.ModelAdmin):
	list_display = ('name', 'user', 'created_date', 'due_date', 'status')
	list_filter = ('status',)
	search_fields = ('name', 'user__username')


@admin.register(GroceryListItem)
class GroceryListItemAdmin(admin.ModelAdmin):
	list_display = ('grocery_list', 'ingredient', 'quantity_needed', 'is_purchased', 'priority')
	list_filter = ('is_purchased',)
	search_fields = ('ingredient__name_english',)
