from django.core.management.base import BaseCommand
import json
from recipes.models import Recipe, Ingredient, RecipeIngredient

class Command(BaseCommand):
    help = 'Import Nepali recipes from JSON database'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Path to JSON file')

    def handle(self, *args, **options):
        file_path = options['json_file']
        with open(file_path, 'r', encoding='utf-8') as fh:
            data = json.load(fh)

        created = 0
        updated = 0
        for item in data:
            slug = item.get('slug') or item.get('name', '').lower().replace(' ', '-')
            recipe_values = {
                'name_english': item.get('name', ''),
                'name_nepali': item.get('name_nepali', ''),
                'description': item.get('description', ''),
                'cooking_instructions': item.get('instructions', ''),
                'image_url': item.get('image_url', ''),
                'cuisine_region': item.get('region', '')
            }

            recipe, created_flag = Recipe.objects.update_or_create(slug=slug, defaults=recipe_values)
            if created_flag:
                created += 1
            else:
                updated += 1

            # Ingredients (best-effort)
            for ing in item.get('ingredients', []):
                name = ing.get('name')
                if not name:
                    continue
                ingredient, _ = Ingredient.objects.get_or_create(name_english=name, defaults={'name_nepali': ing.get('name_nepali', '')})
                RecipeIngredient.objects.get_or_create(recipe=recipe, ingredient=ingredient, defaults={
                    'quantity': ing.get('quantity', 0),
                    'unit': ing.get('unit', '')
                })

        self.stdout.write(self.style.SUCCESS(f'Import completed. Created: {created}, Updated: {updated}'))
