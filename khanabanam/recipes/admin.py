from django.contrib import admin
from .models import MoodCategory, Recipe, FavoriteRecipe, CookedRecipeHistory, IngredientInput

@admin.register(MoodCategory)
class MoodCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'created_by', 'mood', 'difficulty', 'cook_time', 'servings', 
        'is_public', 'is_featured', 'is_vegetarian', 'is_vegan', 'is_zero_waste'
    ]
    list_filter = [
        'difficulty', 'cuisine', 'mood', 'is_public', 'is_featured', 
        'is_vegetarian', 'is_vegan', 'is_gluten_free', 'is_dairy_free', 'is_zero_waste',
        'created_at'
    ]
    search_fields = ['title', 'description', 'ingredients', 'created_by__username']
    list_editable = ['is_public', 'is_featured']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'created_by')
        }),
        ('Recipe Details', {
            'fields': ('ingredients', 'instructions', 'cook_time', 'prep_time', 'servings')
        }),
        ('Categorization', {
            'fields': ('difficulty', 'cuisine', 'mood', 'tags')
        }),
        ('Dietary Information', {
            'fields': ('is_vegetarian', 'is_vegan', 'is_gluten_free', 'is_dairy_free', 'is_zero_waste')
        }),
        ('Nutrition Information', {
            'fields': ('calories', 'protein', 'carbs', 'fats', 'fiber', 'sugar', 'sodium')
        }),
        ('Media & Links', {
            'fields': ('image_url', 'video_url', 'external_source')
        }),
        ('Settings', {
            'fields': ('is_public', 'is_featured', 'tips')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(FavoriteRecipe)
class FavoriteRecipeAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipe', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'recipe__title']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

@admin.register(CookedRecipeHistory)
class CookedRecipeHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipe', 'cooked_at', 'rating', 'notes']
    list_filter = ['cooked_at', 'rating']
    search_fields = ['user__username', 'recipe__title', 'notes']
    readonly_fields = ['cooked_at']
    date_hierarchy = 'cooked_at'

@admin.register(IngredientInput)
class IngredientInputAdmin(admin.ModelAdmin):
    list_display = ['user', 'ingredients', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'ingredients']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
