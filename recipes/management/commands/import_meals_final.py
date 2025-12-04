import json
import os
from django.core.management.base import BaseCommand
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Final import for meals JSON - imports all 52 meals'
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        meals = data.get('meals', [])
        print(f"Found {len(meals)} meals to import")
        
        imported = 0
        errors = []
        
        for meal in meals:
            try:
                # Skip if already exists
                meal_id = meal.get('idMeal', '').strip()
                if meal_id and Recipe.objects.filter(recipe_id=meal_id).exists():
                    print(f"⏭️  Skipping duplicate: {meal.get('strMeal')}")
                    continue
                
                # Collect ingredients
                ingredients = []
                for i in range(1, 21):
                    ingredient = meal.get(f'strIngredient{i}', '').strip()
                    measure = meal.get(f'strMeasure{i}', '').strip()
                    if ingredient and ingredient.lower() != 'null':
                        if measure and measure.lower() != 'null':
                            ingredients.append(f"{measure} {ingredient}")
                        else:
                            ingredients.append(ingredient)
                
                # Create recipe
                recipe = Recipe.objects.create(
                    recipe_id=meal_id,
                    name=meal.get('strMeal', '').strip(),
                    category=meal.get('strCategory', '').strip(),
                    area=meal.get('strArea', '').strip(),
                    instructions=meal.get('strInstructions', '').strip(),
                    tags=meal.get('strTags', '').strip(),
                    youtube_url=meal.get('strYoutube', '').strip(),
                    source_url=meal.get('strSource', '').strip(),
                    image_url=meal.get('strMealThumb', '').strip(),
                    country=meal.get('strArea', '').strip(),  # Same as area
                    description=f"Category: {meal.get('strCategory', '')} | Cuisine: {meal.get('strArea', '')}",
                )
                
                imported += 1
                print(f"✅ Imported: {recipe.name}")
                
            except Exception as e:
                errors.append(str(e))
                print(f"❌ Error importing {meal.get('strMeal', 'Unknown')}: {e}")
        
        print(f"\n📊 IMPORT SUMMARY:")
        print(f"   Total meals: {len(meals)}")
        print(f"   Imported: {imported}")
        print(f"   Errors: {len(errors)}")
        print(f"   Now in database: {Recipe.objects.count()} recipes")
        
        if imported > 0:
            print(f"\n📋 SAMPLE RECIPES:")
            for recipe in Recipe.objects.order_by('?')[:3]:  # Random 3
                print(f"  • {recipe.name} ({recipe.area}) - {recipe.category}")
