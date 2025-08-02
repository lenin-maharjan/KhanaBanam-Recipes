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
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from . import views

# Swagger Schema View
schema_view = get_schema_view(
    openapi.Info(
        title="KhanaBanam API",
        default_version='v1',
        description="A comprehensive mood-based recipe recommendation API",
        terms_of_service="https://www.khanabanam.com/terms/",
        contact=openapi.Contact(email="api@khanabanam.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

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
    
    # Swagger Documentation
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    re_path(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    re_path(r'^api/$', schema_view.with_ui('swagger', cache_timeout=0), name='api-docs'),
]

# Serve static files during development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
