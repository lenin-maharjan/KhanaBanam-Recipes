from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import requests
import logging
from recipes.models import Recipe, MoodCategory

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Sync mood-based recipes from Spoonacular API'

    def add_arguments(self, parser):
        parser.add_argument(
            '--api-key',
            type=str,
            help='Spoonacular API key',
        )
        parser.add_argument(
            '--mood',
            type=str,
            help='Specific mood to sync recipes for',
        )
        parser.add_argument(
            '--all-moods',
            action='store_true',
            help='Sync recipes for all mood categories',
        )
        parser.add_argument(
            '--count',
            type=int,
            default=10,
            help='Number of recipes per mood (default: 10)',
        )

    def handle(self, *args, **options):
        api_key = options['api_key'] or getattr(settings, 'SPOONACULAR_API_KEY', None)
        if not api_key:
            raise CommandError('API key is required. Use --api-key or set SPOONACULAR_API_KEY in settings.')

        count = options['count']
        mood = options['mood']
        all_moods = options['all_moods']

        # Mood to query mapping
        mood_queries = {
            'happy': ['cheerful', 'bright', 'colorful', 'fun', 'vibrant'],
            'sad': ['comfort', 'warm', 'cozy', 'nourishing', 'healing'],
            'tired': ['quick', 'easy', 'simple', 'fast', 'minimal'],
            'lazy': ['one-pot', 'minimal effort', 'simple', 'quick'],
            'celebration': ['special', 'fancy', 'party', 'festive', 'elegant'],
            'comfort': ['cozy', 'homestyle', 'traditional', 'warm'],
            'energetic': ['fresh', 'vibrant', 'healthy', 'energizing'],
            'stressed': ['calming', 'soothing', 'gentle', 'relaxing'],
            'relaxed': ['smooth', 'tranquil', 'peaceful', 'serene'],
            'excited': ['adventurous', 'bold', 'spicy', 'exotic'],
        }

        if mood and mood not in mood_queries:
            raise CommandError(f'Invalid mood: {mood}. Valid moods: {", ".join(mood_queries.keys())}')

        moods_to_process = [mood] if mood else (mood_queries.keys() if all_moods else ['comfort'])

        total_recipes_created = 0

        for mood_name in moods_to_process:
            self.stdout.write(f'Processing mood: {mood_name}')
            
            # Create mood category if it doesn't exist
            mood_category, _ = MoodCategory.objects.get_or_create(
                name=mood_name.title(),
                defaults={'description': f'{mood_name.title()} mood recipes'}
            )

            queries = mood_queries[mood_name]
            recipes_created = 0

            for query in queries[:2]:  # Use first 2 queries per mood
                try:
                    url = 'https://api.spoonacular.com/recipes/complexSearch'
                    params = {
                        'apiKey': api_key,
                        'query': query,
                        'number': count // 2,  # Split count between queries
                        'addRecipeInformation': True,
                        'fillIngredients': True,
                    }

                    response = requests.get(url, params=params)
                    response.raise_for_status()
                    data = response.json()

                    for recipe_data in data.get('results', []):
                        try:
                            recipe, created = Recipe.objects.get_or_create(
                                title=recipe_data['title'],
                                defaults={
                                    'image': recipe_data.get('image'),
                                    'ingredients': ', '.join([ing['name'] for ing in recipe_data.get('extendedIngredients', [])]),
                                    'steps': '\n'.join([step['step'] for step in recipe_data.get('analyzedInstructions', [{}])[0].get('steps', [])]),
                                    'mood': mood_category,
                                    'cook_time': recipe_data.get('readyInMinutes', 30),
                                    'tags': f'{mood_name},{",".join(recipe_data.get("cuisines", []) + recipe_data.get("dishTypes", []))}',
                                    'difficulty': 'medium',
                                    'servings': recipe_data.get('servings', 4),
                                    'external_source_url': recipe_data.get('sourceUrl'),
                                    'is_public': True,
                                }
                            )

                            if created:
                                recipes_created += 1
                                total_recipes_created += 1

                        except Exception as e:
                            self.stdout.write(self.style.ERROR(f'Error creating recipe: {e}'))

                except requests.RequestException as e:
                    self.stdout.write(self.style.ERROR(f'API request failed for {query}: {e}'))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Unexpected error for {query}: {e}'))

            self.stdout.write(f'Created {recipes_created} recipes for {mood_name} mood')

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {total_recipes_created} total recipes')
        ) 