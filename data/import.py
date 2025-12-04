# recipes/management/commands/import_recipes.py
import json
from django.core.management.base import BaseCommand
from django.db import transaction
from recipes.models import Recipe, Ingredient, Instruction
from datetime import datetime
import os

class Command(BaseCommand):
    help = 'Import recipes from JSON file'
    
    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Path to JSON file')
        parser.add_argument('--clear', action='store_true', help='Clear existing recipes')
    
    def handle(self, *args, **options):
        file_path = options['file_path']
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        if options['clear']:
            self.stdout.write("Clearing existing recipes...")
            Recipe.objects.all().delete()
        
        with open(file_path, 'r', encoding='utf-8') as f:
            recipes_data = json.load(f)
        
        self.stdout.write(f"Found {len(recipes_data)} recipes to import")
        
        imported_count = 0
        skipped_count = 0
        
        with transaction.atomic():
            for recipe_data in recipes_data:
                try:
                    # Check if recipe already exists
                    if Recipe.objects.filter(recipe_id=recipe_data.get('recipe_id')).exists():
                        self.stdout.write(f"Skipping duplicate: {recipe_data.get('name')}")
                        skipped_count += 1
                        continue
                    
                    # Create recipe
                    recipe = Recipe.objects.create(
                        recipe_id=recipe_data.get('recipe_id', ''),
                        strMeal=recipe_data.get('name', ''),
                        strCategory=recipe_data.get('region', ''),
                        strArea=recipe_data.get('country', ''),
                        strInstructions='\n'.join([f"{step['step']}. {step['instruction']}" 
                                                 for step in recipe_data.get('instructions', [])]),
                        strMealThumb='',  # Will be set later if you have images
                        strTags=','.join(recipe_data.get('emotion_tags', [])),
                        strYoutube='',
                        strSource='',
                        strImageSource='',
                        strCreativeCommonsConfirmed='',
                        dateModified=datetime.now(),
                        
                        # Your custom fields
                        description=recipe_data.get('description', ''),
                        prep_time=recipe_data.get('prep_time', 0),
                        cook_time=recipe_data.get('cook_time', 0),
                        total_time=recipe_data.get('total_time', 0),
                        difficulty=recipe_data.get('difficulty', 'medium'),
                        servings=recipe_data.get('servings', 4),
                        spice_level=recipe_data.get('spice_level', 'medium'),
                        is_vegetarian=recipe_data.get('dietary_info', {}).get('vegetarian', False),
                        is_vegan=recipe_data.get('dietary_info', {}).get('vegan', False),
                        is_gluten_free=recipe_data.get('dietary_info', {}).get('gluten_free', False),
                        calories=recipe_data.get('nutrition_estimate', {}).get('calories', 0),
                        protein=recipe_data.get('nutrition_estimate', {}).get('protein', 0),
                        carbs=recipe_data.get('nutrition_estimate', {}).get('carbs', 0),
                        fat=recipe_data.get('nutrition_estimate', {}).get('fat', 0),
                    )
                    
                    # Create ingredients
                    for ing_data in recipe_data.get('ingredients', []):
                        # Create or get ingredient
                        ingredient, created = Ingredient.objects.get_or_create(
                            name=ing_data.get('name', '').lower(),
                            defaults={
                                'category': ing_data.get('category', ''),
                                'unit': ing_data.get('unit', ''),
                            }
                        )
                        
                        # Link to recipe (assuming you have a RecipeIngredient model)
                        # If not, you might need to add ingredients differently
                        recipe.ingredients.add(ingredient)
                    
                    # Create instructions
                    for inst_data in recipe_data.get('instructions', []):
                        Instruction.objects.create(
                            recipe=recipe,
                            step_number=inst_data.get('step', 0),
                            instruction_text=inst_data.get('instruction', '')
                        )
                    
                    imported_count += 1
                    
                    if imported_count % 100 == 0:
                        self.stdout.write(f"Imported {imported_count} recipes...")
                        
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error importing {recipe_data.get('name')}: {str(e)}"))
                    skipped_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f"Import complete! Imported: {imported_count}, Skipped: {skipped_count}"
        ))