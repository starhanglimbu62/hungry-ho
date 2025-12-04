import json
import os
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.utils import IntegrityError

class Command(BaseCommand):
    help = 'Import meals using raw SQL (safe for missing RecipeIngredient table)'
    
    def add_arguments(self, parser):
        parser.add_argument('--test', type=int, default=0, help='Test with N meals')
        parser.add_argument('--clear', action='store_true', help='Clear table first (careful!)')
    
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
        
        # Limit for testing
        test_count = options.get('test', 0)
        if test_count > 0:
            meals = meals[:test_count]
            self.stdout.write(f"TEST MODE: Importing {len(meals)} meals...")
        else:
            self.stdout.write(f"Importing all {len(meals)} meals...")
        
        # Clear table if requested
        if options['clear']:
            self.stdout.write("Clearing recipes_recipe table...")
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM recipes_recipe")
        
        imported = 0
        skipped = 0
        errors = []
        
        with connection.cursor() as cursor:
            for idx, meal in enumerate(meals, 1):
                try:
                    meal_id = meal.get('idMeal', '').strip()
                    meal_name = meal.get('strMeal', f'Meal {idx}').strip()
                    country = meal.get('strArea', '').strip()
                    category = meal.get('strCategory', '').strip()
                    instructions = meal.get('strInstructions', '').strip()
                    
                    # Build description
                    desc_parts = []
                    if category:
                        desc_parts.append(f"Category: {category}")
                    if country:
                        desc_parts.append(f"Area: {country}")
                    description = ' | '.join(desc_parts)
                    
                    # Insert using raw SQL
                    cursor.execute('''
                        INSERT OR IGNORE INTO recipes_recipe 
                        (recipe_id, name, description, instructions, country, servings, difficulty, spice_level)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        meal_id,
                        meal_name,
                        description,
                        instructions,
                        country,
                        4,
                        'medium',
                        'medium'
                    ))
                    
                    if cursor.rowcount > 0:
                        imported += 1
                        if imported % 10 == 0:
                            self.stdout.write(f"  [{idx}] ✅ {meal_name}")
                    else:
                        skipped += 1
                        
                except IntegrityError:
                    skipped += 1
                except Exception as e:
                    errors.append(str(e))
                    self.stdout.write(self.style.ERROR(f"  [{idx}] ❌ {str(e)[:50]}"))
        
        # Summary
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM recipes_recipe")
            total = cursor.fetchone()[0]
        
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Import complete!\n"
            f"   Processed: {len(meals)}\n"
            f"   Imported: {imported}\n"
            f"   Skipped: {skipped}\n"
            f"   Total in database: {total}\n"
            f"   Errors: {len(errors)}"
        ))
        
        if imported > 0:
            self.stdout.write(f"\n📋 Sample:")
            with connection.cursor() as cursor:
                cursor.execute("SELECT name, country FROM recipes_recipe ORDER BY id DESC LIMIT 3")
                for name, country in cursor.fetchall():
                    self.stdout.write(f"  • {name} ({country})")
