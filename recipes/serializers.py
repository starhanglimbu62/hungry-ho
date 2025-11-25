from rest_framework import serializers
from .models import Recipe, RecipeIngredient
from pantry.models import Ingredient


class IngredientSerializer(serializers.ModelSerializer):
    """Ingredient serializer"""
    class Meta:
        model = Ingredient
        fields = ['id', 'name_english', 'name_nepali', 'slug', 'category', 'calories_per_100g', 
                  'protein_per_100g', 'carbs_per_100g', 'fat_per_100g', 'average_price_npr_per_kg']
        read_only_fields = ['id', 'slug']


class RecipeIngredientSerializer(serializers.ModelSerializer):
    """Recipe ingredient with inline ingredient details"""
    ingredient = IngredientSerializer(read_only=True)
    ingredient_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = RecipeIngredient
        fields = ['id', 'ingredient', 'ingredient_id', 'quantity', 'unit', 'is_optional', 'preparation_notes']


class RecipeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for recipe lists"""
    total_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Recipe
        fields = ['id', 'name_english', 'name_nepali', 'slug', 'meal_type', 'cuisine_region',
                  'calories', 'protein_g', 'carbs_g', 'fat_g', 'preparation_time_minutes',
                  'cooking_time_minutes', 'total_time', 'image_url', 'popularity_score',
                  'difficulty_level', 'estimated_cost_npr']
        read_only_fields = ['id', 'slug']
    
    def get_total_time(self, obj):
        return obj.get_total_time()


class RecipeDetailSerializer(serializers.ModelSerializer):
    """Full recipe details with ingredients"""
    ingredients = RecipeIngredientSerializer(many=True, read_only=True)
    total_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Recipe
        fields = '__all__'
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at', 'popularity_score']
    
    def get_total_time(self, obj):
        return obj.get_total_time()