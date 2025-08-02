from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser, UserProfile, UserActivity, UserPreference, UserAchievement

@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'is_staff', 'is_verified', 'created_at']
    list_filter = ['is_staff', 'is_superuser', 'is_verified', 'created_at']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('username', 'first_name', 'last_name')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'cooking_experience', 'is_public_profile', 'created_at']
    list_filter = ['cooking_experience', 'is_public_profile', 'created_at']
    search_fields = ['user__username', 'user__email', 'bio']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Personal Information', {
            'fields': ('bio', 'date_of_birth', 'phone_number', 'address', 'profile_picture')
        }),
        ('Cooking Preferences', {
            'fields': ('cooking_experience', 'dietary_preferences', 'allergies', 'favorite_cuisines', 'cooking_goals')
        }),
        ('Settings', {
            'fields': ('is_public_profile',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity_type', 'description', 'created_at']
    list_filter = ['activity_type', 'created_at']
    search_fields = ['user__username', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Activity Information', {
            'fields': ('user', 'activity_type', 'description')
        }),
        ('Related Object', {
            'fields': ('related_object_id', 'related_object_type', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_notifications', 'push_notifications', 'recipe_recommendations', 'mood_tracking']
    list_filter = ['email_notifications', 'push_notifications', 'recipe_recommendations', 'mood_tracking', 'public_profile']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Notification Preferences', {
            'fields': ('email_notifications', 'push_notifications')
        }),
        ('Recommendation Preferences', {
            'fields': ('recipe_recommendations', 'music_recommendations')
        }),
        ('Feature Preferences', {
            'fields': ('mood_tracking', 'public_profile', 'share_cooking_history')
        }),
        ('System Preferences', {
            'fields': ('language', 'timezone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement_type', 'title', 'unlocked_at']
    list_filter = ['achievement_type', 'unlocked_at']
    search_fields = ['user__username', 'title', 'description']
    readonly_fields = ['unlocked_at']
    date_hierarchy = 'unlocked_at'
    
    fieldsets = (
        ('Achievement Information', {
            'fields': ('user', 'achievement_type', 'title', 'description')
        }),
        ('Media', {
            'fields': ('icon_url',)
        }),
        ('Metadata', {
            'fields': ('metadata',)
        }),
        ('Timestamps', {
            'fields': ('unlocked_at',),
            'classes': ('collapse',)
        }),
    )
