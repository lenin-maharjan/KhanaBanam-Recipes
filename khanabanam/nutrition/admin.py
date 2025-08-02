from django.contrib import admin
from .models import MealLog, NutritionEntry, DailyNutritionGoal

@admin.register(MealLog)
class MealLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'meal_type', 'logged_at', 'total_calories', 'total_protein', 'total_carbs', 'total_fats']
    list_filter = ['meal_type', 'logged_at']
    search_fields = ['user__username', 'notes']
    date_hierarchy = 'logged_at'
    readonly_fields = ['logged_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'meal_type', 'logged_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
    
    def total_calories(self, obj):
        return sum(entry.calories for entry in obj.nutrition_entries.all())
    total_calories.short_description = 'Total Calories'
    
    def total_protein(self, obj):
        return sum(float(entry.protein) for entry in obj.nutrition_entries.all())
    total_protein.short_description = 'Total Protein (g)'
    
    def total_carbs(self, obj):
        return sum(float(entry.carbs) for entry in obj.nutrition_entries.all())
    total_carbs.short_description = 'Total Carbs (g)'
    
    def total_fats(self, obj):
        return sum(float(entry.fats) for entry in obj.nutrition_entries.all())
    total_fats.short_description = 'Total Fats (g)'

@admin.register(NutritionEntry)
class NutritionEntryAdmin(admin.ModelAdmin):
    list_display = ['food_name', 'meal_log', 'calories', 'protein', 'carbs', 'fats', 'serving_size', 'created_at']
    list_filter = ['created_at', 'meal_log__meal_type']
    search_fields = ['food_name', 'meal_log__user__username']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('meal_log', 'recipe', 'food_name', 'serving_size')
        }),
        ('Nutrition Information', {
            'fields': ('calories', 'protein', 'carbs', 'fats', 'fiber', 'sugar', 'sodium')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('meal_log__user', 'recipe')

@admin.register(DailyNutritionGoal)
class DailyNutritionGoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'calories_goal', 'protein_goal', 'carbs_goal', 'fats_goal', 'fiber_goal']
    search_fields = ['user__username']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Daily Goals', {
            'fields': ('calories_goal', 'protein_goal', 'carbs_goal', 'fats_goal', 'fiber_goal')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user') 