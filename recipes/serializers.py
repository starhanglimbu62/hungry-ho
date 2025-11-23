from rest_framework import serializers
from .models import Recipe, Ingredient, RecipeIngredient


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = '__all__'


class RecipeIngredientSerializer(serializers.ModelSerializer):
    ingredient = IngredientSerializer(read_only=True)

    class Meta:
        model = RecipeIngredient
        fields = ['ingredient', 'quantity', 'unit', 'is_optional', 'preparation_notes']


class RecipeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = ['id', 'name_english', 'name_nepali', 'slug', 'meal_type', 'cuisine_region', 'calories', 'protein_g', 'carbs_g', 'fat_g', 'preparation_time_minutes', 'cooking_time_minutes', 'image_url', 'popularity_score']


class RecipeDetailSerializer(serializers.ModelSerializer):
    ingredients = RecipeIngredientSerializer(many=True, read_only=True)
    total_time = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = '__all__'

    def get_total_time(self, obj):
        return obj.preparation_time_minutes + obj.cooking_time_minutes
from rest_framework import serializers
from .models import Recipe

class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = '__all__'