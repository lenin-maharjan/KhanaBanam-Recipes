from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tracks', views.MusicTrackViewSet, basename='music-track')
router.register(r'playlists', views.MusicPlaylistViewSet, basename='music-playlist')
router.register(r'recommendations', views.MusicRecommendationViewSet, basename='music-recommendation')

urlpatterns = [
    # Music library endpoints
    path('search/', views.MusicSearchView.as_view(), name='music-search'),
    path('genres/', views.MusicGenreView.as_view(), name='music-genres'),
    path('favorites/', views.MusicFavoritesView.as_view(), name='music-favorites'),
    path('recent/', views.MusicRecentView.as_view(), name='music-recent'),
    
    # Include router URLs
    path('', include(router.urls)),
] 