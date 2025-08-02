from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from mood.models import Mood

class MusicGenre(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="Music genre name")
    description = models.TextField(blank=True, help_text="Description of the genre")
    mood_associations = models.ManyToManyField(Mood, blank=True, related_name='music_genres')
    is_active = models.BooleanField(default=True, help_text="Whether this genre is active")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class MusicTrack(models.Model):
    title = models.CharField(max_length=200, help_text="Track title")
    artist = models.CharField(max_length=200, help_text="Artist name")
    album = models.CharField(max_length=200, blank=True, help_text="Album name")
    genre = models.ForeignKey(MusicGenre, on_delete=models.SET_NULL, null=True, blank=True, related_name='tracks')
    duration = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        default=180,
        help_text="Duration in seconds"
    )
    external_url = models.URLField(blank=True, null=True, help_text="External link (Spotify, YouTube, etc.)")
    mood_tags = models.ManyToManyField(Mood, blank=True, related_name='music_tracks')
    is_active = models.BooleanField(default=True, help_text="Whether this track is active")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title', 'artist']
        indexes = [
            models.Index(fields=['title', 'artist']),
            models.Index(fields=['genre']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.title} - {self.artist}"

    @property
    def duration_formatted(self):
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes}:{seconds:02d}"

class UserMusicPreference(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='music_preferences')
    track = models.ForeignKey(MusicTrack, on_delete=models.CASCADE, related_name='user_preferences')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, 
        blank=True,
        help_text="User rating (1-5 stars)"
    )
    play_count = models.PositiveIntegerField(default=0, help_text="Number of times played")
    is_favorite = models.BooleanField(default=False, help_text="Whether this track is a favorite")
    last_played = models.DateTimeField(null=True, blank=True, help_text="Last time this track was played")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'track']
        ordering = ['-last_played', '-play_count']

    def __str__(self):
        return f"{self.user.username} - {self.track.title} ({self.rating}★)"

class MusicPlaylist(models.Model):
    name = models.CharField(max_length=200, help_text="Playlist name")
    description = models.TextField(blank=True, help_text="Playlist description")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='playlists')
    mood = models.ForeignKey(Mood, on_delete=models.SET_NULL, null=True, blank=True, related_name='playlists')
    is_public = models.BooleanField(default=False, help_text="Whether this playlist is public")
    is_featured = models.BooleanField(default=False, help_text="Whether this playlist is featured")
    tracks = models.ManyToManyField(MusicTrack, through='PlaylistTrack', related_name='playlists')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_public']),
            models.Index(fields=['mood']),
            models.Index(fields=['is_featured']),
        ]

    def __str__(self):
        return f"{self.name} by {self.user.username}"

    @property
    def total_duration(self):
        return sum(track.duration for track in self.tracks.all())

    @property
    def track_count(self):
        return self.tracks.count()

class PlaylistTrack(models.Model):
    playlist = models.ForeignKey(MusicPlaylist, on_delete=models.CASCADE, related_name='playlist_tracks')
    track = models.ForeignKey(MusicTrack, on_delete=models.CASCADE, related_name='playlist_entries')
    position = models.PositiveIntegerField(help_text="Position in playlist")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['playlist', 'track']
        ordering = ['playlist', 'position']

    def __str__(self):
        return f"{self.playlist.name} - {self.track.title} (pos {self.position})"

class MusicRecommendation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='music_recommendations')
    track = models.ForeignKey(MusicTrack, on_delete=models.CASCADE, related_name='recommendations')
    mood = models.ForeignKey(Mood, on_delete=models.SET_NULL, null=True, blank=True, related_name='music_recommendations')
    confidence_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Confidence score for this recommendation (0-1)"
    )
    reason = models.TextField(help_text="Reason for this recommendation")
    is_played = models.BooleanField(default=False, help_text="Whether the user played this recommendation")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-confidence_score']
        unique_together = ['user', 'track']

    def __str__(self):
        return f"{self.user.username} - {self.track.title} ({self.confidence_score})"
