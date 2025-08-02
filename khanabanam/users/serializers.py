from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser, UserProfile, UserPreference, UserActivity, UserAchievement


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name']
        extra_kwargs = {
            'username': {'min_length': 3, 'max_length': 30},
            'email': {'required': True},
            'first_name': {'required': False},
            'last_name': {'required': False},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = CustomUser.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid email or password')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include email and password')
        
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    dietary_preferences_list = serializers.SerializerMethodField()
    allergies_list = serializers.SerializerMethodField()
    favorite_cuisines_list = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'bio', 'date_of_birth', 'phone_number', 'address',
            'profile_picture', 'cooking_experience', 'dietary_preferences',
            'dietary_preferences_list', 'allergies', 'allergies_list',
            'favorite_cuisines', 'favorite_cuisines_list', 'cooking_goals',
            'is_public_profile', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def get_dietary_preferences_list(self, obj):
        return obj.get_dietary_preferences_list()
    
    def get_allergies_list(self, obj):
        return obj.get_allergies_list()
    
    def get_favorite_cuisines_list(self, obj):
        return obj.get_favorite_cuisines_list()
    
    def validate_phone_number(self, value):
        if value and len(value) > 20:
            raise serializers.ValidationError('Phone number cannot exceed 20 characters')
        return value
    
    def validate_bio(self, value):
        if value and len(value) > 500:
            raise serializers.ValidationError('Bio cannot exceed 500 characters')
        return value


class UserPreferenceSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = UserPreference
        fields = [
            'id', 'user', 'email_notifications', 'push_notifications',
            'recipe_recommendations', 'music_recommendations', 'mood_tracking',
            'public_profile', 'share_cooking_history', 'language', 'timezone',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class UserActivitySerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    
    class Meta:
        model = UserActivity
        fields = [
            'id', 'user', 'activity_type', 'activity_type_display', 'description',
            'related_object_id', 'related_object_type', 'metadata', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


class UserAchievementSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    achievement_type_display = serializers.CharField(source='get_achievement_type_display', read_only=True)
    
    class Meta:
        model = UserAchievement
        fields = [
            'id', 'user', 'achievement_type', 'achievement_type_display',
            'title', 'description', 'icon_url', 'unlocked_at', 'metadata'
        ]
        read_only_fields = ['id', 'user', 'unlocked_at']


class UserDetailSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    preferences = UserPreferenceSerializer(read_only=True)
    achievements_count = serializers.SerializerMethodField()
    activities_count = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'is_verified',
            'date_joined', 'last_login', 'profile', 'preferences',
            'achievements_count', 'activities_count'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'achievements_count', 'activities_count']
    
    def get_achievements_count(self, obj):
        return obj.achievements.count()
    
    def get_activities_count(self, obj):
        return obj.activities.count()


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")
        return attrs
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect')
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()
    
    def validate_email(self, value):
        if not CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError('No user found with this email address')
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs 