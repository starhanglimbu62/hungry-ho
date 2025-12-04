from django.contrib import admin
from .models import Recipe, RecipeIngredient


class RecipeIngredientInline(admin.TabularInline):
	model = RecipeIngredient
	extra = 0


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
	list_display = ('name_english', 'name_nepali', 'cuisine_region', 'meal_type', 'difficulty_level', 'popularity_score')
	search_fields = ('name_english', 'name_nepali', 'slug')
	list_filter = ('cuisine_region', 'meal_type', 'difficulty_level')
	inlines = [RecipeIngredientInline]


@admin.register(RecipeIngredient)
class RecipeIngredientAdmin(admin.ModelAdmin):
	list_display = ('recipe', 'ingredient', 'quantity', 'unit', 'is_optional')
	search_fields = ('recipe__name_english', 'ingredient__name_english')
