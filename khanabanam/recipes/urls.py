from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    RecipeViewSet, FavoriteRecipeViewSet, CookedRecipeHistoryViewSet,
    IngredientInputViewSet, MoodCategoryViewSet
)

router = DefaultRouter()
router.register(r'recipes', RecipeViewSet, basename='recipe')
router.register(r'favorites', FavoriteRecipeViewSet, basename='favorite')
router.register(r'cooked-history', CookedRecipeHistoryViewSet, basename='cooked-history')
router.register(r'ingredient-inputs', IngredientInputViewSet, basename='ingredient-input')
router.register(r'moods', MoodCategoryViewSet, basename='mood')

urlpatterns = [
    path('', include(router.urls)),
] 