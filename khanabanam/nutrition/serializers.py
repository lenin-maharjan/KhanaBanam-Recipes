from rest_framework import serializers
from .models import MealLog, NutritionEntry, DailyNutritionGoal
from recipes.serializers import RecipeSerializer


class MealLogSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    meal_type_display = serializers.CharField(source='get_meal_type_display', read_only=True)
    
    class Meta:
        model = MealLog
        fields = [
            'id', 'user', 'meal_type', 'meal_type_display', 'logged_at', 'notes'
        ]
        read_only_fields = ['id', 'user', 'logged_at']
    
    def validate_notes(self, value):
        if value and len(value) > 1000:
            raise serializers.ValidationError('Notes cannot exceed 1000 characters')
        return value


class NutritionEntrySerializer(serializers.ModelSerializer):
    meal_log = MealLogSerializer(read_only=True)
    recipe = RecipeSerializer(read_only=True)
    total_macros = serializers.DictField(read_only=True)
    
    class Meta:
        model = NutritionEntry
        fields = [
            'id', 'meal_log', 'recipe', 'food_name', 'calories', 'protein', 'carbs',
            'fats', 'fiber', 'sugar', 'sodium', 'serving_size', 'total_macros', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate_calories(self, value):
        if value < 0 or value > 5000:
            raise serializers.ValidationError('Calories must be between 0 and 5000')
        return value
    
    def validate_protein(self, value):
        if value < 0:
            raise serializers.ValidationError('Protein cannot be negative')
        return value
    
    def validate_carbs(self, value):
        if value < 0:
            raise serializers.ValidationError('Carbohydrates cannot be negative')
        return value
    
    def validate_fats(self, value):
        if value < 0:
            raise serializers.ValidationError('Fats cannot be negative')
        return value
    
    def validate_fiber(self, value):
        if value < 0:
            raise serializers.ValidationError('Fiber cannot be negative')
        return value
    
    def validate_sugar(self, value):
        if value < 0:
            raise serializers.ValidationError('Sugar cannot be negative')
        return value
    
    def validate_sodium(self, value):
        if value < 0:
            raise serializers.ValidationError('Sodium cannot be negative')
        return value


class DailyNutritionGoalSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = DailyNutritionGoal
        fields = [
            'id', 'user', 'calories_goal', 'protein_goal', 'carbs_goal',
            'fats_goal', 'fiber_goal', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def validate_calories_goal(self, value):
        if value < 500 or value > 5000:
            raise serializers.ValidationError('Calories goal must be between 500 and 5000')
        return value
    
    def validate_protein_goal(self, value):
        if value < 10 or value > 300:
            raise serializers.ValidationError('Protein goal must be between 10 and 300 grams')
        return value
    
    def validate_carbs_goal(self, value):
        if value < 50 or value > 600:
            raise serializers.ValidationError('Carbohydrates goal must be between 50 and 600 grams')
        return value
    
    def validate_fats_goal(self, value):
        if value < 20 or value > 150:
            raise serializers.ValidationError('Fats goal must be between 20 and 150 grams')
        return value
    
    def validate_fiber_goal(self, value):
        if value < 10 or value > 100:
            raise serializers.ValidationError('Fiber goal must be between 10 and 100 grams')
        return value


class NutritionLogSerializer(serializers.Serializer):
    meal_type = serializers.ChoiceField(choices=MealLog.MEAL_TYPES)
    food_name = serializers.CharField(max_length=200)
    calories = serializers.IntegerField(min_value=0, max_value=5000)
    protein = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=0)
    carbs = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=0)
    fats = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=0)
    fiber = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=0, required=False, default=0)
    sugar = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=0, required=False, default=0)
    sodium = serializers.IntegerField(min_value=0, required=False, default=0)
    serving_size = serializers.CharField(max_length=100, required=False, default="1 serving")
    notes = serializers.CharField(max_length=1000, required=False, allow_blank=True)
    recipe_id = serializers.IntegerField(required=False, allow_null=True)


class DailyNutritionSerializer(serializers.Serializer):
    date = serializers.DateField()
    total_calories = serializers.IntegerField()
    total_protein = serializers.DecimalField(max_digits=8, decimal_places=2)
    total_carbs = serializers.DecimalField(max_digits=8, decimal_places=2)
    total_fats = serializers.DecimalField(max_digits=8, decimal_places=2)
    total_fiber = serializers.DecimalField(max_digits=8, decimal_places=2)
    total_sugar = serializers.DecimalField(max_digits=8, decimal_places=2)
    total_sodium = serializers.IntegerField()
    goals = DailyNutritionGoalSerializer()
    meals = MealLogSerializer(many=True)
    progress_percentage = serializers.DictField()


class WeeklyNutritionSerializer(serializers.Serializer):
    week_start = serializers.DateField()
    week_end = serializers.DateField()
    daily_summaries = DailyNutritionSerializer(many=True)
    weekly_averages = serializers.DictField()
    weekly_totals = serializers.DictField()


class MonthlyNutritionSerializer(serializers.Serializer):
    month = serializers.CharField()
    year = serializers.IntegerField()
    daily_summaries = DailyNutritionSerializer(many=True)
    monthly_averages = serializers.DictField()
    monthly_totals = serializers.DictField()
    trend_data = serializers.DictField()


class NutritionAnalyticsSerializer(serializers.Serializer):
    total_entries = serializers.IntegerField()
    average_calories = serializers.FloatField()
    average_protein = serializers.FloatField()
    average_carbs = serializers.FloatField()
    average_fats = serializers.FloatField()
    most_common_meals = serializers.ListField()
    nutrition_trends = serializers.DictField()
    goal_achievement_rate = serializers.FloatField()


class NutritionRecommendationsSerializer(serializers.Serializer):
    calorie_recommendation = serializers.CharField()
    macro_recommendations = serializers.DictField()
    meal_suggestions = serializers.ListField()
    improvement_tips = serializers.ListField() 