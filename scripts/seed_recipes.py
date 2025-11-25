#!/usr/bin/env python3
"""
Seed test recipes into the database for meal plan generation.
Run with: python manage.py shell < scripts/seed_recipes.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hungryho.settings')
django.setup()

from recipes.models import Recipe
from pantry.models import Ingredient

# Sample Nepali-inspired recipes
RECIPES = [
    {
        'name_english': 'Aloo Paratha',
        'name_nepali': 'आलु पराठा',
        'slug': 'aloo-paratha',
        'description': 'Stuffed potato flatbread',
        'recipe_type': 'breakfast',
        'meal_type': 'breakfast',
        'cuisine_region': 'nepal',
        'difficulty_level': 'medium',
        'preparation_time_minutes': 30,
        'cooking_time_minutes': 20,
        'servings_count': 4,
        'serving_size_g': 150,
        'calories': 250,
        'carbs_g': 45,
        'protein_g': 6,
        'fat_g': 4,
        'fiber_g': 3,
        'cooking_instructions': 'Mix dough, stuff with cooked potatoes, pan-fry until golden.',
        'popularity_score': 85,
    },
    {
        'name_english': 'Dal Bhat',
        'name_nepali': 'दाल भात',
        'slug': 'dal-bhat',
        'description': 'Lentil soup with rice',
        'recipe_type': 'lunch',
        'meal_type': 'lunch',
        'cuisine_region': 'nepal',
        'difficulty_level': 'easy',
        'preparation_time_minutes': 10,
        'cooking_time_minutes': 40,
        'servings_count': 4,
        'serving_size_g': 350,
        'calories': 350,
        'carbs_g': 60,
        'protein_g': 12,
        'fat_g': 3,
        'fiber_g': 8,
        'cooking_instructions': 'Boil lentils until soft, simmer with spices. Serve with cooked rice.',
        'popularity_score': 90,
    },
    {
        'name_english': 'Chow Mein',
        'name_nepali': 'चाउ मेन',
        'slug': 'chow-mein',
        'description': 'Stir-fried noodles with vegetables',
        'recipe_type': 'lunch',
        'meal_type': 'lunch',
        'cuisine_region': 'nepal',
        'difficulty_level': 'easy',
        'preparation_time_minutes': 15,
        'cooking_time_minutes': 15,
        'servings_count': 2,
        'serving_size_g': 300,
        'calories': 400,
        'carbs_g': 50,
        'protein_g': 10,
        'fat_g': 15,
        'fiber_g': 4,
        'cooking_instructions': 'Boil noodles, stir-fry with vegetables and sauce.',
        'popularity_score': 78,
    },
    {
        'name_english': 'Gundruk',
        'name_nepali': 'गुन्द्रुक',
        'slug': 'gundruk',
        'description': 'Fermented leafy greens',
        'recipe_type': 'side',
        'meal_type': 'lunch',
        'cuisine_region': 'nepal',
        'difficulty_level': 'easy',
        'preparation_time_minutes': 5,
        'cooking_time_minutes': 20,
        'servings_count': 4,
        'serving_size_g': 100,
        'calories': 80,
        'carbs_g': 15,
        'protein_g': 3,
        'fat_g': 1,
        'fiber_g': 3,
        'cooking_instructions': 'Sauté gundruk with ginger, turmeric, and salt.',
        'popularity_score': 70,
    },
    {
        'name_english': 'Momos',
        'name_nepali': 'मोमोज',
        'slug': 'momos',
        'description': 'Steamed dumplings with meat filling',
        'recipe_type': 'appetizer',
        'meal_type': 'lunch',
        'cuisine_region': 'nepal',
        'difficulty_level': 'hard',
        'preparation_time_minutes': 45,
        'cooking_time_minutes': 20,
        'servings_count': 4,
        'serving_size_g': 200,
        'calories': 280,
        'carbs_g': 35,
        'protein_g': 15,
        'fat_g': 8,
        'fiber_g': 1,
        'cooking_instructions': 'Wrap filling in dough, steam until cooked.',
        'popularity_score': 92,
    },
    {
        'name_english': 'Dhido with Vegetable Curry',
        'name_nepali': 'ढीडो',
        'slug': 'dhido-vegetable',
        'description': 'Cornmeal porridge with vegetable curry',
        'recipe_type': 'dinner',
        'meal_type': 'dinner',
        'cuisine_region': 'nepal',
        'difficulty_level': 'medium',
        'preparation_time_minutes': 10,
        'cooking_time_minutes': 30,
        'servings_count': 4,
        'serving_size_g': 300,
        'calories': 320,
        'carbs_g': 55,
        'protein_g': 8,
        'fat_g': 6,
        'fiber_g': 5,
        'cooking_instructions': 'Mix cornmeal with water, cook while stirring. Serve with curry.',
        'popularity_score': 80,
    },
    {
        'name_english': 'Millet Roti with Tarkari',
        'name_nepali': 'मिलेट रोटी',
        'slug': 'millet-roti',
        'description': 'Millet bread with vegetable curry',
        'recipe_type': 'dinner',
        'meal_type': 'dinner',
        'cuisine_region': 'nepal',
        'difficulty_level': 'medium',
        'preparation_time_minutes': 20,
        'cooking_time_minutes': 30,
        'servings_count': 4,
        'serving_size_g': 250,
        'calories': 300,
        'carbs_g': 52,
        'protein_g': 7,
        'fat_g': 5,
        'fiber_g': 4,
        'cooking_instructions': 'Mix millet flour with water, knead and pan-fry. Serve with tarkari.',
        'popularity_score': 75,
    },
    {
        'name_english': 'Sel Roti',
        'name_nepali': 'सेल रोटी',
        'slug': 'sel-roti',
        'description': 'Sweet fried rice bread for breakfast',
        'recipe_type': 'breakfast',
        'meal_type': 'breakfast',
        'cuisine_region': 'nepal',
        'difficulty_level': 'medium',
        'preparation_time_minutes': 20,
        'cooking_time_minutes': 15,
        'servings_count': 6,
        'serving_size_g': 100,
        'calories': 180,
        'carbs_g': 30,
        'protein_g': 3,
        'fat_g': 5,
        'fiber_g': 1,
        'cooking_instructions': 'Mix rice flour, yogurt, and jaggery. Fry in circular molds.',
        'popularity_score': 88,
    },
]

# Create recipes
created_count = 0
for recipe_data in RECIPES:
    # Check if recipe already exists
    if Recipe.objects.filter(slug=recipe_data['slug']).exists():
        print(f"✓ {recipe_data['name_english']} already exists")
        continue

    try:
        recipe = Recipe.objects.create(**recipe_data)
        print(f"✓ Created: {recipe.name_english}")
        created_count += 1
    except Exception as e:
        print(f"✗ Failed to create {recipe_data['name_english']}: {e}")

print(f"\n{created_count} recipes created successfully!")

