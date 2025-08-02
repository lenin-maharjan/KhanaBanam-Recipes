from rest_framework import serializers
from .models import Recipe, FavoriteRecipe, CookedRecipeHistory, IngredientInput, MoodCategory
from users.models import CustomUser

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']

class MoodCategorySerializer(serializers.ModelSerializer):
    recipe_count = serializers.SerializerMethodField()
    
    class Meta:
        model = MoodCategory
        fields = ['id', 'name', 'description', 'recipe_count', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_recipe_count(self, obj):
        return obj.recipes.count()

class RecipeSerializer(serializers.ModelSerializer):
    mood = MoodCategorySerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    ingredients_list = serializers.SerializerMethodField()
    steps_list = serializers.SerializerMethodField()
    tags_list = serializers.SerializerMethodField()
    cook_time_display = serializers.SerializerMethodField()
    total_favorites = serializers.SerializerMethodField()
    total_cooked = serializers.SerializerMethodField()
    avg_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Recipe
        fields = [
            'id', 'title', 'image_url', 'ingredients', 'ingredients_list', 'instructions', 'steps_list',
            'mood', 'tags', 'tags_list', 'cook_time', 'cook_time_display', 'difficulty', 
            'servings', 'calories', 'external_source', 'created_by', 
            'created_at', 'updated_at', 'is_featured', 'is_public', 'total_favorites',
            'total_cooked', 'avg_rating'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'total_favorites', 'total_cooked', 'avg_rating']

    def get_ingredients_list(self, obj):
        return obj.get_ingredients_list()

    def get_steps_list(self, obj):
        return obj.get_steps_list()

    def get_tags_list(self, obj):
        return obj.get_tags_list()

    def get_cook_time_display(self, obj):
        return obj.get_cook_time_display()

    def get_total_favorites(self, obj):
        return getattr(obj, 'total_favorites', obj.favorites.count())

    def get_total_cooked(self, obj):
        return getattr(obj, 'total_cooked', obj.cooked_history.count())

    def get_avg_rating(self, obj):
        avg_rating = getattr(obj, 'avg_rating', None)
        if avg_rating is not None:
            return round(avg_rating, 2)
        return None

class RecipeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = [
            'title', 'image_url', 'ingredients', 'instructions', 'mood', 'tags', 'cook_time',
            'difficulty', 'servings', 'calories', 'external_source',
            'is_featured', 'is_public'
        ]

    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Recipe title must be at least 3 characters long")
        return value.strip()

    def validate_cook_time(self, value):
        if value < 1 or value > 480:
            raise serializers.ValidationError("Cook time must be between 1 and 480 minutes")
        return value

    def validate_servings(self, value):
        if value < 1 or value > 20:
            raise serializers.ValidationError("Servings must be between 1 and 20")
        return value

    def validate_calories(self, value):
        if value is not None and (value < 1 or value > 2000):
            raise serializers.ValidationError("Calories must be between 1 and 2000")
        return value

    def validate_ingredients(self, value):
        if not value.strip():
            raise serializers.ValidationError("Ingredients cannot be empty")
        return value.strip()

    def validate_steps(self, value):
        if not value.strip():
            raise serializers.ValidationError("Cooking steps cannot be empty")
        return value.strip()

    def validate_image_url(self, value):
        if value and not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("Image must be a valid URL")
        return value

    def validate_external_source(self, value):
        if value and not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("External source must be a valid URL")
        return value

class FavoriteRecipeSerializer(serializers.ModelSerializer):
    recipe = RecipeSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = FavoriteRecipe
        fields = ['id', 'recipe', 'user', 'created_at', 'notes']
        read_only_fields = ['id', 'created_at']

    def validate_notes(self, value):
        if value and len(value) > 1000:
            raise serializers.ValidationError("Notes cannot exceed 1000 characters")
        return value

class CookedRecipeHistorySerializer(serializers.ModelSerializer):
    recipe = RecipeSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    cooking_time_display = serializers.SerializerMethodField()
    
    class Meta:
        model = CookedRecipeHistory
        fields = [
            'id', 'recipe', 'user', 'cooked_at', 'rating', 'notes', 
            'modifications'
        ]
        read_only_fields = ['id', 'cooked_at']

    def validate_rating(self, value):
        if value is not None and (value < 1 or value > 5):
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value

    def validate_notes(self, value):
        if value and len(value) > 1000:
            raise serializers.ValidationError("Notes cannot exceed 1000 characters")
        return value

class IngredientInputSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    ingredients_list = serializers.SerializerMethodField()
    
    class Meta:
        model = IngredientInput
        fields = ['id', 'ingredients', 'ingredients_list', 'user', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_ingredients_list(self, obj):
        return obj.get_ingredients_list()

    def validate_ingredients(self, value):
        if not value.strip():
            raise serializers.ValidationError("Ingredients cannot be empty")
        ingredients_list = [ing.strip() for ing in value.split(',') if ing.strip()]
        if len(ingredients_list) > 50:
            raise serializers.ValidationError("Cannot add more than 50 ingredients at once")
        return value.strip()

class RecipeSearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=200, required=False)
    mood = serializers.CharField(max_length=50, required=False)
    max_cook_time = serializers.IntegerField(min_value=1, max_value=480, required=False)
    difficulty = serializers.ChoiceField(choices=Recipe.DIFFICULTY_CHOICES, required=False)
    min_servings = serializers.IntegerField(min_value=1, max_value=20, required=False)
    is_featured = serializers.BooleanField(required=False)
    tags = serializers.CharField(max_length=200, required=False)

class RecipeStatisticsSerializer(serializers.Serializer):
    total_recipes = serializers.IntegerField()
    total_favorites = serializers.IntegerField()
    total_cooked = serializers.IntegerField()
    average_rating = serializers.FloatField()
    recipes_by_difficulty = serializers.DictField()
    recipes_by_mood = serializers.DictField()
    top_rated_recipes = RecipeSerializer(many=True)
    most_favorited_recipes = RecipeSerializer(many=True) 