import json
import os
from django.core.management.base import BaseCommand
from django.db import connection

class Command(BaseCommand):
    help = 'Import any remaining meals not yet in database'
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"File not found: {file_path}"))
            return
        
        # Load JSON
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        meals = data.get('meals', [])
        
        if not meals:
            self.stdout.write(self.style.ERROR("No meals found in JSON!"))
            return
        
        self.stdout.write(f"Found {len(meals)} meals in JSON file")
        
        # Get existing recipe IDs
        with connection.cursor() as cursor:
            cursor.execute("SELECT recipe_id FROM recipes_recipe WHERE recipe_id IS NOT NULL")
            existing_ids = {row[0] for row in cursor.fetchall()}
        
        self.stdout.write(f"Found {len(existing_ids)} existing recipes in database")
        
        # Find meals not yet imported
        to_import = []
        for meal in meals:
            meal_id = meal.get('idMeal', '').strip()
            if meal_id and meal_id not in existing_ids:
                to_import.append(meal)
        
        self.stdout.write(f"Found {len(to_import)} new meals to import")
        
        if not to_import:
            self.stdout.write(self.style.SUCCESS("✅ All meals already imported!"))
            return
        
        # Import new meals
        imported = 0
        with connection.cursor() as cursor:
            for idx, meal in enumerate(to_import, 1):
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
                    
                    # Insert
                    cursor.execute('''
                        INSERT INTO recipes_recipe 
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
                    
                    imported += 1
                    self.stdout.write(f"  [{idx}/{len(to_import)}] ✅ {meal_name}")
                    
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"  [{idx}] ❌ {str(e)[:50]}"))
        
        # Final count
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM recipes_recipe")
            total = cursor.fetchone()[0]
        
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Import complete!\n"
            f"   New recipes imported: {imported}\n"
            f"   Total recipes now: {total}\n"
            f"   Recipes in JSON: {len(meals)}"
        ))
