from django.core.management.base import BaseCommand
import json

from recipes.models import Recipe, RecipeIngredient


class Command(BaseCommand):
    help = 'Import recipes from a JSON file (schema-aligned best-effort importer).'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Path to JSON file')

    def handle(self, *args, **options):
        file_path = options['json_file']
        with open(file_path, 'r', encoding='utf-8') as fh:
            data = json.load(fh)

        if isinstance(data, dict) and 'recipes' in data and isinstance(data['recipes'], list):
            data = data['recipes']
        if not isinstance(data, list):
            raise ValueError('Expected a JSON list of recipes (or {"recipes": [...]})')

        created = 0
        updated = 0

        for item in data:
            if not isinstance(item, dict):
                continue

            name = (item.get('name') or item.get('name_english') or item.get('title') or '').strip()
            if not name:
                continue

            recipe_id = (item.get('recipe_id') or item.get('id') or item.get('slug') or '')
            recipe_id = str(recipe_id).strip() or None
            lookup = {'recipe_id': recipe_id} if recipe_id else {'name': name}

            defaults = {
                'name': name,
                'description': item.get('description', '') or '',
                'instructions': item.get('instructions', '') or item.get('cooking_instructions', '') or '',
                'country': item.get('country', '') or item.get('cuisine_region', '') or item.get('region', '') or '',
                'region': item.get('region', '') or '',
                'prep_time': int(item.get('prep_time') or 0),
                'cook_time': int(item.get('cook_time') or 0),
                'total_time': int(item.get('total_time') or 0),
                'difficulty': (item.get('difficulty') or item.get('difficulty_level') or 'medium') or 'medium',
                'servings': int(item.get('servings') or 4),
                'spice_level': (item.get('spice_level') or 'medium') or 'medium',
                'emotion_tags': self._to_csv(item.get('emotion_tags')),
                'meal_type': self._to_csv(item.get('meal_type') or item.get('recipe_type')),
                'is_vegetarian': bool(item.get('is_vegetarian', False)),
                'is_vegan': bool(item.get('is_vegan', False)),
                'is_gluten_free': bool(item.get('is_gluten_free', False)),
                'calories': int(item.get('calories') or 0),
                'protein': int(item.get('protein') or item.get('protein_g') or 0),
                'carbs': int(item.get('carbs') or item.get('carbs_g') or 0),
                'fat': int(item.get('fat') or item.get('fat_g') or 0),
                'image_prompt': item.get('image_prompt', '') or item.get('image_url', '') or '',
            }
            if recipe_id:
                defaults['recipe_id'] = recipe_id

            recipe, created_flag = Recipe.objects.update_or_create(defaults=defaults, **lookup)
            if created_flag:
                created += 1
            else:
                updated += 1

            ingredients = item.get('ingredients')
            if isinstance(ingredients, list):
                recipe.ingredients.all().delete()
                for order, ing in enumerate(ingredients):
                    if isinstance(ing, str):
                        ing_name = ing.strip()
                        if not ing_name:
                            continue
                        RecipeIngredient.objects.create(recipe=recipe, name=ing_name, quantity=1, unit='', original_text=ing_name, order=order)
                        continue
                    if not isinstance(ing, dict):
                        continue
                    ing_name = (ing.get('name') or ing.get('ingredient') or '').strip()
                    if not ing_name:
                        continue
                    qty = ing.get('quantity', 1)
                    try:
                        qty = float(qty) if qty not in (None, '') else 1
                    except (TypeError, ValueError):
                        qty = 1
                    RecipeIngredient.objects.create(
                        recipe=recipe,
                        name=ing_name,
                        quantity=qty,
                        unit=(ing.get('unit') or '')[:20],
                        notes=ing.get('notes', '') or '',
                        original_text=ing.get('original_text', '') or '',
                        order=order,
                    )

        self.stdout.write(self.style.SUCCESS(f'Import completed. Created: {created}, Updated: {updated}'))

    def _to_csv(self, value):
        if isinstance(value, list):
            return ','.join(str(v).strip() for v in value if str(v).strip())
        if value is None:
            return ''
        return str(value).strip()
