from django.contrib import admin
from .models import Mood, MoodRecommendation, MoodPattern

@admin.register(Mood)
class MoodAdmin(admin.ModelAdmin):
    list_display = ['user', 'mood_type', 'intensity', 'created_at']
    list_filter = ['mood_type', 'intensity', 'created_at']
    search_fields = ['user__username', 'notes']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

@admin.register(MoodRecommendation)
class MoodRecommendationAdmin(admin.ModelAdmin):
    list_display = ['mood', 'recipe', 'confidence_score', 'created_at']
    list_filter = ['confidence_score', 'created_at']
    search_fields = ['mood__user__username', 'recipe__title', 'reason']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

@admin.register(MoodPattern)
class MoodPatternAdmin(admin.ModelAdmin):
    list_display = ['user', 'mood_type', 'day_of_week', 'time_of_day', 'frequency', 'average_intensity']
    list_filter = ['mood_type', 'day_of_week', 'time_of_day', 'frequency']
    search_fields = ['user__username']
    readonly_fields = ['last_updated']
    ordering = ['-frequency']
