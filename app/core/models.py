"""Core models for the video subtitle generator project."""

import os
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    """Abstract base model that provides created and modified timestamps."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Video(TimeStampedModel):
    """Model for storing video information.
    
    This model stores information about uploaded videos, including
    metadata and processing status.
    """
    STATUS_CHOICES = (
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
    )
    
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    vimeo_id = models.CharField(max_length=50, unique=True)
    vimeo_url = models.URLField()
    duration = models.FloatField(null=True, blank=True)  # Duration in seconds
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    
    def __str__(self):
        return self.title or f"Video {self.vimeo_id}"
    
    @property
    def has_subtitles(self):
        """Check if the video has any subtitles."""
        return self.subtitles.exists()
    
    @property
    def has_summary(self):
        """Check if the video has a summary."""
        return hasattr(self, 'summary') and self.summary is not None


class Subtitle(TimeStampedModel):
    """Model for storing subtitle information.
    
    This model stores information about generated subtitles for videos,
    including the language and file paths.
    """
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='subtitles')
    language_code = models.CharField(max_length=10, choices=[(k, v) for k, v in settings.SUPPORTED_LANGUAGES.items()])
    vtt_file = models.FileField(upload_to='subtitles/vtt/', blank=True, null=True)
    srt_file = models.FileField(upload_to='subtitles/srt/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=Video.STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    
    class Meta:
        unique_together = ('video', 'language_code')
    
    def __str__(self):
        return f"{self.video} - {self.get_language_code_display()}"
    
    @property
    def vtt_file_url(self):
        """Get the URL for the VTT file."""
        if self.vtt_file:
            return self.vtt_file.url
        return None
    
    @property
    def srt_file_url(self):
        """Get the URL for the SRT file."""
        if self.srt_file:
            return self.srt_file.url
        return None


class AudioFile(TimeStampedModel):
    """Model for storing audio information.
    
    This model stores information about extracted audio files from videos.
    """
    video = models.OneToOneField(Video, on_delete=models.CASCADE, related_name='audio')
    file = models.FileField(upload_to='audio/')
    status = models.CharField(max_length=20, choices=Video.STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    
    def __str__(self):
        return f"Audio for {self.video}"


class TextToSpeech(TimeStampedModel):
    """Model for storing text-to-speech information.
    
    This model stores information about generated text-to-speech audio files
    from subtitles.
    """
    subtitle = models.OneToOneField(Subtitle, on_delete=models.CASCADE, related_name='tts')
    audio_file = models.FileField(upload_to='tts/')
    status = models.CharField(max_length=20, choices=Video.STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    
    def __str__(self):
        return f"TTS for {self.subtitle}"


class VideoSummary(TimeStampedModel):
    """Model for storing video summary information.
    
    This model stores information about generated summaries for videos.
    """
    video = models.OneToOneField(Video, on_delete=models.CASCADE, related_name='summary')
    title = models.CharField(max_length=255)
    summary = models.TextField()
    status = models.CharField(max_length=20, choices=Video.STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    
    def __str__(self):
        return f"Summary for {self.video}"