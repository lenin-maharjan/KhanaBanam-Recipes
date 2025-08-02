from rest_framework import generics, status, viewsets, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
import logging

from .models import Mood, MoodRecommendation, MoodPattern
from .serializers import (
    MoodSerializer, MoodRecommendationSerializer, MoodPatternSerializer,
    MoodLogSerializer, MoodHistorySerializer, MoodAnalyticsSerializer,
    MoodBasedRecommendationsSerializer, MoodStatisticsSerializer
)
from recipes.models import Recipe
from recipes.serializers import RecipeSerializer

logger = logging.getLogger(__name__)


class MoodViewSet(viewsets.ModelViewSet):
    """ViewSet for mood tracking"""
    serializer_class = MoodSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['mood_type', 'intensity']
    ordering_fields = ['created_at', 'intensity']
    ordering = ['-created_at']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Mood.objects.none()
        return Mood.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        logger.info(f"Mood logged for user {self.request.user.email}: {serializer.instance.mood_type}")
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent moods"""
        try:
            recent_moods = self.get_queryset()[:10]
            serializer = self.get_serializer(recent_moods, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving recent moods: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving recent moods',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's moods"""
        try:
            today = timezone.now().date()
            today_moods = self.get_queryset().filter(created_at__date=today)
            serializer = self.get_serializer(today_moods, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving today's moods: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving today\'s moods',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MoodRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for mood-based recommendations"""
    serializer_class = MoodRecommendationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['mood__mood_type']
    ordering_fields = ['confidence_score', 'created_at']
    ordering = ['-confidence_score']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return MoodRecommendation.objects.none()
        return MoodRecommendation.objects.filter(mood__user=self.request.user)


class MoodPatternViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for mood patterns"""
    serializer_class = MoodPatternSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['mood_type', 'day_of_week', 'time_of_day']
    ordering_fields = ['frequency', 'average_intensity', 'last_updated']
    ordering = ['-frequency']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return MoodPattern.objects.none()
        return MoodPattern.objects.filter(user=self.request.user)


class MoodLogView(generics.CreateAPIView):
    """Log a new mood entry"""
    serializer_class = MoodLogSerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # Create mood entry
            mood = Mood.objects.create(
                user=request.user,
                mood_type=serializer.validated_data['mood_type'],
                intensity=serializer.validated_data['intensity'],
                notes=serializer.validated_data.get('notes', '')
            )
            
            logger.info(f"Mood logged for user {request.user.email}: {mood.mood_type}")
            
            return Response({
                'status': 'success',
                'message': 'Mood logged successfully',
                'data': MoodSerializer(mood).data
            }, status=status.HTTP_201_CREATED)
            
        except ValidationError as e:
            logger.error(f"Validation error logging mood: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error logging mood: {e}")
            return Response({
                'status': 'error',
                'error': 'Error logging mood',
                'code': 'LOGGING_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MoodHistoryView(generics.GenericAPIView):
    """Get mood history with filters"""
    serializer_class = MoodSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            serializer = MoodHistorySerializer(data=request.query_params)
            serializer.is_valid(raise_exception=True)
            
            queryset = Mood.objects.filter(user=request.user)
            
            # Apply filters
            start_date = serializer.validated_data.get('start_date')
            end_date = serializer.validated_data.get('end_date')
            mood_type = serializer.validated_data.get('mood_type')
            limit = serializer.validated_data.get('limit', 20)
            
            if start_date:
                queryset = queryset.filter(created_at__date__gte=start_date)
            if end_date:
                queryset = queryset.filter(created_at__date__lte=end_date)
            if mood_type:
                queryset = queryset.filter(mood_type=mood_type)
            
            # Apply limit and ordering
            moods = queryset.order_by('-created_at')[:limit]
            
            return Response({
                'status': 'success',
                'data': MoodSerializer(moods, many=True).data
            })
            
        except ValidationError as e:
            logger.error(f"Validation error retrieving mood history: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error retrieving mood history: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving mood history',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MoodAnalyticsView(generics.GenericAPIView):
    """Get mood analytics and statistics"""
    serializer_class = MoodSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            queryset = Mood.objects.filter(user=request.user)
            
            # Calculate statistics
            total_moods = queryset.count()
            average_intensity = queryset.aggregate(avg=Avg('intensity'))['avg'] or 0
            
            # Mood distribution
            moods_by_type = {}
            for mood_type, _ in Mood.MOOD_TYPES:
                count = queryset.filter(mood_type=mood_type).count()
                if count > 0:
                    moods_by_type[mood_type] = count
            
            # Most common mood
            most_common_mood = queryset.values('mood_type').annotate(
                count=Count('id')
            ).order_by('-count').first()
            most_common_mood = most_common_mood['mood_type'] if most_common_mood else None
            
            # Recent moods
            recent_moods = queryset.order_by('-created_at')[:5]
            
            # Mood trends (last 7 days)
            seven_days_ago = timezone.now() - timedelta(days=7)
            recent_moods_data = queryset.filter(
                created_at__gte=seven_days_ago
            ).values('created_at__date', 'mood_type').annotate(
                count=Count('id'),
                avg_intensity=Avg('intensity')
            ).order_by('created_at__date')
            
            mood_trends = {}
            for entry in recent_moods_data:
                date = entry['created_at__date'].isoformat()
                if date not in mood_trends:
                    mood_trends[date] = {}
                mood_trends[date][entry['mood_type']] = {
                    'count': entry['count'],
                    'avg_intensity': float(entry['avg_intensity'])
                }
            
            analytics_data = {
                'total_moods': total_moods,
                'moods_by_type': moods_by_type,
                'average_intensity': round(average_intensity, 2),
                'most_common_mood': most_common_mood,
                'mood_trends': mood_trends,
                'recent_moods': MoodSerializer(recent_moods, many=True).data
            }
            
            return Response({
                'status': 'success',
                'data': analytics_data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving mood analytics: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving mood analytics',
                'code': 'ANALYTICS_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MoodBasedRecommendationsView(generics.GenericAPIView):
    """Get mood-based recipe recommendations"""
    serializer_class = MoodSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            serializer = MoodBasedRecommendationsSerializer(data=request.query_params)
            serializer.is_valid(raise_exception=True)
            
            mood_type = serializer.validated_data['mood_type']
            limit = serializer.validated_data.get('limit', 10)
            include_patterns = serializer.validated_data.get('include_patterns', True)
            
            # Get recipes based on mood
            mood_queries = {
                'happy': ['cheerful', 'bright', 'colorful', 'fun', 'vibrant'],
                'sad': ['comfort', 'warm', 'cozy', 'nourishing', 'healing'],
                'tired': ['quick', 'easy', 'simple', 'energy', 'boost'],
                'lazy': ['one-pot', 'minimal', 'effort', 'simple', 'quick'],
                'celebration': ['special', 'fancy', 'party', 'festive', 'elegant'],
                'comfort': ['cozy', 'homestyle', 'traditional', 'warm', 'familiar'],
                'energetic': ['fresh', 'vibrant', 'healthy', 'energizing', 'light'],
                'stressed': ['calming', 'soothing', 'gentle', 'relaxing', 'peaceful'],
                'relaxed': ['smooth', 'tranquil', 'peaceful', 'gentle', 'easy'],
                'excited': ['adventurous', 'bold', 'spicy', 'exciting', 'unique']
            }
            
            query_terms = mood_queries.get(mood_type, [mood_type])
            
            # Find recipes matching mood
            recipes = Recipe.objects.filter(is_public=True)
            for term in query_terms[:3]:  # Use first 3 terms
                recipes = recipes.filter(
                    Q(title__icontains=term) |
                    Q(tags__icontains=term) |
                    Q(ingredients__icontains=term)
                )
            
            # Limit results
            recipes = recipes[:limit]
            
            # Include mood patterns if requested
            patterns_data = None
            if include_patterns:
                patterns = MoodPattern.objects.filter(
                    user=request.user,
                    mood_type=mood_type
                ).order_by('-frequency')[:3]
                patterns_data = MoodPatternSerializer(patterns, many=True).data
            
            recommendations_data = {
                'mood_type': mood_type,
                'recipes': RecipeSerializer(recipes, many=True).data,
                'patterns': patterns_data,
                'query_terms': query_terms[:3]
            }
            
            return Response({
                'status': 'success',
                'data': recommendations_data
            })
            
        except ValidationError as e:
            logger.error(f"Validation error getting mood recommendations: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error getting mood recommendations: {e}")
            return Response({
                'status': 'error',
                'error': 'Error getting mood recommendations',
                'code': 'RECOMMENDATIONS_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
