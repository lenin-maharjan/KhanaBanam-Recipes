from django.contrib import admin
from .models import MusicGenre, MusicTrack, UserMusicPreference, MusicPlaylist, PlaylistTrack, MusicRecommendation

@admin.register(MusicGenre)
class MusicGenreAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['is_active']
    readonly_fields = ['created_at']

@admin.register(MusicTrack)
class MusicTrackAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'album', 'genre', 'duration_formatted', 'is_active', 'created_at']
    list_filter = ['genre', 'is_active', 'created_at']
    search_fields = ['title', 'artist', 'album']
    list_editable = ['is_active']
    readonly_fields = ['created_at']
    filter_horizontal = ['mood_tags']

@admin.register(UserMusicPreference)
class UserMusicPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'track', 'rating', 'play_count', 'is_favorite', 'last_played']
    list_filter = ['rating', 'is_favorite', 'created_at']
    search_fields = ['user__username', 'track__title', 'track__artist']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'

@admin.register(MusicPlaylist)
class MusicPlaylistAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'mood', 'is_public', 'is_featured', 'track_count', 'created_at']
    list_filter = ['is_public', 'is_featured', 'mood', 'created_at']
    search_fields = ['name', 'user__username', 'description']
    list_editable = ['is_public', 'is_featured']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['tracks']

@admin.register(PlaylistTrack)
class PlaylistTrackAdmin(admin.ModelAdmin):
    list_display = ['playlist', 'track', 'position', 'added_at']
    list_filter = ['playlist', 'added_at']
    search_fields = ['playlist__name', 'track__title']
    readonly_fields = ['added_at']
    ordering = ['playlist', 'position']

@admin.register(MusicRecommendation)
class MusicRecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'track', 'mood', 'confidence_score', 'is_played', 'created_at']
    list_filter = ['confidence_score', 'is_played', 'mood', 'created_at']
    search_fields = ['user__username', 'track__title', 'reason']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
