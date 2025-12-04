import json
import os
from django.core.management.base import BaseCommand
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Simple import for meals JSON - maps to existing Recipe model'
    
    def add_arguments(self, parser):
        parser.add_argument('--test', type=int, default=5, help='Test with N meals')
        parser.add_argument('--all', action='store_true', help='Import all meals')
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        meals = data.get('meals', [])
        
        if not meals:
            self.stdout.write(self.style.ERROR("No meals found in JSON!"))
            return
        
        self.stdout.write(f"Found {len(meals)} meals")
        
        # Limit for testing
        if not options.get('all'):
            meals = meals[:options.get('test', 5)]
            self.stdout.write(f"TEST MODE: Importing {len(meals)} meals")
        else:
            self.stdout.write(f"Importing all {len(meals)} meals")
        
        imported = 0
        errors = []
        
        for idx, meal in enumerate(meals, 1):
            try:
                meal_id = meal.get('idMeal', '').strip()
                meal_name = meal.get('strMeal', f'Meal {idx}').strip()
                
                # Skip if already exists
                if meal_id and Recipe.objects.filter(recipe_id=meal_id).exists():
                    self.stdout.write(f"  [{idx}] Skipping duplicate: {meal_name}")
                    continue
                
                # Collect ingredients for description
                ingredients = []
                for i in range(1, 21):
                    ingredient = meal.get(f'strIngredient{i}', '').strip()
                    measure = meal.get(f'strMeasure{i}', '').strip()
                    if ingredient and ingredient.lower() != 'null' and ingredient:
                        if measure and measure.lower() != 'null':
                            ingredients.append(f"{measure} {ingredient}")
                        else:
                            ingredients.append(ingredient)
                
                # Build recipe data
                recipe_data = {
                    'recipe_id': meal_id,
                    'name': meal_name,
                    'country': meal.get('strArea', '').strip(),
                    'description': f"Category: {meal.get('strCategory', '')} | Area: {meal.get('strArea', '')}" + 
                                  (f" | Tags: {meal.get('strTags', '')}" if meal.get('strTags') else ""),
                    'instructions': meal.get('strInstructions', '').strip(),
                    'servings': 4,  # Default
                    'difficulty': 'medium',  # Default
                }
                
                # Add ingredients to instructions if we found any
                if ingredients:
                    ingredients_text = "INGREDIENTS:\n" + "\n".join([f"• {ing}" for ing in ingredients])
                    recipe_data['instructions'] = ingredients_text + "\n\n" + recipe_data['instructions']
                
                # Create the recipe
                recipe = Recipe.objects.create(**recipe_data)
                imported += 1
                
                self.stdout.write(f"  [{idx}] ✅ {recipe.name}")
                
            except Exception as e:
                error_msg = f"Error importing meal {idx}: {str(e)}"
                errors.append(error_msg)
                self.stdout.write(self.style.ERROR(f"  [{idx}] ❌ {error_msg}"))
                
                # Debug info
                self.stdout.write(f"    Meal keys: {list(meal.keys())[:10]}...")
        
        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Import complete!\n"
            f"   Processed: {len(meals)}\n"
            f"   Imported: {imported}\n"
            f"   Errors: {len(errors)}"
        ))
        
        if imported > 0:
            # Show sample
            self.stdout.write(f"\n📋 Sample imported recipes:")
            sample_recipes = Recipe.objects.order_by('-id')[:min(3, imported)]
            for i, recipe in enumerate(sample_recipes, 1):
                self.stdout.write(f"  {i}. {recipe.name} ({recipe.country})")
