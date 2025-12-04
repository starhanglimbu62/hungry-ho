import json
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Import recipes from local_recipes.json - handles any structure'
    
    def add_arguments(self, parser):
        parser.add_argument('--test', type=int, default=5, help='Test with N recipes')
        parser.add_argument('--all', action='store_true', help='Import all recipes')
        parser.add_argument('--dry-run', action='store_true', help='Dry run without saving')
    
    def extract_recipes_list(self, data):
        """Extract recipes list from various JSON structures"""
        recipes_list = []
        
        if isinstance(data, list):
            # Data is already a list of recipes
            recipes_list = data
            self.stdout.write(f"Found {len(recipes_list)} recipes in list format")
            
        elif isinstance(data, dict):
            # Check common dictionary structures
            if 'recipes' in data:
                # Format: {"recipes": [...]}
                recipes_list = data['recipes']
                self.stdout.write(f"Found {len(recipes_list)} recipes in 'recipes' key")
                
            elif 'data' in data:
                # Format: {"data": [...]}
                recipes_list = data['data']
                self.stdout.write(f"Found {len(recipes_list)} recipes in 'data' key")
                
            elif 'items' in data:
                # Format: {"items": [...]}
                recipes_list = data['items']
                self.stdout.write(f"Found {len(recipes_list)} recipes in 'items' key")
                
            elif 'results' in data:
                # Format: {"results": [...]}
                recipes_list = data['results']
                self.stdout.write(f"Found {len(recipes_list)} recipes in 'results' key")
                
            elif 'hits' in data:
                # Format: {"hits": [...]} (common in search results)
                recipes_list = data['hits']
                self.stdout.write(f"Found {len(recipes_list)} recipes in 'hits' key")
                
            elif any(isinstance(v, list) for v in data.values()):
                # Find the first list value
                for key, value in data.items():
                    if isinstance(value, list) and value:
                        recipes_list = value
                        self.stdout.write(f"Found {len(recipes_list)} recipes in '{key}' key")
                        break
                        
            else:
                # Try to use dict values as recipes
                recipes_list = list(data.values())
                self.stdout.write(f"Using dict values as recipes: {len(recipes_list)} items")
        
        return recipes_list
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # Extract recipes from the JSON structure
        recipes_data = self.extract_recipes_list(raw_data)
        
        if not recipes_data:
            self.stdout.write(self.style.ERROR("No recipes found in JSON file!"))
            self.stdout.write(f"Raw data type: {type(raw_data)}")
            if isinstance(raw_data, dict):
                self.stdout.write(f"Dictionary keys: {list(raw_data.keys())}")
            return
        
        # Limit for testing
        test_count = options.get('test', 5)
        import_all = options.get('all', False)
        dry_run = options.get('dry_run', False)
        
        if not import_all and not dry_run:
            recipes_data = recipes_data[:test_count]
            self.stdout.write(f"TEST MODE: Importing {len(recipes_data)} of {len(recipes_data)} recipes...")
        elif not import_all:
            recipes_data = recipes_data[:test_count]
            self.stdout.write(f"DRY RUN: Testing import of {len(recipes_data)} recipes...")
        else:
            self.stdout.write(f"Importing all {len(recipes_data)} recipes...")
        
        imported = 0
        skipped = 0
        errors = []
        
        # Get available fields from Recipe model
        model_fields = [field.name for field in Recipe._meta.fields]
        self.stdout.write(f"📋 Available model fields: {', '.join(model_fields)}")
        
        for idx, recipe_item in enumerate(recipes_data, 1):
            try:
                # Handle case where recipe might be a dict with recipe inside
                if isinstance(recipe_item, dict) and 'recipe' in recipe_item:
                    recipe_data = recipe_item['recipe']
                elif isinstance(recipe_item, dict) and 'fields' in recipe_item:
                    recipe_data = recipe_item['fields']
                elif isinstance(recipe_item, dict) and 'source' in recipe_item:
                    recipe_data = recipe_item['source']
                else:
                    recipe_data = recipe_item
                
                # If recipe_data is not a dict, skip
                if not isinstance(recipe_data, dict):
                    self.stdout.write(f"  [{idx}] Skipping non-dict item: {type(recipe_data)}")
                    skipped += 1
                    continue
                
                # Get recipe ID or generate one
                recipe_id = recipe_data.get('recipe_id', '')
                if not recipe_id:
                    recipe_id = recipe_data.get('id', f'auto_{idx}')
                
                # Skip if recipe already exists
                if recipe_id and Recipe.objects.filter(recipe_id=recipe_id).exists():
                    self.stdout.write(f"  [{idx}] Skipping duplicate: {recipe_id}")
                    skipped += 1
                    continue
                
                # Build recipe data safely
                recipe_kwargs = {
                    'recipe_id': str(recipe_id),
                    'name': recipe_data.get('name', f'Recipe {idx}'),
                }
                
                # Add optional fields if they exist in model and data
                optional_fields = [
                    'country', 'region', 'description', 'servings',
                    'difficulty', 'spice_level', 'prep_time', 'cook_time',
                    'total_time', 'calories', 'protein', 'carbs', 'fat',
                    'image_prompt'
                ]
                
                for field in optional_fields:
                    if field in model_fields and field in recipe_data:
                        recipe_kwargs[field] = recipe_data[field]
                
                # Handle list fields
                if 'emotion_tags' in model_fields:
                    emotion_tags = recipe_data.get('emotion_tags', [])
                    if isinstance(emotion_tags, list):
                        recipe_kwargs['emotion_tags'] = ','.join(str(tag) for tag in emotion_tags)
                
                if 'meal_type' in model_fields:
                    meal_type = recipe_data.get('meal_type', [])
                    if isinstance(meal_type, list):
                        recipe_kwargs['meal_type'] = ','.join(str(mt) for mt in meal_type)
                
                # Handle instructions
                if 'instructions' in model_fields:
                    instructions = recipe_data.get('instructions', [])
                    if isinstance(instructions, list):
                        instructions_text = '\n'.join([
                            f"{i}. {step.get('instruction', step) if isinstance(step, dict) else step}"
                            for i, step in enumerate(instructions, 1)
                        ])
                        recipe_kwargs['instructions'] = instructions_text
                
                # Handle dietary info
                dietary_info = recipe_data.get('dietary_info', {})
                if not isinstance(dietary_info, dict):
                    dietary_info = {}
                
                for field, model_field in [
                    ('vegetarian', 'is_vegetarian'),
                    ('vegan', 'is_vegan'),
                    ('gluten_free', 'is_gluten_free')
                ]:
                    if model_field in model_fields:
                        recipe_kwargs[model_field] = dietary_info.get(field, False)
                
                # Handle nutrition estimate
                nutrition = recipe_data.get('nutrition_estimate', {})
                if not isinstance(nutrition, dict):
                    nutrition = {}
                
                for field in ['calories', 'protein', 'carbs', 'fat']:
                    if field in model_fields and field in nutrition:
                        recipe_kwargs[field] = nutrition[field]
                
                if not dry_run:
                    # Create the recipe
                    recipe = Recipe.objects.create(**recipe_kwargs)
                    imported += 1
                    
                    # Show progress
                    if imported % 10 == 0 or imported == len(recipes_data):
                        self.stdout.write(f"  [{idx}/{len(recipes_data)}] Imported {imported}: {recipe.name}")
                else:
                    imported += 1
                    self.stdout.write(f"  [{idx}] Would import: {recipe_kwargs.get('name', 'Unknown')}")
                    
            except Exception as e:
                error_msg = f"Error importing item {idx}: {str(e)}"
                errors.append(error_msg)
                skipped += 1
                self.stdout.write(self.style.ERROR(f"  [{idx}] {error_msg}"))
                
                # Show data for debugging
                self.stdout.write(f"    Data keys: {list(recipe_data.keys()) if isinstance(recipe_data, dict) else 'Not dict'}")
                
                # Stop on first error in test mode
                if not import_all and len(errors) > 0:
                    break
        
        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Import complete!\n"
            f"   Total processed: {len(recipes_data)}\n"
            f"   Successfully imported: {imported}\n"
            f"   Skipped: {skipped}\n"
            f"   Errors: {len(errors)}"
        ))
        
        if errors and not import_all:
            self.stdout.write(self.style.WARNING(f"First error: {errors[0]}"))
        
        if dry_run:
            self.stdout.write(self.style.WARNING("⚠️  DRY RUN - No data was saved"))
