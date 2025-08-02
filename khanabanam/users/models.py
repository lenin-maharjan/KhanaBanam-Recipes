from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email

class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, max_length=500, help_text="User's bio/description")
    date_of_birth = models.DateField(null=True, blank=True, help_text="User's date of birth")
    phone_number = models.CharField(max_length=20, blank=True, help_text="User's phone number")
    address = models.TextField(blank=True, help_text="User's address")
    profile_picture = models.URLField(blank=True, null=True, help_text="URL to user's profile picture")
    cooking_experience = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ],
        default='beginner',
        help_text="User's cooking experience level"
    )
    dietary_preferences = models.TextField(blank=True, help_text="Comma-separated dietary preferences")
    allergies = models.TextField(blank=True, help_text="Comma-separated list of allergies")
    favorite_cuisines = models.TextField(blank=True, help_text="Comma-separated favorite cuisines")
    cooking_goals = models.TextField(blank=True, help_text="User's cooking goals")
    is_public_profile = models.BooleanField(default=True, help_text="Whether the profile is public")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def clean(self):
        if self.bio and len(self.bio) > 500:
            raise ValidationError('Bio cannot exceed 500 characters')
        if self.phone_number and len(self.phone_number) > 20:
            raise ValidationError('Phone number cannot exceed 20 characters')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def get_dietary_preferences_list(self):
        if not self.dietary_preferences:
            return []
        return [pref.strip() for pref in self.dietary_preferences.split(',') if pref.strip()]

    def get_allergies_list(self):
        if not self.allergies:
            return []
        return [allergy.strip() for allergy in self.allergies.split(',') if allergy.strip()]

    def get_favorite_cuisines_list(self):
        if not self.favorite_cuisines:
            return []
        return [cuisine.strip() for cuisine in self.favorite_cuisines.split(',') if cuisine.strip()]

class UserActivity(models.Model):
    ACTIVITY_TYPES = [
        ('recipe_view', 'Recipe View'),
        ('recipe_favorite', 'Recipe Favorite'),
        ('recipe_cook', 'Recipe Cook'),
        ('mood_record', 'Mood Record'),
        ('music_play', 'Music Play'),
        ('playlist_create', 'Playlist Create'),
        ('profile_update', 'Profile Update'),
        ('inventory_add', 'Inventory Add'),
        ('nutrition_log', 'Nutrition Log'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    description = models.TextField(help_text="Description of the activity")
    related_object_id = models.PositiveIntegerField(null=True, blank=True, help_text="ID of related object")
    related_object_type = models.CharField(max_length=50, blank=True, help_text="Type of related object")
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional activity metadata")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'activity_type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} at {self.created_at}"

class UserPreference(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='preferences')
    email_notifications = models.BooleanField(default=True, help_text="Receive email notifications")
    push_notifications = models.BooleanField(default=True, help_text="Receive push notifications")
    recipe_recommendations = models.BooleanField(default=True, help_text="Receive recipe recommendations")
    music_recommendations = models.BooleanField(default=True, help_text="Receive music recommendations")
    mood_tracking = models.BooleanField(default=True, help_text="Enable mood tracking")
    public_profile = models.BooleanField(default=True, help_text="Make profile public")
    share_cooking_history = models.BooleanField(default=False, help_text="Share cooking history publicly")
    language = models.CharField(max_length=10, default='en', help_text="Preferred language")
    timezone = models.CharField(max_length=50, default='UTC', help_text="User's timezone")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username}'s Preferences"

class UserAchievement(models.Model):
    ACHIEVEMENT_TYPES = [
        ('first_recipe', 'First Recipe'),
        ('recipe_master', 'Recipe Master'),
        ('mood_tracker', 'Mood Tracker'),
        ('music_lover', 'Music Lover'),
        ('social_butterfly', 'Social Butterfly'),
        ('health_conscious', 'Health Conscious'),
        ('adventurous_eater', 'Adventurous Eater'),
        ('zero_waste_hero', 'Zero Waste Hero'),
        ('nutrition_expert', 'Nutrition Expert'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='achievements')
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPES)
    title = models.CharField(max_length=100, help_text="Achievement title")
    description = models.TextField(help_text="Achievement description")
    icon_url = models.URLField(blank=True, null=True, help_text="URL to achievement icon")
    unlocked_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True, help_text="Achievement metadata")

    class Meta:
        ordering = ['-unlocked_at']
        unique_together = ['user', 'achievement_type']
        indexes = [
            models.Index(fields=['user', 'achievement_type']),
            models.Index(fields=['unlocked_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.title}"

    def clean(self):
        if not self.title.strip():
            raise ValidationError('Achievement title is required')
        if not self.description.strip():
            raise ValidationError('Achievement description is required')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
