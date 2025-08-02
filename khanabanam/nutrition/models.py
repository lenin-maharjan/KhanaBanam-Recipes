from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from recipes.models import Recipe

class MealLog(models.Model):
    MEAL_TYPES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='meal_logs')
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES)
    logged_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, help_text="Additional notes about the meal")

    class Meta:
        ordering = ['-logged_at']
        indexes = [
            models.Index(fields=['user', 'logged_at']),
            models.Index(fields=['meal_type']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_meal_type_display()} at {self.logged_at.strftime('%Y-%m-%d %H:%M')}"

class NutritionEntry(models.Model):
    meal_log = models.ForeignKey(MealLog, on_delete=models.CASCADE, related_name='nutrition_entries')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, null=True, blank=True, related_name='nutrition_entries')
    food_name = models.CharField(max_length=200, help_text="Name of the food item")
    calories = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(5000)],
        help_text="Calories per serving"
    )
    protein = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Protein in grams"
    )
    carbs = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Carbohydrates in grams"
    )
    fats = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Fats in grams"
    )
    fiber = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Fiber in grams"
    )
    sugar = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Sugar in grams"
    )
    sodium = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Sodium in milligrams"
    )
    serving_size = models.CharField(max_length=100, default="1 serving", help_text="Serving size description")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Nutrition entries'

    def __str__(self):
        return f"{self.food_name} - {self.calories} cal"

    @property
    def total_macros(self):
        return {
            'calories': self.calories,
            'protein': float(self.protein),
            'carbs': float(self.carbs),
            'fats': float(self.fats),
            'fiber': float(self.fiber),
            'sugar': float(self.sugar),
            'sodium': self.sodium
        }

class DailyNutritionGoal(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='nutrition_goals')
    calories_goal = models.PositiveIntegerField(default=2000, help_text="Daily calorie goal")
    protein_goal = models.PositiveIntegerField(default=50, help_text="Daily protein goal in grams")
    carbs_goal = models.PositiveIntegerField(default=250, help_text="Daily carbs goal in grams")
    fats_goal = models.PositiveIntegerField(default=65, help_text="Daily fats goal in grams")
    fiber_goal = models.PositiveIntegerField(default=25, help_text="Daily fiber goal in grams")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Daily nutrition goal'
        verbose_name_plural = 'Daily nutrition goals'

    def __str__(self):
        return f"{self.user.username}'s nutrition goals" 