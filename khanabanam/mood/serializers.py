from rest_framework import serializers
from .models import Mood, MoodRecommendation, MoodPattern
from recipes.serializers import RecipeSerializer


class MoodSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    mood_type_display = serializers.CharField(source='get_mood_type_display', read_only=True)
    
    class Meta:
        model = Mood
        fields = [
            'id', 'user', 'mood_type', 'mood_type_display', 'intensity', 
            'notes', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']
    
    def validate_intensity(self, value):
        if value < 1 or value > 10:
            raise serializers.ValidationError('Intensity must be between 1 and 10')
        return value
    
    def validate_notes(self, value):
        if value and len(value) > 1000:
            raise serializers.ValidationError('Notes cannot exceed 1000 characters')
        return value


class MoodRecommendationSerializer(serializers.ModelSerializer):
    mood = MoodSerializer(read_only=True)
    recipe = RecipeSerializer(read_only=True)
    
    class Meta:
        model = MoodRecommendation
        fields = [
            'id', 'mood', 'recipe', 'confidence_score', 'reason', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate_confidence_score(self, value):
        if value < 0 or value > 1:
            raise serializers.ValidationError('Confidence score must be between 0 and 1')
        return value


class MoodPatternSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    mood_type_display = serializers.CharField(source='get_mood_type_display', read_only=True)
    day_display = serializers.CharField(source='get_day_display', read_only=True)
    time_of_day_display = serializers.CharField(source='get_time_of_day_display', read_only=True)
    
    class Meta:
        model = MoodPattern
        fields = [
            'id', 'user', 'mood_type', 'mood_type_display', 'day_of_week', 
            'day_display', 'time_of_day', 'time_of_day_display', 'frequency',
            'average_intensity', 'last_updated'
        ]
        read_only_fields = ['id', 'user', 'last_updated']
    
    def validate_day_of_week(self, value):
        if value < 0 or value > 6:
            raise serializers.ValidationError('Day of week must be between 0 and 6')
        return value
    
    def validate_average_intensity(self, value):
        if value < 1 or value > 10:
            raise serializers.ValidationError('Average intensity must be between 1 and 10')
        return value


class MoodLogSerializer(serializers.Serializer):
    mood_type = serializers.ChoiceField(choices=Mood.MOOD_TYPES)
    intensity = serializers.IntegerField(min_value=1, max_value=10)
    notes = serializers.CharField(max_length=1000, required=False, allow_blank=True)


class MoodHistorySerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    mood_type = serializers.ChoiceField(choices=Mood.MOOD_TYPES, required=False)
    limit = serializers.IntegerField(min_value=1, max_value=100, default=20)


class MoodAnalyticsSerializer(serializers.Serializer):
    total_moods = serializers.IntegerField()
    moods_by_type = serializers.DictField()
    average_intensity = serializers.FloatField()
    most_common_mood = serializers.CharField()
    mood_trends = serializers.DictField()
    recent_moods = MoodSerializer(many=True)


class MoodBasedRecommendationsSerializer(serializers.Serializer):
    mood_type = serializers.ChoiceField(choices=Mood.MOOD_TYPES)
    limit = serializers.IntegerField(min_value=1, max_value=20, default=10)
    include_patterns = serializers.BooleanField(default=True)


class MoodStatisticsSerializer(serializers.Serializer):
    total_moods_logged = serializers.IntegerField()
    average_intensity = serializers.FloatField()
    most_common_mood = serializers.CharField()
    mood_distribution = serializers.DictField()
    weekly_patterns = serializers.ListField()
    recent_activity = serializers.ListField() 