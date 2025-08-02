from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import get_user_model
from django import forms
from recipes.models import MoodCategory, Recipe
from mood.models import Mood
from music.models import MusicTrack

# Get the custom user model
User = get_user_model()

# Custom registration form for CustomUser
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

def home(request):
    """Home page view"""
    moods = MoodCategory.objects.all()
    
    # If no moods exist, create some default ones
    if not moods.exists():
        default_moods = [
            {'name': 'Happy', 'description': 'Cheerful and bright recipes', 'icon': 'smile', 'color': 'happy'},
            {'name': 'Sad', 'description': 'Comfort food for difficult times', 'icon': 'cloud', 'color': 'sad'},
            {'name': 'Tired', 'description': 'Quick and easy recipes', 'icon': 'bed', 'color': 'tired'},
            {'name': 'Lazy', 'description': 'Minimal effort, maximum taste', 'icon': 'couch', 'color': 'lazy'},
            {'name': 'Celebration', 'description': 'Special occasion recipes', 'icon': 'birthday-cake', 'color': 'celebration'},
            {'name': 'Comfort', 'description': 'Cozy and warm recipes', 'icon': 'home', 'color': 'comfort'},
            {'name': 'Energetic', 'description': 'Fresh and vibrant recipes', 'icon': 'bolt', 'color': 'energetic'},
            {'name': 'Stressed', 'description': 'Calming and soothing recipes', 'icon': 'leaf', 'color': 'stressed'},
        ]
        
        for mood_data in default_moods:
            MoodCategory.objects.get_or_create(
                name=mood_data['name'],
                defaults={
                    'description': mood_data['description']
                }
            )
        
        moods = MoodCategory.objects.all()
    
    featured_recipes = Recipe.objects.filter(is_featured=True, is_public=True)[:6]
    
    context = {
        'moods': moods,
        'featured_recipes': featured_recipes,
    }
    return render(request, 'index.html', context)

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

def recipes_list(request):
    """Recipes listing page"""
    recipes = Recipe.objects.filter(is_public=True).order_by('-created_at')
    
    # Apply filters
    mood_filter = request.GET.get('mood')
    if mood_filter:
        recipes = recipes.filter(mood__name__iexact=mood_filter)
    
    difficulty_filter = request.GET.get('difficulty')
    if difficulty_filter:
        recipes = recipes.filter(difficulty=difficulty_filter)
    
    search_query = request.GET.get('search')
    if search_query:
        recipes = recipes.filter(title__icontains=search_query)
    
    context = {
        'recipes': recipes,
        'moods': MoodCategory.objects.all(),
    }
    return render(request, 'recipes/list.html', context)

def recipe_detail(request, recipe_id):
    """Recipe detail page"""
    try:
        recipe = Recipe.objects.get(id=recipe_id, is_public=True)
    except Recipe.DoesNotExist:
        return render(request, '404.html', status=404)
    
    context = {
        'recipe': recipe,
    }
    return render(request, 'recipes/detail.html', context)

@login_required
def mood_tracker(request):
    """Mood tracking page"""
    user_moods = Mood.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    context = {
        'user_moods': user_moods,
        'mood_types': Mood.MOOD_TYPES,
    }
    return render(request, 'mood/tracker.html', context)

@login_required
def music_library(request):
    """Music library page"""
    tracks = MusicTrack.objects.all()[:20]
    
    context = {
        'tracks': tracks,
    }
    return render(request, 'music/library.html', context)

@login_required
def user_profile(request):
    """User profile page"""
    context = {
        'user': request.user,
    }
    return render(request, 'users/profile.html', context)

@login_required
def user_favorites(request):
    """User favorites page"""
    favorites = request.user.favorite_recipes.all()
    
    context = {
        'favorites': favorites,
    }
    return render(request, 'users/favorites.html', context)

@login_required
def cooking_history(request):
    """Cooking history page"""
    history = request.user.cooked_recipes.all()
    
    context = {
        'history': history,
    }
    return render(request, 'users/cooking_history.html', context)

@login_required
def inventory_management(request):
    """Inventory management page"""
    context = {
        'user': request.user,
    }
    return render(request, 'inventory/management.html', context)

@login_required
def nutrition_tracker(request):
    """Nutrition tracking page"""
    context = {
        'user': request.user,
    }
    return render(request, 'nutrition/tracker.html', context)

def quickplate(request):
    """Quick plate page - public access"""
    context = {
        'user': request.user if request.user.is_authenticated else None,
    }
    return render(request, 'quickplate/index.html', context) 