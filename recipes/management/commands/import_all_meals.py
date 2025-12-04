import json
import os
from django.core.management.base import BaseCommand
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Import ALL meals from local_recipes.json'
    
    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Clear existing recipes first')
        parser.add_argument('--test', type=int, default=0, help='Test with N meals')
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        # Clear existing if requested
        if options['clear']:
            self.stdout.write("Clearing existing recipes...")
            Recipe.objects.all().delete()
        
        # Load data
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        meals = data.get('meals', [])
        
        if not meals:
            self.stdout.write(self.style.ERROR("No meals found in JSON!"))
            return
        
        total_meals = len(meals)
        
        # Limit for testing
        test_count = options.get('test', 0)
        if test_count > 0:
            meals = meals[:test_count]
            self.stdout.write(f"TEST MODE: Importing {len(meals)} of {total_meals} meals...")
        else:
            self.stdout.write(f"Importing all {total_meals} meals...")
        
        imported = 0
        skipped = 0
        errors = []
        
        for idx, meal in enumerate(meals, 1):
            try:
                meal_id = meal.get('idMeal', '').strip()
                meal_name = meal.get('strMeal', f'Meal {idx}').strip()
                
                # Skip if already exists
                if meal_id and Recipe.objects.filter(recipe_id=meal_id).exists():
                    skipped += 1
                    if skipped <= 3:  # Only show first 3 skips
                        self.stdout.write(f"  [{idx}] ⏭️  Skipping duplicate: {meal_name}")
                    continue
                
                # Create recipe
                recipe = Recipe.objects.create(
                    recipe_id=meal_id,
                    name=meal_name,
                    country=meal.get('strArea', '').strip(),
                    description=f"Category: {meal.get('strCategory', '')} | Area: {meal.get('strArea', '')}",
                    instructions=meal.get('strInstructions', '').strip(),
                    servings=4,
                    difficulty='medium',
                    spice_level='medium'
                )
                
                imported += 1
                
                # Show progress
                if imported % 10 == 0 or imported == len(meals):
                    self.stdout.write(f"  [{idx}/{len(meals)}] ✅ {recipe.name}")
                
            except Exception as e:
                error_msg = f"Error importing meal {idx}: {str(e)}"
                errors.append(error_msg)
                self.stdout.write(self.style.ERROR(f"  [{idx}] ❌ {str(e)[:100]}"))
                skipped += 1
        
        # Summary
        self.stdout.write(self.style.SUCCESS(
            f"\\n✅ Import complete!\\n"
            f"   Total processed: {len(meals)}\\n"
            f"   Successfully imported: {imported}\\n"
            f"   Skipped: {skipped}\\n"
            f"   Errors: {len(errors)}"
        ))
        
        if imported > 0:
            self.stdout.write(f"\\n📊 Total recipes in database: {Recipe.objects.count()}")
            
            # Show sample
            self.stdout.write(f"\\n📋 Sample imported recipes:")
            sample = Recipe.objects.order_by('-id')[:min(3, imported)]
            for recipe in sample:
                self.stdout.write(f"  • {recipe.name} ({recipe.country})")
