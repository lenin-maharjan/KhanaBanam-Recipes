from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

router = DefaultRouter()
router.register(r'profiles', views.UserProfileViewSet, basename='profile')
router.register(r'preferences', views.UserPreferenceViewSet, basename='preference')
router.register(r'activities', views.UserActivityViewSet, basename='activity')
router.register(r'achievements', views.UserAchievementViewSet, basename='achievement')

urlpatterns = [
    # Authentication endpoints
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', TokenObtainPairView.as_view(), name='user-login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('logout/', views.UserLogoutView.as_view(), name='user-logout'),
    
    # User profile and preferences
    path('profile/', views.UserProfileDetailView.as_view(), name='user-profile-detail'),
    path('preferences/', views.UserPreferenceDetailView.as_view(), name='user-preferences-detail'),
    
    # Include router URLs
    path('', include(router.urls)),
] 