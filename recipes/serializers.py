from rest_framework import serializers

from .models import Recipe, RecipeIngredient, SavedRecipe


class RecipeIngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecipeIngredient
        fields = ["id", "name", "quantity", "unit", "notes", "original_text", "order"]
        read_only_fields = ["id"]


class RecipeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = [
            "id",
            "recipe_id",
            "name",
            "country",
            "region",
            "prep_time",
            "cook_time",
            "total_time",
            "difficulty",
            "servings",
            "spice_level",
            "meal_type",
            "emotion_tags",
            "is_vegetarian",
            "is_vegan",
            "is_gluten_free",
            "calories",
            "protein",
            "carbs",
            "fat",
        ]
        read_only_fields = ["id"]


class RecipeDetailSerializer(serializers.ModelSerializer):
    ingredients = RecipeIngredientSerializer(many=True, read_only=True)

    class Meta:
        model = Recipe
        fields = [
            "id",
            "recipe_id",
            "name",
            "description",
            "instructions",
            "country",
            "region",
            "prep_time",
            "cook_time",
            "total_time",
            "difficulty",
            "servings",
            "spice_level",
            "emotion_tags",
            "meal_type",
            "is_vegetarian",
            "is_vegan",
            "is_gluten_free",
            "calories",
            "protein",
            "carbs",
            "fat",
            "image_prompt",
            "ingredients",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


# Backward-compatible alias for older code paths still importing RecipeSerializer.
RecipeSerializer = RecipeDetailSerializer


class SavedRecipeSerializer(serializers.ModelSerializer):
    recipe = RecipeDetailSerializer(read_only=True)
    recipe_id = serializers.PrimaryKeyRelatedField(
        queryset=Recipe.objects.all(), source="recipe", write_only=True
    )

    class Meta:
        model = SavedRecipe
        fields = ["id", "recipe", "recipe_id", "created_at"]
        read_only_fields = ["id", "recipe", "created_at"]
