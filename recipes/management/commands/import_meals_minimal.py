import json
import os
from django.core.management.base import BaseCommand
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Minimal import for meals JSON structure'
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        meals = data.get('meals', [])
        print(f"Found {len(meals)} meals")
        
        # Import first 3 meals
        for i, meal in enumerate(meals[:3], 1):
            print(f"\n[{i}] Processing: {meal.get('strMeal', 'Unknown')}")
            print(f"   ID: {meal.get('idMeal')}")
            print(f"   Category: {meal.get('strCategory')}")
            print(f"   Area: {meal.get('strArea')}")
            
            try:
                # Create recipe with minimal fields
                recipe = Recipe.objects.create(
                    recipe_id=meal.get('idMeal', f'meal_{i}'),
                    name=meal.get('strMeal', f'Meal {i}'),
                    country=meal.get('strArea', ''),
                    description=f"Category: {meal.get('strCategory', '')} | Area: {meal.get('strArea', '')}",
                )
                
                print(f"   ✅ Created recipe ID: {recipe.id}")
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
                
                # Try with even fewer fields
                try:
                    recipe = Recipe.objects.create(
                        name=meal.get('strMeal', f'Meal {i}'),
                    )
                    print(f"   ✅ Created with just name: {recipe.id}")
                except Exception as e2:
                    print(f"   ❌ Still failed: {e2}")
        
        print(f"\n📊 Total recipes in DB: {Recipe.objects.count()}")
