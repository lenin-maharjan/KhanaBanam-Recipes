from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import requests
import logging
from recipes.models import Recipe, MoodCategory

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Sync recipes from Spoonacular API'

    def add_arguments(self, parser):
        parser.add_argument(
            '--api-key',
            type=str,
            help='Spoonacular API key',
        )
        parser.add_argument(
            '--count',
            type=int,
            default=20,
            help='Number of recipes to fetch (default: 20)',
        )
        parser.add_argument(
            '--query',
            type=str,
            default='pasta',
            help='Search query for recipes (default: pasta)',
        )

    def handle(self, *args, **options):
        api_key = options['api_key'] or getattr(settings, 'SPOONACULAR_API_KEY', None)
        if not api_key:
            raise CommandError('API key is required. Use --api-key or set SPOONACULAR_API_KEY in settings.')

        count = options['count']
        query = options['query']

        self.stdout.write(f'Fetching {count} recipes for query: "{query}"')

        try:
            # Fetch recipes from Spoonacular
            url = f'https://api.spoonacular.com/recipes/complexSearch'
            params = {
                'apiKey': api_key,
                'query': query,
                'number': count,
                'addRecipeInformation': True,
                'fillIngredients': True,
            }

            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            recipes_created = 0
            for recipe_data in data.get('results', []):
                try:
                    # Create or get mood category (default to 'Comfort')
                    mood, _ = MoodCategory.objects.get_or_create(
                        name='Comfort',
                        defaults={'description': 'Comfort food recipes'}
                    )

                    # Create recipe
                    recipe, created = Recipe.objects.get_or_create(
                        title=recipe_data['title'],
                        defaults={
                            'image': recipe_data.get('image'),
                            'ingredients': ', '.join([ing['name'] for ing in recipe_data.get('extendedIngredients', [])]),
                            'steps': '\n'.join([step['step'] for step in recipe_data.get('analyzedInstructions', [{}])[0].get('steps', [])]),
                            'mood': mood,
                            'cook_time': recipe_data.get('readyInMinutes', 30),
                            'tags': ', '.join(recipe_data.get('cuisines', []) + recipe_data.get('dishTypes', [])),
                            'difficulty': 'medium',
                            'servings': recipe_data.get('servings', 4),
                            'external_source_url': recipe_data.get('sourceUrl'),
                            'is_public': True,
                        }
                    )

                    if created:
                        recipes_created += 1
                        self.stdout.write(f'Created recipe: {recipe.title}')

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error creating recipe: {e}'))

            self.stdout.write(
                self.style.SUCCESS(f'Successfully created {recipes_created} new recipes')
            )

        except requests.RequestException as e:
            raise CommandError(f'API request failed: {e}')
        except Exception as e:
            raise CommandError(f'Unexpected error: {e}') 