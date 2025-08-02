from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Recipe, MoodCategory, FavoriteRecipe, CookedRecipeHistory

# Get the custom user model
User = get_user_model()

class RecipeModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.mood = MoodCategory.objects.create(name='Happy', description='Happy mood recipes')
        
    def test_recipe_creation(self):
        recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='ingredient1, ingredient2',
            steps='step1\nstep2',
            mood=self.mood,
            cook_time=30,
            difficulty='easy',
            servings=4,
            created_by=self.user
        )
        self.assertEqual(recipe.title, 'Test Recipe')
        self.assertEqual(recipe.cook_time, 30)
        self.assertEqual(recipe.difficulty, 'easy')
        
    def test_recipe_ingredients_list(self):
        recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='ingredient1, ingredient2, ingredient3',
            steps='step1\nstep2',
            mood=self.mood,
            cook_time=30,
            created_by=self.user
        )
        ingredients_list = recipe.get_ingredients_list()
        self.assertEqual(len(ingredients_list), 3)
        self.assertIn('ingredient1', ingredients_list)
        
    def test_recipe_steps_list(self):
        recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='ingredient1',
            steps='step1\nstep2\nstep3',
            mood=self.mood,
            cook_time=30,
            created_by=self.user
        )
        steps_list = recipe.get_steps_list()
        self.assertEqual(len(steps_list), 3)
        self.assertIn('step1', steps_list)

class RecipeAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.mood = MoodCategory.objects.create(name='Happy', description='Happy mood recipes')
        self.recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='ingredient1, ingredient2',
            steps='step1\nstep2',
            mood=self.mood,
            cook_time=30,
            difficulty='easy',
            servings=4,
            created_by=self.user
        )
        
    def test_get_recipes_list(self):
        url = reverse('recipe-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
    def test_get_recipe_detail(self):
        url = reverse('recipe-detail', args=[self.recipe.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Test Recipe')
        
    def test_create_recipe_authenticated(self):
        self.client.force_authenticate(user=self.user)
        url = reverse('recipe-list')
        data = {
            'title': 'New Recipe',
            'ingredients': 'new ingredient1, new ingredient2',
            'steps': 'new step1\nnew step2',
            'mood': self.mood.id,
            'cook_time': 45,
            'difficulty': 'medium',
            'servings': 6
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Recipe.objects.count(), 2)
        
    def test_create_recipe_unauthenticated(self):
        url = reverse('recipe-list')
        data = {
            'title': 'New Recipe',
            'ingredients': 'new ingredient1',
            'steps': 'new step1',
            'cook_time': 30
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class FavoriteRecipeTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.mood = MoodCategory.objects.create(name='Happy', description='Happy mood recipes')
        self.recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='ingredient1',
            steps='step1',
            mood=self.mood,
            cook_time=30,
            created_by=self.user
        )
        
    def test_favorite_recipe(self):
        favorite = FavoriteRecipe.objects.create(
            user=self.user,
            recipe=self.recipe,
            notes='Great recipe!'
        )
        self.assertEqual(favorite.user, self.user)
        self.assertEqual(favorite.recipe, self.recipe)
        self.assertEqual(self.recipe.total_favorites, 1)

class CookedRecipeHistoryTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.mood = MoodCategory.objects.create(name='Happy', description='Happy mood recipes')
        self.recipe = Recipe.objects.create(
            title='Test Recipe',
            ingredients='ingredient1',
            steps='step1',
            mood=self.mood,
            cook_time=30,
            created_by=self.user
        )
        
    def test_cooked_recipe_history(self):
        history = CookedRecipeHistory.objects.create(
            user=self.user,
            recipe=self.recipe,
            rating=5,
            notes='Delicious!',
            cooking_time=35
        )
        self.assertEqual(history.user, self.user)
        self.assertEqual(history.recipe, self.recipe)
        self.assertEqual(history.rating, 5)
        self.assertEqual(self.recipe.total_cooked, 1)
