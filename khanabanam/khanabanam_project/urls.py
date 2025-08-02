"""
URL configuration for khanabanam_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Web Interface
    path('', views.home, name='home'),
    path('recipes/', views.recipes_list, name='recipes'),
    path('recipes/<int:recipe_id>/', views.recipe_detail, name='recipe_detail'),
    path('mood/', views.mood_tracker, name='mood_tracker'),
    path('music/', views.music_library, name='music'),
    path('profile/', views.user_profile, name='profile'),
    path('favorites/', views.user_favorites, name='favorites'),
    path('cooking-history/', views.cooking_history, name='cooking_history'),
    path('inventory/', views.inventory_management, name='inventory'),
    path('nutrition/', views.nutrition_tracker, name='nutrition'),
    path('quickplate/', views.quickplate, name='quickplate'),
    
    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('register/', views.register, name='register'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API Endpoints
    path('api/recipes/', include('recipes.urls')),
    path('api/users/', include('users.urls')),
    path('api/mood/', include('mood.urls')),
    path('api/music/', include('music.urls')),
    path('api/inventory/', include('inventory.urls')),
    path('api/nutrition/', include('nutrition.urls')),
]

# Serve static files during development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
