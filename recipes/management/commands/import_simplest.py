import json
import os
from django.core.management.base import BaseCommand
from recipes.models import Recipe

class Command(BaseCommand):
    help = 'Simplest import - just tries to import whatever is in the JSON'
    
    def handle(self, *args, **options):
        file_path = "data/local_recipes.json"
        
        if not os.path.exists(file_path):
            self.stdout.write(f"❌ File not found: {file_path}")
            return
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.stdout.write(f"📊 JSON type: {type(data)}")
        
        # Try to figure out what we have
        recipes_to_import = []
        
        if isinstance(data, list):
            self.stdout.write(f"Found list with {len(data)} items")
            recipes_to_import = data[:5]  # Just first 5 for testing
        elif isinstance(data, dict):
            self.stdout.write(f"Found dict with keys: {list(data.keys())}")
            # Try to find recipes
            for key, value in data.items():
                if isinstance(value, list):
                    self.stdout.write(f"  Key '{key}' has list with {len(value)} items")
                    recipes_to_import = value[:5]  # Just first 5
                    break
        
        if not recipes_to_import:
            self.stdout.write("❌ Could not find recipes to import")
            return
        
        self.stdout.write(f"Will try to import {len(recipes_to_import)} items")
        
        imported = 0
        errors = []
        
        for idx, item in enumerate(recipes_to_import, 1):
            self.stdout.write(f"\n[{idx}] Processing item of type: {type(item)}")
            
            if isinstance(item, dict):
                self.stdout.write(f"  Dict keys: {list(item.keys())}")
                
                # Try to extract basic info
                name = item.get('name', f'Recipe {idx}')
                recipe_id = item.get('recipe_id', item.get('id', f'auto_{idx}'))
                country = item.get('country', '')
                
                self.stdout.write(f"  Name: {name}")
                self.stdout.write(f"  ID: {recipe_id}")
                self.stdout.write(f"  Country: {country}")
                
                try:
                    # Try to create with minimal fields
                    recipe = Recipe.objects.create(
                        recipe_id=str(recipe_id),
                        name=str(name),
                        country=str(country)
                    )
                    
                    # Try to add description if it exists
                    if 'description' in item:
                        recipe.description = str(item['description'])
                        recipe.save()
                    
                    imported += 1
                    self.stdout.write(f"  ✅ Created recipe: {recipe}")
                    
                except Exception as e:
                    errors.append(str(e))
                    self.stdout.write(f"  ❌ Error: {e}")
            else:
                self.stdout.write(f"  Skipping non-dict item")
                errors.append(f"Item {idx} is not a dict")
        
        self.stdout.write(f"\n📊 Summary:")
        self.stdout.write(f"  Attempted: {len(recipes_to_import)}")
        self.stdout.write(f"  Imported: {imported}")
        self.stdout.write(f"  Errors: {len(errors)}")
        
        if imported > 0:
            # Show what we imported
            latest = Recipe.objects.order_by('-id').first()
            self.stdout.write(f"\n📋 Latest imported recipe:")
            self.stdout.write(f"  Name: {latest.name}")
            self.stdout.write(f"  ID: {latest.recipe_id}")
            self.stdout.write(f"  Country: {latest.country}")
