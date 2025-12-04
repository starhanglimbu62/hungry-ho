import json
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Import recipes from local_recipes.json'
    
    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Clear existing recipes first')
        parser.add_argument('--limit', type=int, help='Limit number of recipes to import')
        parser.add_argument('--dry-run', action='store_true', help='Dry run without saving')
        parser.add_argument('--test', type=int, default=0, help='Import test number of recipes')
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        limit = options.get('limit')
        dry_run = options.get('dry_run', False)
        test_count = options.get('test', 0)
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        if options['clear'] and not dry_run:
            self.stdout.write("Clearing existing recipes...")
            Recipe.objects.all().delete()
        
        with open(file_path, 'r', encoding='utf-8') as f:
            recipes_data = json.load(f)
        
        total_recipes = len(recipes_data)
        
        if test_count > 0:
            recipes_data = recipes_data[:test_count]
            self.stdout.write(f"TEST MODE: Importing {test_count} of {total_recipes} recipes...")
        elif limit:
            recipes_data = recipes_data[:limit]
            self.stdout.write(f"Importing {limit} of {total_recipes} recipes...")
        else:
            self.stdout.write(f"Importing all {total_recipes} recipes...")
        
        imported = 0
        skipped = 0
        errors = []
        
        for idx, recipe_data in enumerate(recipes_data, 1):
            try:
                # Skip if recipe_id already exists
                recipe_id = recipe_data.get('recipe_id', '').strip()
                if recipe_id and Recipe.objects.filter(recipe_id=recipe_id).exists():
                    self.stdout.write(f"  [{idx}/{len(recipes_data)}] Skipping duplicate: {recipe_data.get('name', 'Unknown')}")
                    skipped += 1
                    continue
                
                # Map JSON fields to Recipe model
                recipe_kwargs = {
                    'recipe_id': recipe_id,
                    'name': recipe_data.get('name', ''),
                    'country': recipe_data.get('country', ''),
                    'region': recipe_data.get('region', ''),
                    'description': recipe_data.get('description', ''),
                    
                    
                    
                    'difficulty': recipe_data.get('difficulty', 'medium').lower(),
                    'servings': recipe_data.get('servings', 4),
                    'spice_level': recipe_data.get('spice_level', 'medium').lower(),
                }
                
                # Handle emotion_tags (list to comma-separated string)
                emotion_tags = recipe_data.get('emotion_tags', [])
                if isinstance(emotion_tags, list):
                    recipe_kwargs['emotion_tags'] = ','.join(emotion_tags)
                
                # Handle meal_type (list to comma-separated string)
                meal_type = recipe_data.get('meal_type', [])
                if isinstance(meal_type, list):
                    recipe_kwargs['meal_type'] = ','.join(meal_type)
                
                # Handle instructions (list of dicts to text)
                instructions = recipe_data.get('instructions', [])
                if isinstance(instructions, list):
                    instructions_text = '\n'.join([
                        f"{i}. {step.get('instruction', '')}"
                        for i, step in enumerate(instructions, 1)
                    ])
                    recipe_kwargs['instructions'] = instructions_text
                
                # Handle dietary info
                dietary_info = recipe_data.get('dietary_info', {})
                recipe_kwargs.update({
                    'is_vegetarian': dietary_info.get('vegetarian', False),
                    'is_vegan': dietary_info.get('vegan', False),
                    'is_gluten_free': dietary_info.get('gluten_free', False),
                })
                
                # Handle nutrition estimate
                nutrition = recipe_data.get('nutrition_estimate', {})
                recipe_kwargs.update({
                    'calories': nutrition.get('calories', 0),
                    'protein': nutrition.get('protein', 0),
                    'carbs': nutrition.get('carbs', 0),
                    'fat': nutrition.get('fat', 0),
                })
                
                # Handle image prompt
                recipe_kwargs['image_prompt'] = recipe_data.get('image_prompt', '')
                
                if not dry_run:
                    # Create the recipe
                    recipe = Recipe.objects.create(**recipe_kwargs)
                    imported += 1
                    
                    # Progress update
                    if imported % 100 == 0:
                        self.stdout.write(f"  [{idx}/{len(recipes_data)}] Imported {imported} recipes...")
                else:
                    imported += 1
                    
            except Exception as e:
                error_msg = f"Error importing '{recipe_data.get('name', 'Unknown')}': {str(e)}"
                errors.append(error_msg)
                skipped += 1
                if len(errors) <= 5:  # Show first 5 errors
                    self.stdout.write(self.style.WARNING(f"  [{idx}] {error_msg}"))
        
        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"\n? Import complete!\n"
            f"   Total processed: {len(recipes_data)}\n"
            f"   Successfully imported: {imported}\n"
            f"   Skipped: {skipped}\n"
            f"   Errors: {len(errors)}"
        ))
        
        if errors:
            self.stdout.write(self.style.WARNING(f"   First 5 errors shown, total: {len(errors)}"))
            for i, error in enumerate(errors[:5], 1):
                self.stdout.write(self.style.WARNING(f"     {i}. {error}"))
        
        if dry_run:
            self.stdout.write(self.style.WARNING("??  DRY RUN - No data was saved"))
