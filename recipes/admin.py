from django.contrib import admin
from recipes.models import Recipe, SavedRecipe


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "difficulty", "total_time", "calories")
    search_fields = ("name", "country", "region", "emotion_tags", "meal_type")
    list_filter = ("difficulty", "is_vegetarian", "is_vegan", "is_gluten_free", "country")


@admin.register(SavedRecipe)
class SavedRecipeAdmin(admin.ModelAdmin):
    list_display = ("user", "recipe", "created_at")
    search_fields = ("user__username", "recipe__name")
    list_select_related = ("user", "recipe")
