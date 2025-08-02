from rest_framework import generics, status, viewsets, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count, Sum
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
import logging

from .models import MusicGenre, MusicTrack, UserMusicPreference, MusicPlaylist, PlaylistTrack, MusicRecommendation
from .serializers import (
    MusicGenreSerializer, MusicTrackSerializer, UserMusicPreferenceSerializer,
    MusicPlaylistSerializer, MusicPlaylistCreateSerializer, MusicRecommendationSerializer,
    MusicSearchSerializer, MusicGenreViewSerializer, MusicFavoritesSerializer,
    MusicRecentSerializer, MusicStatisticsSerializer, PlaylistAddTrackSerializer,
    PlaylistRemoveTrackSerializer, TrackPlaySerializer, TrackRateSerializer
)

logger = logging.getLogger(__name__)


class MusicTrackViewSet(viewsets.ModelViewSet):
    """ViewSet for music tracks"""
    queryset = MusicTrack.objects.filter(is_active=True)
    serializer_class = MusicTrackSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['genre', 'artist', 'album']
    search_fields = ['title', 'artist', 'album']
    ordering_fields = ['title', 'artist', 'duration', 'created_at']
    ordering = ['title']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MusicTrackSerializer
        return MusicTrackSerializer
    
    @action(detail=True, methods=['post'])
    def play(self, request, pk=None):
        """Mark a track as played"""
        try:
            track = self.get_object()
            serializer = TrackPlaySerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # Update or create user preference
            preference, created = UserMusicPreference.objects.get_or_create(
                user=request.user,
                track=track,
                defaults={'play_count': 0, 'last_played': timezone.now()}
            )
            
            preference.play_count += 1
            preference.last_played = timezone.now()
            preference.save()
            
            logger.info(f"Track played: {track.title} by user {request.user.email}")
            
            return Response({
                'status': 'success',
                'message': 'Track marked as played',
                'data': {
                    'track': MusicTrackSerializer(track).data,
                    'play_count': preference.play_count
                }
            })
            
        except ValidationError as e:
            logger.error(f"Validation error playing track: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error playing track: {e}")
            return Response({
                'status': 'error',
                'error': 'Error playing track',
                'code': 'PLAY_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        """Rate a track"""
        try:
            track = self.get_object()
            serializer = TrackRateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # Update or create user preference
            preference, created = UserMusicPreference.objects.get_or_create(
                user=request.user,
                track=track,
                defaults={'rating': serializer.validated_data['rating']}
            )
            
            preference.rating = serializer.validated_data['rating']
            preference.save()
            
            logger.info(f"Track rated: {track.title} by user {request.user.email}")
            
            return Response({
                'status': 'success',
                'message': 'Track rated successfully',
                'data': {
                    'track': MusicTrackSerializer(track).data,
                    'rating': preference.rating
                }
            })
            
        except ValidationError as e:
            logger.error(f"Validation error rating track: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error rating track: {e}")
            return Response({
                'status': 'error',
                'error': 'Error rating track',
                'code': 'RATE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def favorite(self, request, pk=None):
        """Toggle favorite status for a track"""
        try:
            track = self.get_object()
            
            # Update or create user preference
            preference, created = UserMusicPreference.objects.get_or_create(
                user=request.user,
                track=track,
                defaults={'is_favorite': True}
            )
            
            preference.is_favorite = not preference.is_favorite
            preference.save()
            
            action = 'added to' if preference.is_favorite else 'removed from'
            logger.info(f"Track {action} favorites: {track.title} by user {request.user.email}")
            
            return Response({
                'status': 'success',
                'message': f'Track {action} favorites',
                'data': {
                    'track': MusicTrackSerializer(track).data,
                    'is_favorite': preference.is_favorite
                }
            })
            
        except Exception as e:
            logger.error(f"Error toggling favorite: {e}")
            return Response({
                'status': 'error',
                'error': 'Error toggling favorite',
                'code': 'FAVORITE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MusicPlaylistViewSet(viewsets.ModelViewSet):
    """ViewSet for music playlists"""
    serializer_class = MusicPlaylistSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_public', 'is_featured', 'mood']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return MusicPlaylist.objects.none()
        return MusicPlaylist.objects.filter(
            Q(user=self.request.user) | Q(is_public=True)
        )
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MusicPlaylistCreateSerializer
        return MusicPlaylistSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        logger.info(f"Playlist created: {serializer.instance.name} by user {self.request.user.email}")
    
    @action(detail=True, methods=['post'])
    def add_track(self, request, pk=None):
        """Add a track to playlist"""
        try:
            playlist = self.get_object()
            
            # Check if user owns the playlist
            if playlist.user != request.user:
                return Response({
                    'status': 'error',
                    'error': 'You can only modify your own playlists',
                    'code': 'PERMISSION_ERROR'
                }, status=status.HTTP_403_FORBIDDEN)
            
            serializer = PlaylistAddTrackSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            track = MusicTrack.objects.get(id=serializer.validated_data['track_id'])
            position = serializer.validated_data.get('position')
            
            # If no position specified, add to end
            if not position:
                position = playlist.tracks.count() + 1
            
            # Create playlist track entry
            playlist_track, created = PlaylistTrack.objects.get_or_create(
                playlist=playlist,
                track=track,
                defaults={'position': position}
            )
            
            if not created:
                return Response({
                    'status': 'error',
                    'error': 'Track already in playlist',
                    'code': 'DUPLICATE_ERROR'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            logger.info(f"Track added to playlist: {track.title} to {playlist.name}")
            
            return Response({
                'status': 'success',
                'message': 'Track added to playlist',
                'data': {
                    'playlist': MusicPlaylistSerializer(playlist).data,
                    'track': MusicTrackSerializer(track).data
                }
            })
            
        except ValidationError as e:
            logger.error(f"Validation error adding track to playlist: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error adding track to playlist: {e}")
            return Response({
                'status': 'error',
                'error': 'Error adding track to playlist',
                'code': 'ADD_TRACK_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def remove_track(self, request, pk=None):
        """Remove a track from playlist"""
        try:
            playlist = self.get_object()
            
            # Check if user owns the playlist
            if playlist.user != request.user:
                return Response({
                    'status': 'error',
                    'error': 'You can only modify your own playlists',
                    'code': 'PERMISSION_ERROR'
                }, status=status.HTTP_403_FORBIDDEN)
            
            serializer = PlaylistRemoveTrackSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            track = MusicTrack.objects.get(id=serializer.validated_data['track_id'])
            
            # Remove track from playlist
            playlist_track = PlaylistTrack.objects.filter(
                playlist=playlist,
                track=track
            ).first()
            
            if not playlist_track:
                return Response({
                    'status': 'error',
                    'error': 'Track not in playlist',
                    'code': 'NOT_FOUND_ERROR'
                }, status=status.HTTP_404_NOT_FOUND)
            
            playlist_track.delete()
            
            logger.info(f"Track removed from playlist: {track.title} from {playlist.name}")
            
            return Response({
                'status': 'success',
                'message': 'Track removed from playlist',
                'data': {
                    'playlist': MusicPlaylistSerializer(playlist).data
                }
            })
            
        except ValidationError as e:
            logger.error(f"Validation error removing track from playlist: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error removing track from playlist: {e}")
            return Response({
                'status': 'error',
                'error': 'Error removing track from playlist',
                'code': 'REMOVE_TRACK_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MusicRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for music recommendations"""
    serializer_class = MusicRecommendationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['mood', 'is_played']
    ordering_fields = ['confidence_score', 'created_at']
    ordering = ['-confidence_score']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return MusicRecommendation.objects.none()
        return MusicRecommendation.objects.filter(user=self.request.user)


class MusicSearchView(generics.GenericAPIView):
    """Search music tracks"""
    serializer_class = MusicTrackSerializer
    permission_classes = [AllowAny]
    
    def get(self, request):
        try:
            serializer = MusicSearchSerializer(data=request.query_params)
            serializer.is_valid(raise_exception=True)
            
            queryset = MusicTrack.objects.filter(is_active=True)
            
            # Apply search filters
            query = serializer.validated_data.get('query')
            genre = serializer.validated_data.get('genre')
            mood = serializer.validated_data.get('mood')
            artist = serializer.validated_data.get('artist')
            limit = serializer.validated_data.get('limit', 20)
            
            if query:
                queryset = queryset.filter(
                    Q(title__icontains=query) |
                    Q(artist__icontains=query) |
                    Q(album__icontains=query)
                )
            
            if genre:
                queryset = queryset.filter(genre__name__icontains=genre)
            
            if mood:
                queryset = queryset.filter(mood_tags__mood_type=mood)
            
            if artist:
                queryset = queryset.filter(artist__icontains=artist)
            
            # Apply limit and ordering
            tracks = queryset.order_by('title')[:limit]
            
            return Response({
                'status': 'success',
                'data': {
                    'tracks': MusicTrackSerializer(tracks, many=True).data,
                    'total_found': tracks.count(),
                    'search_params': serializer.validated_data
                }
            })
            
        except ValidationError as e:
            logger.error(f"Validation error searching music: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error searching music: {e}")
            return Response({
                'status': 'error',
                'error': 'Error searching music',
                'code': 'SEARCH_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MusicGenreView(generics.GenericAPIView):
    """Get all music genres"""
    serializer_class = MusicGenreSerializer
    permission_classes = [AllowAny]
    
    def get(self, request):
        try:
            genres = MusicGenre.objects.filter(is_active=True).order_by('name')
            
            return Response({
                'status': 'success',
                'data': {
                    'genres': MusicGenreSerializer(genres, many=True).data,
                    'total_genres': genres.count()
                }
            })
            
        except Exception as e:
            logger.error(f"Error retrieving music genres: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving music genres',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MusicFavoritesView(generics.GenericAPIView):
    """Get user's favorite tracks"""
    serializer_class = MusicTrackSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            favorites = UserMusicPreference.objects.filter(
                user=request.user,
                is_favorite=True
            ).select_related('track', 'track__genre').order_by('-updated_at')
            
            return Response({
                'status': 'success',
                'data': {
                    'favorites': UserMusicPreferenceSerializer(favorites, many=True).data,
                    'total_favorites': favorites.count()
                }
            })
            
        except Exception as e:
            logger.error(f"Error retrieving favorites: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving favorites',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MusicRecentView(generics.GenericAPIView):
    """Get user's recently played tracks"""
    serializer_class = MusicTrackSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            recent_tracks = UserMusicPreference.objects.filter(
                user=request.user,
                last_played__isnull=False
            ).select_related('track', 'track__genre').order_by('-last_played')[:20]
            
            return Response({
                'status': 'success',
                'data': {
                    'recent_tracks': UserMusicPreferenceSerializer(recent_tracks, many=True).data,
                    'total_recent': recent_tracks.count()
                }
            })
            
        except Exception as e:
            logger.error(f"Error retrieving recent tracks: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving recent tracks',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
