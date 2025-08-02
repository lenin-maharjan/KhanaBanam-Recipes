from rest_framework import generics, status, viewsets, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Sum, Count
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta, date
import logging

from .models import MealLog, NutritionEntry, DailyNutritionGoal
from .serializers import (
    MealLogSerializer, NutritionEntrySerializer, DailyNutritionGoalSerializer,
    NutritionLogSerializer, DailyNutritionSerializer, WeeklyNutritionSerializer,
    MonthlyNutritionSerializer, NutritionAnalyticsSerializer, NutritionRecommendationsSerializer
)
from recipes.models import Recipe

logger = logging.getLogger(__name__)


class NutritionLogViewSet(viewsets.ModelViewSet):
    """ViewSet for nutrition logs"""
    serializer_class = NutritionEntrySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['meal_log__meal_type']
    ordering_fields = ['created_at', 'calories']
    ordering = ['-created_at']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return NutritionEntry.objects.none()
        return NutritionEntry.objects.filter(meal_log__user=self.request.user)
    
    def perform_create(self, serializer):
        # Create meal log if not provided
        meal_type = self.request.data.get('meal_type')
        notes = self.request.data.get('notes', '')
        
        meal_log, created = MealLog.objects.get_or_create(
            user=self.request.user,
            meal_type=meal_type,
            logged_at__date=timezone.now().date(),
            defaults={'notes': notes}
        )
        
        serializer.save(meal_log=meal_log)
        logger.info(f"Nutrition entry created: {serializer.instance.food_name} by user {self.request.user.email}")


class NutritionGoalViewSet(viewsets.ModelViewSet):
    """ViewSet for nutrition goals"""
    serializer_class = DailyNutritionGoalSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return DailyNutritionGoal.objects.none()
        return DailyNutritionGoal.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        logger.info(f"Nutrition goals created for user {self.request.user.email}")
    
    def perform_update(self, serializer):
        serializer.save()
        logger.info(f"Nutrition goals updated for user {self.request.user.email}")


class DailyNutritionView(generics.GenericAPIView):
    """Get daily nutrition summary"""
    serializer_class = NutritionEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Get date from query params or use today
            target_date = request.query_params.get('date')
            if target_date:
                try:
                    target_date = datetime.strptime(target_date, '%Y-%m-%d').date()
                except ValueError:
                    return Response({
                        'status': 'error',
                        'error': 'Invalid date format. Use YYYY-MM-DD',
                        'code': 'INVALID_DATE'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                target_date = timezone.now().date()
            
            # Get meal logs for the day
            meal_logs = MealLog.objects.filter(
                user=request.user,
                logged_at__date=target_date
            ).prefetch_related('nutrition_entries')
            
            # Calculate totals
            total_calories = 0
            total_protein = 0
            total_carbs = 0
            total_fats = 0
            total_fiber = 0
            total_sugar = 0
            total_sodium = 0
            
            for meal_log in meal_logs:
                for entry in meal_log.nutrition_entries.all():
                    total_calories += entry.calories
                    total_protein += float(entry.protein)
                    total_carbs += float(entry.carbs)
                    total_fats += float(entry.fats)
                    total_fiber += float(entry.fiber)
                    total_sugar += float(entry.sugar)
                    total_sodium += entry.sodium
            
            # Get user's nutrition goals
            goals, created = DailyNutritionGoal.objects.get_or_create(
                user=request.user,
                defaults={
                    'calories_goal': 2000,
                    'protein_goal': 50,
                    'carbs_goal': 250,
                    'fats_goal': 65,
                    'fiber_goal': 25
                }
            )
            
            # Calculate progress percentages
            progress_percentage = {
                'calories': min(100, (total_calories / goals.calories_goal) * 100) if goals.calories_goal > 0 else 0,
                'protein': min(100, (total_protein / goals.protein_goal) * 100) if goals.protein_goal > 0 else 0,
                'carbs': min(100, (total_carbs / goals.carbs_goal) * 100) if goals.carbs_goal > 0 else 0,
                'fats': min(100, (total_fats / goals.fats_goal) * 100) if goals.fats_goal > 0 else 0,
                'fiber': min(100, (total_fiber / goals.fiber_goal) * 100) if goals.fiber_goal > 0 else 0,
            }
            
            daily_data = {
                'date': target_date,
                'total_calories': total_calories,
                'total_protein': total_protein,
                'total_carbs': total_carbs,
                'total_fats': total_fats,
                'total_fiber': total_fiber,
                'total_sugar': total_sugar,
                'total_sodium': total_sodium,
                'goals': DailyNutritionGoalSerializer(goals).data,
                'meals': MealLogSerializer(meal_logs, many=True).data,
                'progress_percentage': progress_percentage
            }
            
            return Response({
                'status': 'success',
                'data': daily_data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving daily nutrition: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving daily nutrition',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class WeeklyNutritionView(generics.GenericAPIView):
    """Get weekly nutrition overview"""
    serializer_class = NutritionEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Get week from query params or use current week
            week_start_str = request.query_params.get('week_start')
            if week_start_str:
                try:
                    week_start = datetime.strptime(week_start_str, '%Y-%m-%d').date()
                except ValueError:
                    return Response({
                        'status': 'error',
                        'error': 'Invalid date format. Use YYYY-MM-DD',
                        'code': 'INVALID_DATE'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                # Get current week start (Monday)
                today = timezone.now().date()
                week_start = today - timedelta(days=today.weekday())
            
            week_end = week_start + timedelta(days=6)
            
            # Get daily summaries for the week
            daily_summaries = []
            weekly_totals = {
                'calories': 0, 'protein': 0, 'carbs': 0, 'fats': 0,
                'fiber': 0, 'sugar': 0, 'sodium': 0
            }
            
            for i in range(7):
                current_date = week_start + timedelta(days=i)
                meal_logs = MealLog.objects.filter(
                    user=request.user,
                    logged_at__date=current_date
                ).prefetch_related('nutrition_entries')
                
                daily_totals = {
                    'calories': 0, 'protein': 0, 'carbs': 0, 'fats': 0,
                    'fiber': 0, 'sugar': 0, 'sodium': 0
                }
                
                for meal_log in meal_logs:
                    for entry in meal_log.nutrition_entries.all():
                        daily_totals['calories'] += entry.calories
                        daily_totals['protein'] += float(entry.protein)
                        daily_totals['carbs'] += float(entry.carbs)
                        daily_totals['fats'] += float(entry.fats)
                        daily_totals['fiber'] += float(entry.fiber)
                        daily_totals['sugar'] += float(entry.sugar)
                        daily_totals['sodium'] += entry.sodium
                
                # Add to weekly totals
                for key in weekly_totals:
                    weekly_totals[key] += daily_totals[key]
                
                daily_summaries.append({
                    'date': current_date,
                    'total_calories': daily_totals['calories'],
                    'total_protein': daily_totals['protein'],
                    'total_carbs': daily_totals['carbs'],
                    'total_fats': daily_totals['fats'],
                    'total_fiber': daily_totals['fiber'],
                    'total_sugar': daily_totals['sugar'],
                    'total_sodium': daily_totals['sodium'],
                    'meals': MealLogSerializer(meal_logs, many=True).data
                })
            
            # Calculate weekly averages
            weekly_averages = {
                'calories': weekly_totals['calories'] / 7,
                'protein': weekly_totals['protein'] / 7,
                'carbs': weekly_totals['carbs'] / 7,
                'fats': weekly_totals['fats'] / 7,
                'fiber': weekly_totals['fiber'] / 7,
                'sugar': weekly_totals['sugar'] / 7,
                'sodium': weekly_totals['sodium'] / 7,
            }
            
            weekly_data = {
                'week_start': week_start,
                'week_end': week_end,
                'daily_summaries': daily_summaries,
                'weekly_averages': weekly_averages,
                'weekly_totals': weekly_totals
            }
            
            return Response({
                'status': 'success',
                'data': weekly_data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving weekly nutrition: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving weekly nutrition',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MonthlyNutritionView(generics.GenericAPIView):
    """Get monthly nutrition overview"""
    serializer_class = NutritionEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Get month from query params or use current month
            month_str = request.query_params.get('month')
            year_str = request.query_params.get('year')
            
            if month_str and year_str:
                try:
                    month = int(month_str)
                    year = int(year_str)
                    if month < 1 or month > 12:
                        raise ValueError("Invalid month")
                except ValueError:
                    return Response({
                        'status': 'error',
                        'error': 'Invalid month or year',
                        'code': 'INVALID_DATE'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                today = timezone.now().date()
                month = today.month
                year = today.year
            
            # Calculate month start and end
            month_start = date(year, month, 1)
            if month == 12:
                month_end = date(year + 1, 1, 1) - timedelta(days=1)
            else:
                month_end = date(year, month + 1, 1) - timedelta(days=1)
            
            # Get nutrition data for the month
            meal_logs = MealLog.objects.filter(
                user=request.user,
                logged_at__date__range=[month_start, month_end]
            ).prefetch_related('nutrition_entries')
            
            # Calculate monthly totals
            monthly_totals = {
                'calories': 0, 'protein': 0, 'carbs': 0, 'fats': 0,
                'fiber': 0, 'sugar': 0, 'sodium': 0
            }
            
            for meal_log in meal_logs:
                for entry in meal_log.nutrition_entries.all():
                    monthly_totals['calories'] += entry.calories
                    monthly_totals['protein'] += float(entry.protein)
                    monthly_totals['carbs'] += float(entry.carbs)
                    monthly_totals['fats'] += float(entry.fats)
                    monthly_totals['fiber'] += float(entry.fiber)
                    monthly_totals['sugar'] += float(entry.sugar)
                    monthly_totals['sodium'] += entry.sodium
            
            # Calculate monthly averages
            days_in_month = (month_end - month_start).days + 1
            monthly_averages = {
                'calories': monthly_totals['calories'] / days_in_month,
                'protein': monthly_totals['protein'] / days_in_month,
                'carbs': monthly_totals['carbs'] / days_in_month,
                'fats': monthly_totals['fats'] / days_in_month,
                'fiber': monthly_totals['fiber'] / days_in_month,
                'sugar': monthly_totals['sugar'] / days_in_month,
                'sodium': monthly_totals['sodium'] / days_in_month,
            }
            
            monthly_data = {
                'month': month,
                'year': year,
                'monthly_averages': monthly_averages,
                'monthly_totals': monthly_totals,
                'trend_data': {}  # Placeholder for trend analysis
            }
            
            return Response({
                'status': 'success',
                'data': monthly_data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving monthly nutrition: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving monthly nutrition',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NutritionAnalyticsView(generics.GenericAPIView):
    """Get nutrition analytics"""
    serializer_class = NutritionEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Get date range from query params or use last 30 days
            days = int(request.query_params.get('days', 30))
            
            start_date = timezone.now().date() - timedelta(days=days)
            
            # Get nutrition entries for the period
            entries = NutritionEntry.objects.filter(
                meal_log__user=request.user,
                created_at__date__gte=start_date
            )
            
            # Calculate analytics
            total_entries = entries.count()
            average_calories = entries.aggregate(avg=Avg('calories'))['avg'] or 0
            average_protein = entries.aggregate(avg=Avg('protein'))['avg'] or 0
            average_carbs = entries.aggregate(avg=Avg('carbs'))['avg'] or 0
            average_fats = entries.aggregate(avg=Avg('fats'))['avg'] or 0
            
            # Most common meals
            most_common_meals = entries.values('food_name').annotate(
                count=Count('id')
            ).order_by('-count')[:10]
            
            # Goal achievement rate (placeholder)
            goal_achievement_rate = 75.0  # This would be calculated based on goals vs actual
            
            analytics_data = {
                'total_entries': total_entries,
                'average_calories': round(average_calories, 2),
                'average_protein': round(float(average_protein), 2),
                'average_carbs': round(float(average_carbs), 2),
                'average_fats': round(float(average_fats), 2),
                'most_common_meals': list(most_common_meals),
                'nutrition_trends': {},  # Placeholder for trend data
                'goal_achievement_rate': goal_achievement_rate
            }
            
            return Response({
                'status': 'success',
                'data': analytics_data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving nutrition analytics: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving nutrition analytics',
                'code': 'ANALYTICS_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NutritionRecommendationsView(generics.GenericAPIView):
    """Get nutrition recommendations"""
    serializer_class = NutritionEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Get user's current nutrition data
            today = timezone.now().date()
            meal_logs = MealLog.objects.filter(
                user=request.user,
                logged_at__date=today
            ).prefetch_related('nutrition_entries')
            
            # Calculate today's totals
            today_totals = {
                'calories': 0, 'protein': 0, 'carbs': 0, 'fats': 0, 'fiber': 0
            }
            
            for meal_log in meal_logs:
                for entry in meal_log.nutrition_entries.all():
                    today_totals['calories'] += entry.calories
                    today_totals['protein'] += float(entry.protein)
                    today_totals['carbs'] += float(entry.carbs)
                    today_totals['fats'] += float(entry.fats)
                    today_totals['fiber'] += float(entry.fiber)
            
            # Get user's goals
            goals, created = DailyNutritionGoal.objects.get_or_create(
                user=request.user,
                defaults={
                    'calories_goal': 2000,
                    'protein_goal': 50,
                    'carbs_goal': 250,
                    'fats_goal': 65,
                    'fiber_goal': 25
                }
            )
            
            # Generate recommendations
            calorie_recommendation = "Maintain current calorie intake"
            if today_totals['calories'] < goals.calories_goal * 0.8:
                calorie_recommendation = "Consider increasing calorie intake"
            elif today_totals['calories'] > goals.calories_goal * 1.2:
                calorie_recommendation = "Consider reducing calorie intake"
            
            macro_recommendations = {}
            if today_totals['protein'] < goals.protein_goal * 0.8:
                macro_recommendations['protein'] = "Increase protein intake"
            if today_totals['carbs'] < goals.carbs_goal * 0.8:
                macro_recommendations['carbs'] = "Increase carbohydrate intake"
            if today_totals['fats'] < goals.fats_goal * 0.8:
                macro_recommendations['fats'] = "Increase healthy fat intake"
            if today_totals['fiber'] < goals.fiber_goal * 0.8:
                macro_recommendations['fiber'] = "Increase fiber intake"
            
            # Meal suggestions (placeholder)
            meal_suggestions = [
                "Add more vegetables to your meals",
                "Include lean protein sources",
                "Choose whole grains over refined grains"
            ]
            
            # Improvement tips
            improvement_tips = [
                "Track your meals consistently",
                "Set realistic nutrition goals",
                "Focus on whole, unprocessed foods"
            ]
            
            recommendations_data = {
                'calorie_recommendation': calorie_recommendation,
                'macro_recommendations': macro_recommendations,
                'meal_suggestions': meal_suggestions,
                'improvement_tips': improvement_tips
            }
            
            return Response({
                'status': 'success',
                'data': recommendations_data
            })
            
        except Exception as e:
            logger.error(f"Error generating nutrition recommendations: {e}")
            return Response({
                'status': 'error',
                'error': 'Error generating nutrition recommendations',
                'code': 'RECOMMENDATIONS_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR) 