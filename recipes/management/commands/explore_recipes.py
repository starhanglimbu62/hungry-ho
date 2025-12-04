from django.core.management.base import BaseCommand
from django.db import connection

class Command(BaseCommand):
    help = 'Explore and manage recipes in the database'
    
    def add_arguments(self, parser):
        parser.add_argument('--count', action='store_true', help='Show count by country')
        parser.add_argument('--list', action='store_true', help='List all recipes')
        parser.add_argument('--sample', type=int, default=5, help='Show sample recipes')
        parser.add_argument('--search', type=str, help='Search for recipes by name')
        parser.add_argument('--delete-all', action='store_true', help='Delete all recipes (careful!)')
    
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM recipes_recipe")
            total = cursor.fetchone()[0]
            
            self.stdout.write(f"📊 Total recipes in database: {total}")
            
            # Show count by country
            if options['count']:
                self.stdout.write("\n🌍 Recipes by country:")
                cursor.execute("""
                    SELECT country, COUNT(*) as count 
                    FROM recipes_recipe 
                    WHERE country IS NOT NULL AND country != ''
                    GROUP BY country 
                    ORDER BY count DESC
                """)
                for country, count in cursor.fetchall():
                    self.stdout.write(f"  {country}: {count}")
            
            # List all recipes
            if options['list']:
                self.stdout.write("\n📋 All recipes:")
                cursor.execute("SELECT id, name, country FROM recipes_recipe ORDER BY name")
                for recipe_id, name, country in cursor.fetchall():
                    self.stdout.write(f"  {recipe_id:3} • {name} ({country})")
            
            # Show sample recipes
            if options['sample']:
                sample_size = options['sample']
                self.stdout.write(f"\n🎯 Sample of {sample_size} recipes:")
                cursor.execute(f"""
                    SELECT name, country, description, instructions 
                    FROM recipes_recipe 
                    ORDER BY RANDOM() 
                    LIMIT {sample_size}
                """)
                for name, country, description, instructions in cursor.fetchall():
                    self.stdout.write(f"\n  • {name}")
                    if country:
                        self.stdout.write(f"    Country: {country}")
                    if description:
                        self.stdout.write(f"    Description: {description[:80]}...")
                    if instructions:
                        instr_preview = instructions[:100].replace('\n', ' ')
                        self.stdout.write(f"    Instructions: {instr_preview}...")
            
            # Search recipes
            if options['search']:
                search_term = options['search'].lower()
                self.stdout.write(f"\n🔍 Searching for: {search_term}")
                cursor.execute("""
                    SELECT name, country, description 
                    FROM recipes_recipe 
                    WHERE LOWER(name) LIKE ? OR LOWER(country) LIKE ?
                    ORDER BY name
                """, [f'%{search_term}%', f'%{search_term}%'])
                results = cursor.fetchall()
                if results:
                    for name, country, description in results:
                        self.stdout.write(f"  • {name} ({country})")
                        if description:
                            self.stdout.write(f"    {description[:60]}...")
                else:
                    self.stdout.write("  No results found")
            
            # Delete all recipes
            if options['delete_all']:
                confirm = input("\n⚠️  Are you sure you want to delete ALL recipes? (type 'YES' to confirm): ")
                if confirm == 'YES':
                    cursor.execute("DELETE FROM recipes_recipe")
                    self.stdout.write(self.style.SUCCESS("✅ All recipes deleted"))
                else:
                    self.stdout.write("❌ Deletion cancelled")
