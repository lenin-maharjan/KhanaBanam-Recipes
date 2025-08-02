from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.utils import timezone
import uuid

class MoodCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="Mood category name")
    description = models.TextField(blank=True, help_text="Description of the mood category")
    icon = models.CharField(max_length=50, default='heart', help_text="FontAwesome icon name")
    color = models.CharField(max_length=20, default='primary', help_text="Bootstrap color class")
    is_active = models.BooleanField(default=True, help_text="Whether this mood category is active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Mood Category'
        verbose_name_plural = 'Mood Categories'

    def __str__(self):
        return self.name

class Recipe(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    CUISINE_CHOICES = [
        ('italian', 'Italian'),
        ('indian', 'Indian'),
        ('chinese', 'Chinese'),
        ('mexican', 'Mexican'),
        ('japanese', 'Japanese'),
        ('thai', 'Thai'),
        ('mediterranean', 'Mediterranean'),
        ('american', 'American'),
        ('french', 'French'),
        ('greek', 'Greek'),
        ('spanish', 'Spanish'),
        ('korean', 'Korean'),
        ('vietnamese', 'Vietnamese'),
        ('lebanese', 'Lebanese'),
        ('turkish', 'Turkish'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200, help_text="Recipe title")
    slug = models.SlugField(max_length=250, unique=True, blank=True, help_text="URL-friendly version of title")
    description = models.TextField(default="", help_text="Recipe description")
    ingredients = models.TextField(default="", help_text="List of ingredients")
    instructions = models.TextField(default="", help_text="Cooking instructions")
    cook_time = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(480)],
        help_text="Cooking time in minutes"
    )
    prep_time = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(120)],
        default=0,
        help_text="Preparation time in minutes"
    )
    servings = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        default=4,
        help_text="Number of servings"
    )
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    cuisine = models.CharField(max_length=20, choices=CUISINE_CHOICES, default='other')
    mood = models.ForeignKey(MoodCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='recipes')
    image_url = models.URLField(blank=True, null=True, help_text="URL to recipe image")
    video_url = models.URLField(blank=True, null=True, help_text="URL to cooking video")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_recipes', null=True, blank=True)
    is_public = models.BooleanField(default=True, help_text="Whether this recipe is public")
    is_featured = models.BooleanField(default=False, help_text="Whether this recipe is featured")
    is_vegetarian = models.BooleanField(default=False, help_text="Whether this recipe is vegetarian")
    is_vegan = models.BooleanField(default=False, help_text="Whether this recipe is vegan")
    is_gluten_free = models.BooleanField(default=False, help_text="Whether this recipe is gluten-free")
    is_dairy_free = models.BooleanField(default=False, help_text="Whether this recipe is dairy-free")
    is_zero_waste = models.BooleanField(default=False, help_text="Whether this recipe uses zero-waste ingredients")
    
    # Nutrition fields
    calories = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(2000)],
        default=0,
        help_text="Calories per serving"
    )
    protein = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Protein in grams per serving"
    )
    carbs = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Carbohydrates in grams per serving"
    )
    fats = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Fats in grams per serving"
    )
    fiber = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Fiber in grams per serving"
    )
    sugar = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Sugar in grams per serving"
    )
    sodium = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Sodium in milligrams per serving"
    )
    
    tags = models.TextField(blank=True, help_text="Comma-separated tags")
    tips = models.TextField(blank=True, help_text="Cooking tips and notes")
    external_source = models.URLField(blank=True, null=True, help_text="Link to original recipe source")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_public', 'is_featured']),
            models.Index(fields=['mood']),
            models.Index(fields=['cuisine']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['cook_time']),
            models.Index(fields=['is_vegetarian', 'is_vegan']),
            models.Index(fields=['is_zero_waste']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    @property
    def total_time(self):
        return self.prep_time + self.cook_time

    @property
    def get_tags_list(self):
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    @property
    def nutrition_info(self):
        return {
            'calories': self.calories,
            'protein': float(self.protein),
            'carbs': float(self.carbs),
            'fats': float(self.fats),
            'fiber': float(self.fiber),
            'sugar': float(self.sugar),
            'sodium': self.sodium
        }

    def get_ingredients_list(self):
        if not self.ingredients:
            return []
        return [ingredient.strip() for ingredient in self.ingredients.split('\n') if ingredient.strip()]

    def get_steps_list(self):
        if not self.instructions:
            return []
        return [step.strip() for step in self.instructions.split('\n') if step.strip()]

    def get_cook_time_display(self):
        if self.cook_time < 60:
            return f"{self.cook_time} minutes"
        hours = self.cook_time // 60
        minutes = self.cook_time % 60
        if minutes == 0:
            return f"{hours} hour{'s' if hours > 1 else ''}"
        return f"{hours} hour{'s' if hours > 1 else ''} {minutes} minutes"

class FavoriteRecipe(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorite_recipes')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ['user', 'recipe']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} ❤️ {self.recipe.title}"

class CookedRecipeHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cooked_recipes')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='cooking_history')
    cooked_at = models.DateTimeField(default=timezone.now)
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, 
        blank=True,
        help_text="User rating (1-5 stars)"
    )
    notes = models.TextField(blank=True, help_text="User's cooking notes")
    modifications = models.TextField(blank=True, help_text="Any modifications made to the recipe")

    class Meta:
        ordering = ['-cooked_at']
        verbose_name = 'Cooking History'
        verbose_name_plural = 'Cooking History'

    def __str__(self):
        return f"{self.user.username} cooked {self.recipe.title} on {self.cooked_at.strftime('%Y-%m-%d')}"

class IngredientInput(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ingredient_inputs')
    ingredients = models.TextField(default="", help_text="Comma-separated list of ingredients")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}'s ingredients: {self.ingredients[:50]}..."

    def get_ingredients_list(self):
        return [ingredient.strip() for ingredient in self.ingredients.split(',') if ingredient.strip()]
