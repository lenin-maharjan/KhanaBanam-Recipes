from rest_framework import serializers
from .models import MusicGenre, MusicTrack, UserMusicPreference, MusicPlaylist, PlaylistTrack, MusicRecommendation
from mood.serializers import MoodSerializer


class MusicGenreSerializer(serializers.ModelSerializer):
    track_count = serializers.SerializerMethodField()
    
    class Meta:
        model = MusicGenre
        fields = ['id', 'name', 'description', 'track_count', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_track_count(self, obj):
        return obj.tracks.count()


class MusicTrackSerializer(serializers.ModelSerializer):
    genre = MusicGenreSerializer(read_only=True)
    duration_formatted = serializers.CharField(read_only=True)
    mood_tags = MoodSerializer(many=True, read_only=True)
    
    class Meta:
        model = MusicTrack
        fields = [
            'id', 'title', 'artist', 'album', 'genre', 'duration', 'duration_formatted',
            'external_url', 'mood_tags', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate_duration(self, value):
        if value < 1:
            raise serializers.ValidationError('Duration must be at least 1 second')
        return value


class UserMusicPreferenceSerializer(serializers.ModelSerializer):
    track = MusicTrackSerializer(read_only=True)
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = UserMusicPreference
        fields = [
            'id', 'user', 'track', 'rating', 'play_count', 'is_favorite',
            'last_played', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def validate_rating(self, value):
        if value is not None and (value < 1 or value > 5):
            raise serializers.ValidationError('Rating must be between 1 and 5')
        return value


class PlaylistTrackSerializer(serializers.ModelSerializer):
    track = MusicTrackSerializer(read_only=True)
    
    class Meta:
        model = PlaylistTrack
        fields = ['id', 'track', 'position', 'added_at']
        read_only_fields = ['id', 'added_at']


class MusicPlaylistSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    mood = MoodSerializer(read_only=True)
    tracks = PlaylistTrackSerializer(source='playlist_tracks', many=True, read_only=True)
    total_duration = serializers.SerializerMethodField()
    track_count = serializers.SerializerMethodField()
    
    class Meta:
        model = MusicPlaylist
        fields = [
            'id', 'name', 'description', 'user', 'mood', 'is_public', 'is_featured',
            'tracks', 'total_duration', 'track_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def get_total_duration(self, obj):
        return obj.total_duration
    
    def get_track_count(self, obj):
        return obj.track_count


class MusicPlaylistCreateSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = MusicPlaylist
        fields = [
            'id', 'name', 'description', 'user', 'mood', 'is_public', 'is_featured'
        ]
        read_only_fields = ['id', 'user']


class MusicRecommendationSerializer(serializers.ModelSerializer):
    track = MusicTrackSerializer(read_only=True)
    mood = MoodSerializer(read_only=True)
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = MusicRecommendation
        fields = [
            'id', 'user', 'track', 'mood', 'confidence_score', 'reason',
            'is_played', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']
    
    def validate_confidence_score(self, value):
        if value < 0 or value > 1:
            raise serializers.ValidationError('Confidence score must be between 0 and 1')
        return value


class MusicSearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=200, required=False)
    genre = serializers.CharField(max_length=100, required=False)
    mood = serializers.CharField(max_length=50, required=False)
    artist = serializers.CharField(max_length=200, required=False)
    limit = serializers.IntegerField(min_value=1, max_value=50, default=20)


class MusicGenreViewSerializer(serializers.Serializer):
    genres = MusicGenreSerializer(many=True)
    total_genres = serializers.IntegerField()


class MusicFavoritesSerializer(serializers.Serializer):
    favorites = UserMusicPreferenceSerializer(many=True)
    total_favorites = serializers.IntegerField()


class MusicRecentSerializer(serializers.Serializer):
    recent_tracks = UserMusicPreferenceSerializer(many=True)
    total_recent = serializers.IntegerField()


class MusicStatisticsSerializer(serializers.Serializer):
    total_tracks = serializers.IntegerField()
    total_playlists = serializers.IntegerField()
    total_play_time = serializers.IntegerField()
    favorite_genres = serializers.ListField()
    recent_activity = serializers.ListField()
    top_tracks = MusicTrackSerializer(many=True)


class PlaylistAddTrackSerializer(serializers.Serializer):
    track_id = serializers.IntegerField()
    position = serializers.IntegerField(required=False, min_value=1)
    
    def validate_track_id(self, value):
        try:
            MusicTrack.objects.get(id=value, is_active=True)
        except MusicTrack.DoesNotExist:
            raise serializers.ValidationError('Track not found or inactive')
        return value


class PlaylistRemoveTrackSerializer(serializers.Serializer):
    track_id = serializers.IntegerField()
    
    def validate_track_id(self, value):
        try:
            MusicTrack.objects.get(id=value)
        except MusicTrack.DoesNotExist:
            raise serializers.ValidationError('Track not found')
        return value


class TrackPlaySerializer(serializers.Serializer):
    track_id = serializers.IntegerField()
    play_duration = serializers.IntegerField(required=False, min_value=1)
    
    def validate_track_id(self, value):
        try:
            MusicTrack.objects.get(id=value, is_active=True)
        except MusicTrack.DoesNotExist:
            raise serializers.ValidationError('Track not found or inactive')
        return value


class TrackRateSerializer(serializers.Serializer):
    track_id = serializers.IntegerField()
    rating = serializers.IntegerField(min_value=1, max_value=5)
    
    def validate_track_id(self, value):
        try:
            MusicTrack.objects.get(id=value, is_active=True)
        except MusicTrack.DoesNotExist:
            raise serializers.ValidationError('Track not found or inactive')
        return value
    
    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('Rating must be between 1 and 5')
        return value 