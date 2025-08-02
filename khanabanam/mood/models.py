from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from recipes.models import Recipe

class Mood(models.Model):
    MOOD_TYPES = [
        ('happy', 'Happy'),
        ('sad', 'Sad'),
        ('tired', 'Tired'),
        ('lazy', 'Lazy'),
        ('celebration', 'Celebration'),
        ('comfort', 'Comfort'),
        ('energetic', 'Energetic'),
        ('stressed', 'Stressed'),
        ('relaxed', 'Relaxed'),
        ('excited', 'Excited'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='moods')
    mood_type = models.CharField(max_length=20, choices=MOOD_TYPES)
    intensity = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        default=5,
        help_text="Mood intensity from 1-10"
    )
    notes = models.TextField(blank=True, help_text="Additional notes about the mood")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'mood_type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_mood_type_display()} ({self.intensity}/10)"

class MoodRecommendation(models.Model):
    mood = models.ForeignKey(Mood, on_delete=models.CASCADE, related_name='recommendations')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='mood_recommendations')
    confidence_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Confidence score for this recommendation (0-1)"
    )
    reason = models.TextField(help_text="Reason for this recommendation")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-confidence_score']
        unique_together = ['mood', 'recipe']

    def __str__(self):
        return f"{self.mood.get_mood_type_display()} → {self.recipe.title} ({self.confidence_score})"

class MoodPattern(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mood_patterns')
    mood_type = models.CharField(max_length=20, choices=Mood.MOOD_TYPES)
    day_of_week = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(6)],
        default=0,
        help_text="Day of week (0=Monday, 6=Sunday)"
    )
    time_of_day = models.CharField(
        max_length=10,
        choices=[
            ('morning', 'Morning'),
            ('afternoon', 'Afternoon'),
            ('evening', 'Evening'),
            ('night', 'Night'),
        ],
        default='morning',
        help_text="Time of day when this mood is most common"
    )
    frequency = models.PositiveIntegerField(
        default=1,
        help_text="How often this mood occurs in this time/day combination"
    )
    average_intensity = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        default=5.0,
        help_text="Average intensity for this mood pattern"
    )
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'mood_type', 'day_of_week', 'time_of_day']
        ordering = ['-frequency']

    def __str__(self):
        return f"{self.user.username} - {self.get_mood_type_display()} on {self.get_day_display()} {self.get_time_of_day_display()}"

    def get_day_display(self):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return days[self.day_of_week]
