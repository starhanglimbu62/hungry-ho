import json
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from recipes.models import Recipe
import sys

class Command(BaseCommand):
    help = 'Import recipes from local_recipes.json (field-safe version)'
    
    def add_arguments(self, parser):
        parser.add_argument('--test', type=int, default=5, help='Import test number of recipes')
        parser.add_argument('--all', action='store_true', help='Import all recipes')
        parser.add_argument('--skip-existing', action='store_true', help='Skip recipes that already exist')
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        test_count = options.get('test', 5)
        import_all = options.get('all', False)
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        with open(file_path, 'r', encoding='utf-8') as f:
            recipes_data = json.load(f)
        
        total_recipes = len(recipes_data)
        
        if not import_all:
            recipes_data = recipes_data[:test_count]
            self.stdout.write(f"TEST MODE: Importing {test_count} of {total_recipes} recipes...")
        else:
            self.stdout.write(f"Importing all {total_recipes} recipes...")
        
        imported = 0
        skipped = 0
        errors = []
        
        # Get available fields from Recipe model
        model_fields = [field.name for field in Recipe._meta.fields]
        self.stdout.write(f"📋 Available model fields: {', '.join(model_fields)}")
        
        for idx, recipe_data in enumerate(recipes_data, 1):
            try:
                # Check if recipe already exists
                recipe_id = recipe_data.get('recipe_id', '').strip()
                if recipe_id and options.get('skip_existing'):
                    if Recipe.objects.filter(recipe_id=recipe_id).exists():
                        skipped += 1
                        continue
                
                # Build recipe data only for fields that exist
                recipe_kwargs = {}
                
                # Map simple fields that exist in the model
                simple_field_map = {
                    'recipe_id': 'recipe_id',
                    'name': 'name',
                    'country': 'country',
                    'region': 'region',
                    'description': 'description',
                    'servings': 'servings',
                    'difficulty': 'difficulty',
                    'spice_level': 'spice_level',
                    'prep_time': 'prep_time',
                    'cook_time': 'cook_time',
                    'total_time': 'total_time',
                }
                
                for json_field, model_field in simple_field_map.items():
                    if model_field in model_fields and json_field in recipe_data:
                        recipe_kwargs[model_field] = recipe_data[json_field]
                
                # Handle fields that might need transformation
                # emotion_tags (list to comma-separated string)
                if 'emotion_tags' in model_fields and 'emotion_tags' in recipe_data:
                    emotion_tags = recipe_data.get('emotion_tags', [])
                    if isinstance(emotion_tags, list):
                        recipe_kwargs['emotion_tags'] = ','.join(emotion_tags)
                
                # meal_type (list to comma-separated string)
                if 'meal_type' in model_fields and 'meal_type' in recipe_data:
                    meal_type = recipe_data.get('meal_type', [])
                    if isinstance(meal_type, list):
                        recipe_kwargs['meal_type'] = ','.join(meal_type)
                
                # instructions (list to text)
                if 'instructions' in model_fields and 'instructions' in recipe_data:
                    instructions = recipe_data.get('instructions', [])
                    if isinstance(instructions, list):
                        instructions_text = '\n'.join([
                            f"{i}. {step.get('instruction', '')}"
                            for i, step in enumerate(instructions, 1)
                        ])
                        recipe_kwargs['instructions'] = instructions_text
                
                # dietary info
                dietary_info = recipe_data.get('dietary_info', {})
                if 'is_vegetarian' in model_fields:
                    recipe_kwargs['is_vegetarian'] = dietary_info.get('vegetarian', False)
                if 'is_vegan' in model_fields:
                    recipe_kwargs['is_vegan'] = dietary_info.get('vegan', False)
                if 'is_gluten_free' in model_fields:
                    recipe_kwargs['is_gluten_free'] = dietary_info.get('gluten_free', False)
                
                # nutrition estimate
                nutrition = recipe_data.get('nutrition_estimate', {})
                if 'calories' in model_fields:
                    recipe_kwargs['calories'] = nutrition.get('calories', 0)
                if 'protein' in model_fields:
                    recipe_kwargs['protein'] = nutrition.get('protein', 0)
                if 'carbs' in model_fields:
                    recipe_kwargs['carbs'] = nutrition.get('carbs', 0)
                if 'fat' in model_fields:
                    recipe_kwargs['fat'] = nutrition.get('fat', 0)
                
                # image prompt
                if 'image_prompt' in model_fields and 'image_prompt' in recipe_data:
                    recipe_kwargs['image_prompt'] = recipe_data.get('image_prompt', '')
                
                # Create the recipe
                recipe = Recipe.objects.create(**recipe_kwargs)
                imported += 1
                
                # Show progress
                if imported % 10 == 0:
                    self.stdout.write(f"  [{idx}/{len(recipes_data)}] Imported {imported} recipes...")
                
            except Exception as e:
                error_msg = f"Error importing recipe {idx}: {str(e)}"
                errors.append(error_msg)
                skipped += 1
                self.stdout.write(self.style.ERROR(f"  [{idx}] {error_msg}"))
                
                # Show what we tried to save
                self.stdout.write(f"    Recipe data: {recipe_data.get('name', 'Unknown')}")
                self.stdout.write(f"    Tried to save: {recipe_kwargs.keys()}")
                break  # Stop on first error for debugging
        
        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Import complete!\n"
            f"   Total processed: {len(recipes_data)}\n"
            f"   Successfully imported: {imported}\n"
            f"   Skipped: {skipped}\n"
            f"   Errors: {len(errors)}"
        ))
        
        if errors:
            self.stdout.write(self.style.WARNING(f"First error: {errors[0] if errors else 'None'}"))
