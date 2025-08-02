from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'moods', views.MoodViewSet, basename='mood')
router.register(r'recommendations', views.MoodRecommendationViewSet, basename='mood-recommendation')
router.register(r'patterns', views.MoodPatternViewSet, basename='mood-pattern')

urlpatterns = [
    # Mood tracking endpoints
    path('log/', views.MoodLogView.as_view(), name='mood-log'),
    path('history/', views.MoodHistoryView.as_view(), name='mood-history'),
    path('analytics/', views.MoodAnalyticsView.as_view(), name='mood-analytics'),
    path('recommendations/', views.MoodBasedRecommendationsView.as_view(), name='mood-recommendations'),
    
    # Include router URLs
    path('', include(router.urls)),
] 