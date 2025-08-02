from django.shortcuts import render
from django.conf import settings
from rest_framework import generics, status, viewsets, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db import transaction
from django.core.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from django.core.cache import cache
from django.contrib.auth import update_session_auth_hash
from django.utils import timezone
import logging

from .models import CustomUser, UserProfile, UserActivity, UserPreference, UserAchievement
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserDetailSerializer,
    UserProfileSerializer, UserPreferenceSerializer, UserActivitySerializer,
    UserAchievementSerializer, ChangePasswordSerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer
)

logger = logging.getLogger(__name__)

# UserViewSet removed - using individual views instead

class UserProfileViewSet(viewsets.ModelViewSet):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['cooking_experience', 'is_public_profile']
    search_fields = ['bio', 'dietary_preferences', 'favorite_cuisines']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-updated_at']

    def get_queryset(self):
        return UserProfile.objects.filter(
            Q(user=self.request.user) | Q(is_public_profile=True)
        )

    def get_serializer_class(self):
        if self.action == 'create':
            return UserProfileCreateSerializer
        return UserProfileSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """Get current user's profile"""
        try:
            profile = self.get_queryset().get(user=request.user)
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except UserProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def recommendations(self, request):
        """Get user recommendations based on profile"""
        try:
            user_profile = self.get_queryset().get(user=request.user)
        except UserProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Find users with similar preferences
        similar_profiles = UserProfile.objects.filter(
            is_public_profile=True
        ).exclude(user=request.user)
        
        recommendations = []
        for profile in similar_profiles[:10]:  # Limit to 10 recommendations
            compatibility_score = 0.0
            common_interests = []
            
            # Check cooking experience compatibility
            if profile.cooking_experience == user_profile.cooking_experience:
                compatibility_score += 0.3
                common_interests.append(f"Same cooking level: {profile.cooking_experience}")
            
            # Check dietary preferences
            user_prefs = set(user_profile.get_dietary_preferences_list())
            profile_prefs = set(profile.get_dietary_preferences_list())
            if user_prefs and profile_prefs:
                common_dietary = user_prefs.intersection(profile_prefs)
                if common_dietary:
                    compatibility_score += 0.2
                    common_interests.append(f"Shared dietary preferences: {', '.join(common_dietary)}")
            
            # Check favorite cuisines
            user_cuisines = set(user_profile.get_favorite_cuisines_list())
            profile_cuisines = set(profile.get_favorite_cuisines_list())
            if user_cuisines and profile_cuisines:
                common_cuisines = user_cuisines.intersection(profile_cuisines)
                if common_cuisines:
                    compatibility_score += 0.2
                    common_interests.append(f"Shared cuisines: {', '.join(common_cuisines)}")
            
            # Check cooking goals similarity
            if user_profile.cooking_goals and profile.cooking_goals:
                if any(goal.lower() in profile.cooking_goals.lower() for goal in user_profile.cooking_goals.split()):
                    compatibility_score += 0.1
                    common_interests.append("Similar cooking goals")
            
            if compatibility_score > 0.1:  # Only include if there's some compatibility
                recommendation = {
                    'user': UserDetailSerializer(profile.user).data,
                    'profile': UserProfileSerializer(profile).data,
                    'compatibility_score': round(compatibility_score, 2),
                    'common_interests': common_interests,
                    'recommended_recipes': []  # Could be populated with recipe recommendations
                }
                recommendations.append(recommendation)
        
        # Sort by compatibility score
        recommendations.sort(key=lambda x: x['compatibility_score'], reverse=True)
        
        return Response({
            'user_profile': UserProfileSerializer(user_profile).data,
            'recommendations': recommendations[:5]  # Return top 5
        })

class UserActivityViewSet(viewsets.ModelViewSet):
    serializer_class = UserActivitySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['created_at', 'activity_type']
    ordering = ['-created_at']

    def get_queryset(self):
        return UserActivity.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent activities"""
        days = request.query_params.get('days', 7)
        try:
            days = int(days)
            if days < 1 or days > 30:
                return Response({'error': 'Days must be between 1 and 30'}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'error': 'Invalid days parameter'}, status=status.HTTP_400_BAD_REQUEST)
        
        start_date = datetime.now() - timedelta(days=days)
        activities = self.get_queryset().filter(created_at__gte=start_date)
        
        page = self.paginate_queryset(activities)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get activities by type"""
        activity_type = request.query_params.get('type')
        if not activity_type:
            return Response({'error': 'Activity type is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        activities = self.get_queryset().filter(activity_type=activity_type)
        
        page = self.paginate_queryset(activities)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)

class UserPreferenceViewSet(viewsets.ModelViewSet):
    serializer_class = UserPreferenceSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-updated_at']

    def get_queryset(self):
        return UserPreference.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return UserPreferenceCreateSerializer
        return UserPreferenceSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_preferences(self, request):
        """Get current user's preferences"""
        try:
            preferences = self.get_queryset().get(user=request.user)
            serializer = self.get_serializer(preferences)
            return Response(serializer.data)
        except UserPreference.DoesNotExist:
            return Response({'error': 'Preferences not found'}, status=status.HTTP_404_NOT_FOUND)

class UserAchievementViewSet(viewsets.ModelViewSet):
    serializer_class = UserAchievementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['unlocked_at', 'achievement_type']
    ordering = ['-unlocked_at']

    def get_queryset(self):
        return UserAchievement.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent achievements"""
        achievements = self.get_queryset()[:10]  # Last 10 achievements
        serializer = self.get_serializer(achievements, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get achievements by type"""
        achievement_type = request.query_params.get('type')
        if not achievement_type:
            return Response({'error': 'Achievement type is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        achievements = self.get_queryset().filter(achievement_type=achievement_type)
        serializer = self.get_serializer(achievements, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get user statistics"""
        cache_key = f'user_statistics_{request.user.id}'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        # Calculate statistics
        total_recipes_created = request.user.created_recipes.count()
        total_recipes_cooked = request.user.cooked_recipes.count()
        total_favorites = request.user.favorite_recipes.count()
        total_moods_recorded = request.user.moods.count()
        total_music_played = request.user.music_preferences.filter(play_count__gt=0).count()
        total_playlists_created = request.user.playlists.count()
        total_achievements = request.user.achievements.count()
        
        # Average recipe rating
        avg_rating = request.user.cooked_recipes.filter(rating__isnull=False).aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0.0
        
        # Most active day (simplified - could be enhanced)
        most_active_day = "Monday"  # Placeholder
        
        # Recent activities
        recent_activities = request.user.activities[:5]
        
        # Recent achievements
        recent_achievements = request.user.achievements[:5]
        
        statistics_data = {
            'total_recipes_created': total_recipes_created,
            'total_recipes_cooked': total_recipes_cooked,
            'total_favorites': total_favorites,
            'total_moods_recorded': total_moods_recorded,
            'total_music_played': total_music_played,
            'total_playlists_created': total_playlists_created,
            'total_achievements': total_achievements,
            'average_recipe_rating': round(avg_rating, 2),
            'most_active_day': most_active_day,
            'recent_activities': UserActivitySerializer(recent_activities, many=True).data,
            'recent_achievements': UserAchievementSerializer(recent_achievements, many=True).data
        }
        
        # Cache for 1 hour
        cache.set(cache_key, statistics_data, 3600)
        
        return Response(statistics_data)


class UserRegistrationView(generics.CreateAPIView):
    """User registration endpoint"""
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                serializer = self.get_serializer(data=request.data)
                serializer.is_valid(raise_exception=True)
                user = serializer.save()
                
                # Create default profile and preferences
                UserProfile.objects.create(user=user)
                UserPreference.objects.create(user=user)
                
                # Generate tokens
                refresh = RefreshToken.for_user(user)
                
                logger.info(f"New user registered: {user.email}")
                
                return Response({
                    'status': 'success',
                    'message': 'User registered successfully',
                    'data': {
                        'user': UserDetailSerializer(user).data,
                        'tokens': {
                            'access': str(refresh.access_token),
                            'refresh': str(refresh),
                        }
                    }
                }, status=status.HTTP_201_CREATED)
                
        except ValidationError as e:
            logger.error(f"Validation error during registration: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Unexpected error during registration: {e}")
            return Response({
                'status': 'error',
                'error': 'An unexpected error occurred',
                'code': 'INTERNAL_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserLogoutView(generics.GenericAPIView):
    """User logout endpoint"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            logger.info(f"User logged out: {request.user.email}")
            
            return Response({
                'status': 'success',
                'message': 'User logged out successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error during logout: {e}")
            return Response({
                'status': 'error',
                'error': 'Error during logout',
                'code': 'LOGOUT_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileDetailView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
    
    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving profile: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving profile',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            logger.info(f"Profile updated for user: {request.user.email}")
            
            return Response({
                'status': 'success',
                'message': 'Profile updated successfully',
                'data': serializer.data
            })
        except ValidationError as e:
            logger.error(f"Validation error updating profile: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            return Response({
                'status': 'error',
                'error': 'Error updating profile',
                'code': 'UPDATE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserPreferenceDetailView(generics.RetrieveUpdateAPIView):
    """Get and update user preferences"""
    serializer_class = UserPreferenceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        preferences, created = UserPreference.objects.get_or_create(user=self.request.user)
        return preferences
    
    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving preferences: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving preferences',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            logger.info(f"Preferences updated for user: {request.user.email}")
            
            return Response({
                'status': 'success',
                'message': 'Preferences updated successfully',
                'data': serializer.data
            })
        except ValidationError as e:
            logger.error(f"Validation error updating preferences: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error updating preferences: {e}")
            return Response({
                'status': 'error',
                'error': 'Error updating preferences',
                'code': 'UPDATE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user profiles (admin only)"""
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['cooking_experience', 'is_public_profile']
    search_fields = ['user__username', 'user__email', 'bio']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


class UserPreferenceViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user preferences (admin only)"""
    queryset = UserPreference.objects.all()
    serializer_class = UserPreferenceSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['email_notifications', 'push_notifications', 'public_profile']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-updated_at']


class UserActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user activities"""
    serializer_class = UserActivitySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['activity_type', 'related_object_type']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return UserActivity.objects.none()
        return UserActivity.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent activities"""
        try:
            recent_activities = self.get_queryset()[:10]
            serializer = self.get_serializer(recent_activities, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving recent activities: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving recent activities',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get activity statistics"""
        try:
            queryset = self.get_queryset()
            stats = {
                'total_activities': queryset.count(),
                'activities_by_type': {},
                'recent_activity_count': queryset.filter(
                    created_at__date=timezone.now().date()
                ).count()
            }
            
            # Count activities by type
            for activity_type, _ in UserActivity.ACTIVITY_TYPES:
                stats['activities_by_type'][activity_type] = queryset.filter(
                    activity_type=activity_type
                ).count()
            
            return Response({
                'status': 'success',
                'data': stats
            })
        except Exception as e:
            logger.error(f"Error retrieving activity statistics: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving activity statistics',
                'code': 'STATISTICS_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserAchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user achievements"""
    serializer_class = UserAchievementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['achievement_type']
    ordering_fields = ['unlocked_at']
    ordering = ['-unlocked_at']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return UserAchievement.objects.none()
        return UserAchievement.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent achievements"""
        try:
            recent_achievements = self.get_queryset()[:5]
            serializer = self.get_serializer(recent_achievements, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving recent achievements: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving recent achievements',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ChangePasswordView(generics.UpdateAPIView):
    """Change user password"""
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]
    
    def update(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            logger.info(f"Password changed for user: {user.email}")
            
            return Response({
                'status': 'success',
                'message': 'Password changed successfully'
            })
        except ValidationError as e:
            logger.error(f"Validation error changing password: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error changing password: {e}")
            return Response({
                'status': 'error',
                'error': 'Error changing password',
                'code': 'PASSWORD_CHANGE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PasswordResetRequestView(generics.GenericAPIView):
    """Request password reset"""
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [AllowAny]
    
    def post(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # In a real implementation, you would send an email here
            # For now, we'll just return a success message
            
            logger.info(f"Password reset requested for: {serializer.validated_data['email']}")
            
            return Response({
                'status': 'success',
                'message': 'Password reset email sent successfully'
            })
        except ValidationError as e:
            logger.error(f"Validation error requesting password reset: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error requesting password reset: {e}")
            return Response({
                'status': 'error',
                'error': 'Error requesting password reset',
                'code': 'PASSWORD_RESET_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PasswordResetConfirmView(generics.GenericAPIView):
    """Confirm password reset"""
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [AllowAny]
    
    def post(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # In a real implementation, you would validate the token here
            # For now, we'll just return a success message
            
            logger.info("Password reset confirmed")
            
            return Response({
                'status': 'success',
                'message': 'Password reset successfully'
            })
        except ValidationError as e:
            logger.error(f"Validation error confirming password reset: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error confirming password reset: {e}")
            return Response({
                'status': 'error',
                'error': 'Error confirming password reset',
                'code': 'PASSWORD_RESET_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
