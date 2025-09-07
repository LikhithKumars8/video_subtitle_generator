"""Serializers for the API app."""

from rest_framework import serializers
from app.core.models import Video, Subtitle, AudioFile, TextToSpeech, VideoSummary
from django.conf import settings


class SubtitleSerializer(serializers.ModelSerializer):
    """Serializer for the Subtitle model."""
    language_name = serializers.SerializerMethodField()
    vtt_file_url = serializers.SerializerMethodField()
    srt_file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Subtitle
        fields = ['id', 'video', 'language_code', 'language_name', 'vtt_file', 'srt_file',
                  'vtt_file_url', 'srt_file_url', 'status', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['vtt_file', 'srt_file', 'status', 'error_message', 'created_at', 'updated_at']
    
    def get_language_name(self, obj):
        """Get the language name from the language code."""
        return settings.SUPPORTED_LANGUAGES.get(obj.language_code, obj.language_code)
    
    def get_vtt_file_url(self, obj):
        """Get the URL for the VTT file."""
        return obj.vtt_file_url
    
    def get_srt_file_url(self, obj):
        """Get the URL for the SRT file."""
        return obj.srt_file_url


class AudioFileSerializer(serializers.ModelSerializer):
    """Serializer for the AudioFile model."""
    class Meta:
        model = AudioFile
        fields = ['id', 'video', 'file', 'status', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['file', 'status', 'error_message', 'created_at', 'updated_at']


class TextToSpeechSerializer(serializers.ModelSerializer):
    """Serializer for the TextToSpeech model."""
    class Meta:
        model = TextToSpeech
        fields = ['id', 'subtitle', 'audio_file', 'status', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['audio_file', 'status', 'error_message', 'created_at', 'updated_at']


class VideoSummarySerializer(serializers.ModelSerializer):
    """Serializer for the VideoSummary model."""
    class Meta:
        model = VideoSummary
        fields = ['id', 'video', 'title', 'summary', 'status', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['title', 'summary', 'status', 'error_message', 'created_at', 'updated_at']


class VideoSerializer(serializers.ModelSerializer):
    """Serializer for the Video model."""
    subtitles = SubtitleSerializer(many=True, read_only=True)
    summary = VideoSummarySerializer(read_only=True)
    
    class Meta:
        model = Video
        fields = ['id', 'title', 'description', 'vimeo_id', 'vimeo_url', 'duration',
                  'status', 'error_message', 'subtitles', 'summary', 'created_at', 'updated_at']
        read_only_fields = ['title', 'description', 'duration', 'status', 'error_message', 'created_at', 'updated_at']


class VideoCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a Video."""
    class Meta:
        model = Video
        fields = ['vimeo_id', 'vimeo_url']
        
    def validate(self, attrs):
        """Validate the video data."""
        # Ensure vimeo_id is provided
        if not attrs.get('vimeo_id'):
            raise serializers.ValidationError({"vimeo_id": "This field is required."})
        
        # Ensure vimeo_url is provided
        if not attrs.get('vimeo_url'):
            raise serializers.ValidationError({"vimeo_url": "This field is required."})
        
        return attrs


class SubtitleCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a Subtitle."""
    class Meta:
        model = Subtitle
        fields = ['video', 'language_code']
        
    def validate_language_code(self, value):
        """Validate the language code."""
        if value not in settings.SUPPORTED_LANGUAGES:
            raise serializers.ValidationError(
                f"Language code must be one of: {', '.join(settings.SUPPORTED_LANGUAGES.keys())}"
            )
        return value