import json
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Import recipes from local_recipes.json (meals structure)'
    
    def add_arguments(self, parser):
        parser.add_argument('--test', type=int, default=5, help='Import test number of recipes')
        parser.add_argument('--all', action='store_true', help='Import all recipes')
        parser.add_argument('--clear', action='store_true', help='Clear existing recipes first')
        parser.add_argument('--dry-run', action='store_true', help='Dry run without saving')
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        # Clear existing recipes if requested
        if options['clear'] and not options['dry_run']:
            self.stdout.write("Clearing existing recipes...")
            Recipe.objects.all().delete()
        
        # Load JSON
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract meals list
        if 'meals' not in data or not isinstance(data['meals'], list):
            self.stdout.write(self.style.ERROR("JSON doesn't contain 'meals' list!"))
            return
        
        meals_data = data['meals']
        self.stdout.write(f"📊 Found {len(meals_data)} meals in JSON")
        
        # Limit for testing
        test_count = options.get('test', 5)
        import_all = options.get('all', False)
        dry_run = options.get('dry_run', False)
        
        if not import_all:
            meals_data = meals_data[:test_count]
            self.stdout.write(f"TEST MODE: Importing {len(meals_data)} of {len(data['meals'])} meals...")
        else:
            self.stdout.write(f"Importing all {len(meals_data)} meals...")
        
        imported = 0
        skipped = 0
        errors = []
        
        # Get available fields from Recipe model
        model_fields = [field.name for field in Recipe._meta.fields]
        self.stdout.write(f"📋 Available model fields: {', '.join(model_fields)}")
        
        for idx, meal in enumerate(meals_data, 1):
            if not isinstance(meal, dict):
                self.stdout.write(f"  [{idx}] Skipping non-dict item")
                skipped += 1
                continue
            
            try:
                # Extract meal data
                meal_id = meal.get('idMeal', '').strip()
                meal_name = meal.get('strMeal', f'Meal {idx}').strip()
                
                # Skip if already exists
                if meal_id and Recipe.objects.filter(recipe_id=meal_id).exists():
                    self.stdout.write(f"  [{idx}] Skipping duplicate: {meal_name}")
                    skipped += 1
                    continue
                
                # Map meal data to recipe fields
                recipe_kwargs = {
                    'recipe_id': meal_id,
                    'name': meal_name,
                    'category': meal.get('strCategory', ''),
                    'area': meal.get('strArea', ''),
                    'instructions': meal.get('strInstructions', ''),
                }
                
                # Only keep fields that exist in the model
                filtered_kwargs = {}
                for key, value in recipe_kwargs.items():
                    if key in model_fields:
                        filtered_kwargs[key] = value
                
                # Add description (combine category and area)
                if 'description' in model_fields:
                    description_parts = []
                    if meal.get('strCategory'):
                        description_parts.append(f"Category: {meal['strCategory']}")
                    if meal.get('strArea'):
                        description_parts.append(f"Cuisine: {meal['strArea']}")
                    if meal.get('strTags'):
                        description_parts.append(f"Tags: {meal['strTags']}")
                    
                    filtered_kwargs['description'] = ' | '.join(description_parts)
                
                # Handle ingredients (meal has strIngredient1, strIngredient2, etc.)
                ingredients = []
                for i in range(1, 21):  # MealDB API uses up to 20 ingredients
                    ingredient_key = f'strIngredient{i}'
                    measure_key = f'strMeasure{i}'
                    
                    ingredient = meal.get(ingredient_key, '').strip()
                    measure = meal.get(measure_key, '').strip()
                    
                    if ingredient and ingredient.lower() != 'null' and ingredient.lower() != '':
                        if measure and measure.lower() != 'null':
                            ingredients.append(f"{measure} {ingredient}")
                        else:
                            ingredients.append(ingredient)
                
                if ingredients and 'instructions' in model_fields:
                    # Add ingredients to instructions
                    current_instructions = filtered_kwargs.get('instructions', '')
                    ingredients_text = "INGREDIENTS:\n" + "\n".join([f"• {ing}" for ing in ingredients])
                    filtered_kwargs['instructions'] = ingredients_text + "\n\nINSTRUCTIONS:\n" + current_instructions
                
                # Set default values for required fields
                if 'name' not in filtered_kwargs:
                    filtered_kwargs['name'] = meal_name
                
                if 'country' in model_fields and not filtered_kwargs.get('country'):
                    filtered_kwargs['country'] = meal.get('strArea', '')
                
                if 'servings' in model_fields and 'servings' not in filtered_kwargs:
                    filtered_kwargs['servings'] = 4
                
                if 'difficulty' in model_fields and 'difficulty' not in filtered_kwargs:
                    filtered_kwargs['difficulty'] = 'medium'
                
                # Create or dry-run
                if not dry_run:
                    recipe = Recipe.objects.create(**filtered_kwargs)
                    imported += 1
                    
                    # Show progress
                    if imported % 5 == 0:
                        self.stdout.write(f"  [{idx}/{len(meals_data)}] Imported {imported}: {recipe.name}")
                    elif imported <= 3 or imported == len(meals_data):
                        self.stdout.write(f"  [{idx}] Imported: {recipe.name}")
                else:
                    imported += 1
                    self.stdout.write(f"  [{idx}] Would import: {meal_name}")
                
            except Exception as e:
                error_msg = f"Error importing meal {idx}: {str(e)}"
                errors.append(error_msg)
                skipped += 1
                self.stdout.write(self.style.ERROR(f"  [{idx}] {error_msg}"))
                
                # Show meal keys for debugging
                self.stdout.write(f"    Meal keys: {list(meal.keys())}")
        
        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Import complete!\n"
            f"   Total processed: {len(meals_data)}\n"
            f"   Successfully imported: {imported}\n"
            f"   Skipped: {skipped}\n"
            f"   Errors: {len(errors)}"
        ))
        
        if errors:
            self.stdout.write(self.style.WARNING(f"First error: {errors[0] if errors else 'None'}"))
        
        if dry_run:
            self.stdout.write(self.style.WARNING("⚠️  DRY RUN - No data was saved"))
        
        # Show sample of imported recipes
        if not dry_run and imported > 0:
            self.stdout.write(f"\n📋 Sample imported recipes:")
            recent_recipes = Recipe.objects.order_by('-id')[:min(3, imported)]
            for i, recipe in enumerate(recent_recipes, 1):
                self.stdout.write(f"  {i}. {recipe.name} ({recipe.country if hasattr(recipe, 'country') else 'N/A'})")
