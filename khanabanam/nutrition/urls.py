from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'logs', views.NutritionLogViewSet, basename='nutrition-log')
router.register(r'goals', views.NutritionGoalViewSet, basename='nutrition-goal')

urlpatterns = [
    # Nutrition tracking endpoints
    path('daily/', views.DailyNutritionView.as_view(), name='daily-nutrition'),
    path('weekly/', views.WeeklyNutritionView.as_view(), name='weekly-nutrition'),
    path('monthly/', views.MonthlyNutritionView.as_view(), name='monthly-nutrition'),
    path('analytics/', views.NutritionAnalyticsView.as_view(), name='nutrition-analytics'),
    path('recommendations/', views.NutritionRecommendationsView.as_view(), name='nutrition-recommendations'),
    
    # Include router URLs
    path('', include(router.urls)),
] 