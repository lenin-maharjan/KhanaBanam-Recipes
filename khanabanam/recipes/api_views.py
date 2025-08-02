from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from django.core.cache import cache
import requests
import logging

from .models import Recipe, FavoriteRecipe, CookedRecipeHistory, IngredientInput, MoodCategory
from .serializers import (
    RecipeSerializer, RecipeCreateSerializer, FavoriteRecipeSerializer,
    CookedRecipeHistorySerializer, IngredientInputSerializer, MoodCategorySerializer,
    RecipeSearchSerializer, RecipeStatisticsSerializer
)

logger = logging.getLogger(__name__)

class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.filter(is_public=True).select_related('mood', 'created_by')
    serializer_class = RecipeSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['difficulty', 'cook_time', 'servings', 'is_featured', 'mood']
    search_fields = ['title', 'ingredients', 'tags']
    ordering_fields = ['title', 'cook_time', 'created_at', 'total_favorites', 'total_cooked']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return RecipeCreateSerializer
        return RecipeSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'favorite', 'unfavorite', 'mark_cooked']:
            return [IsAuthenticated()]
        return [AllowAny()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured recipes"""
        recipes = self.get_queryset().filter(is_featured=True)
        page = self.paginate_queryset(recipes)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(recipes, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def quick(self, request):
        """Get quick recipes (cook time <= 30 minutes)"""
        recipes = self.get_queryset().filter(cook_time__lte=30)
        page = self.paginate_queryset(recipes)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(recipes, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def mood(self, request):
        """Get recipes by mood"""
        mood_name = request.query_params.get('mood', '').strip()
        if not mood_name:
            return Response({'error': 'Mood parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            mood = MoodCategory.objects.get(name__iexact=mood_name)
            recipes = self.get_queryset().filter(mood=mood)
            page = self.paginate_queryset(recipes)
            if page is not None:
                serializer = self.get_serializer(page, many=True)
                return self.get_paginated_response(serializer.data)
            serializer = self.get_serializer(recipes, many=True)
            return Response(serializer.data)
        except MoodCategory.DoesNotExist:
            return Response({'error': f'Mood "{mood_name}" not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def cooktime(self, request):
        """Get recipes by cook time range"""
        max_time = request.query_params.get('max')
        min_time = request.query_params.get('min')
        
        queryset = self.get_queryset()
        if max_time:
            try:
                max_time = int(max_time)
                queryset = queryset.filter(cook_time__lte=max_time)
            except ValueError:
                return Response({'error': 'Invalid max cook time'}, status=status.HTTP_400_BAD_REQUEST)
        
        if min_time:
            try:
                min_time = int(min_time)
                queryset = queryset.filter(cook_time__gte=min_time)
            except ValueError:
                return Response({'error': 'Invalid min cook time'}, status=status.HTTP_400_BAD_REQUEST)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def zero_waste(self, request):
        """Get zero waste recipes based on available ingredients"""
        ingredients = request.query_params.get('ingredients', '').strip()
        if not ingredients:
            return Response({'error': 'Ingredients parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        ingredient_list = [ing.strip().lower() for ing in ingredients.split(',') if ing.strip()]
        if not ingredient_list:
            return Response({'error': 'No valid ingredients provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Find recipes that use the provided ingredients
        recipes = self.get_queryset()
        for ingredient in ingredient_list:
            recipes = recipes.filter(
                Q(ingredients__icontains=ingredient) | 
                Q(title__icontains=ingredient) |
                Q(tags__icontains=ingredient)
            )
        
        page = self.paginate_queryset(recipes)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(recipes, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def spoonacular_mood(self, request):
        """Get recipes from Spoonacular API based on mood"""
        mood = request.query_params.get('mood', '').strip()
        count = request.query_params.get('count', 10)
        
        if not mood:
            return Response({'error': 'Mood parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            count = int(count)
            if count < 1 or count > 50:
                return Response({'error': 'Count must be between 1 and 50'}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'error': 'Invalid count parameter'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Mood to query mapping
        mood_queries = {
            'happy': ['cheerful', 'bright', 'colorful', 'fun', 'vibrant'],
            'sad': ['comfort', 'warm', 'cozy', 'nourishing', 'healing'],
            'tired': ['quick', 'easy', 'simple', 'energy', 'boost'],
            'lazy': ['one-pot', 'minimal', 'effort', 'simple', 'quick'],
            'celebration': ['special', 'fancy', 'party', 'festive', 'elegant'],
            'comfort': ['cozy', 'homestyle', 'traditional', 'warm', 'familiar'],
            'energetic': ['fresh', 'vibrant', 'healthy', 'energizing', 'light'],
            'stressed': ['calming', 'soothing', 'gentle', 'relaxing', 'peaceful'],
            'relaxed': ['smooth', 'tranquil', 'peaceful', 'gentle', 'easy'],
            'excited': ['adventurous', 'bold', 'spicy', 'exciting', 'unique']
        }
        
        query_terms = mood_queries.get(mood.lower(), [mood])
        query = ' '.join(query_terms[:3])  # Use first 3 terms
        
        try:
            # Get Spoonacular API key from settings
            from django.conf import settings
            api_key = getattr(settings, 'SPOONACULAR_API_KEY', None)
            
            if not api_key:
                return Response({'error': 'Spoonacular API key not configured'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            url = f"https://api.spoonacular.com/recipes/complexSearch"
            params = {
                'apiKey': api_key,
                'query': query,
                'number': count,
                'addRecipeInformation': True,
                'fillIngredients': True,
                'instructionsRequired': True
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            recipes_data = data.get('results', [])
            
            # Transform Spoonacular data to match our format
            transformed_recipes = []
            for recipe in recipes_data:
                transformed_recipe = {
                    'id': recipe.get('id'),
                    'title': recipe.get('title'),
                    'image': recipe.get('image'),
                    'ingredients': ', '.join([ing.get('name', '') for ing in recipe.get('analyzedInstructions', [{}])[0].get('steps', [])]),
                    'steps': '\n'.join([f"{i+1}. {step.get('step', '')}" for i, step in enumerate(recipe.get('analyzedInstructions', [{}])[0].get('steps', []))]),
                    'cook_time': recipe.get('readyInMinutes', 30),
                    'servings': recipe.get('servings', 4),
                    'external_source_url': recipe.get('sourceUrl'),
                    'tags': ', '.join(recipe.get('cuisines', []) + recipe.get('dishTypes', [])),
                    'difficulty': 'medium',
                    'is_featured': False,
                    'is_public': True
                }
                transformed_recipes.append(transformed_recipe)
            
            return Response({
                'count': len(transformed_recipes),
                'mood': mood,
                'query': query,
                'results': transformed_recipes
            })
            
        except requests.RequestException as e:
            logger.error(f"Error fetching from Spoonacular API: {e}")
            return Response({'error': 'Failed to fetch recipes from external API'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as e:
            logger.error(f"Unexpected error in spoonacular_mood: {e}")
            return Response({'error': 'Internal server error'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def favorite(self, request, pk=None):
        """Add recipe to favorites"""
        recipe = self.get_object()
        user = request.user
        
        favorite, created = FavoriteRecipe.objects.get_or_create(
            user=user, recipe=recipe,
            defaults={'notes': request.data.get('notes', '')}
        )
        
        if not created:
            return Response({'error': 'Recipe already in favorites'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = FavoriteRecipeSerializer(favorite)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'])
    def unfavorite(self, request, pk=None):
        """Remove recipe from favorites"""
        recipe = self.get_object()
        user = request.user
        
        try:
            favorite = FavoriteRecipe.objects.get(user=user, recipe=recipe)
            favorite.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except FavoriteRecipe.DoesNotExist:
            return Response({'error': 'Recipe not in favorites'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def mark_cooked(self, request, pk=None):
        """Mark recipe as cooked"""
        recipe = self.get_object()
        user = request.user
        
        history = CookedRecipeHistory.objects.create(
            user=user,
            recipe=recipe,
            rating=request.data.get('rating'),
            notes=request.data.get('notes', ''),
            modifications=request.data.get('modifications', '')
        )
        
        serializer = CookedRecipeHistorySerializer(history)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get recipe statistics"""
        cache_key = 'recipe_statistics'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        # Calculate statistics
        total_recipes = Recipe.objects.filter(is_public=True).count()
        total_favorites = FavoriteRecipe.objects.count()
        total_cooked = CookedRecipeHistory.objects.count()
        
        # Average rating
        avg_rating = CookedRecipeHistory.objects.filter(rating__isnull=False).aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0.0
        
        # Recipes by difficulty
        recipes_by_difficulty = Recipe.objects.filter(is_public=True).values('difficulty').annotate(
            count=Count('id')
        )
        difficulty_stats = {item['difficulty']: item['count'] for item in recipes_by_difficulty}
        
        # Recipes by mood
        recipes_by_mood = Recipe.objects.filter(is_public=True, mood__isnull=False).values(
            'mood__name'
        ).annotate(count=Count('id'))
        mood_stats = {item['mood__name']: item['count'] for item in recipes_by_mood}
        
        # Top rated recipes
        top_rated = Recipe.objects.filter(
            is_public=True,
            cooked_history__rating__isnull=False
        ).annotate(
            avg_rating=Avg('cooked_history__rating')
        ).order_by('-avg_rating')[:5]
        
        # Most favorited recipes
        most_favorited = Recipe.objects.filter(
            is_public=True
        ).annotate(
            favorite_count=Count('favorites')
        ).order_by('-favorite_count')[:5]
        
        statistics_data = {
            'total_recipes': total_recipes,
            'total_favorites': total_favorites,
            'total_cooked': total_cooked,
            'average_rating': round(avg_rating, 2),
            'recipes_by_difficulty': difficulty_stats,
            'recipes_by_mood': mood_stats,
            'top_rated_recipes': RecipeSerializer(top_rated, many=True).data,
            'most_favorited_recipes': RecipeSerializer(most_favorited, many=True).data
        }
        
        # Cache for 1 hour
        cache.set(cache_key, statistics_data, 3600)
        
        return Response(statistics_data)

class FavoriteRecipeViewSet(viewsets.ModelViewSet):
    serializer_class = FavoriteRecipeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return FavoriteRecipe.objects.none()
        return FavoriteRecipe.objects.filter(user=self.request.user).select_related('recipe', 'recipe__mood')

class CookedRecipeHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = CookedRecipeHistorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['cooked_at', 'rating']
    ordering = ['-cooked_at']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return CookedRecipeHistory.objects.none()
        return CookedRecipeHistory.objects.filter(user=self.request.user).select_related('recipe', 'recipe__mood')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class IngredientInputViewSet(viewsets.ModelViewSet):
    serializer_class = IngredientInputSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return IngredientInput.objects.none()
        return IngredientInput.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class MoodCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MoodCategory.objects.all()
    serializer_class = MoodCategorySerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description'] 