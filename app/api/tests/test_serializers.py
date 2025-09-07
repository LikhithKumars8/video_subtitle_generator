import pytest
from unittest.mock import patch, MagicMock
from django.conf import settings
from app.api.serializers import (
    SubtitleSerializer, AudioFileSerializer, TextToSpeechSerializer,
    VideoSummarySerializer, VideoSerializer, VideoCreateSerializer,
    SubtitleCreateSerializer
)
from app.core.models import Video, Subtitle, AudioFile, TextToSpeech, VideoSummary


@pytest.fixture
def mock_video():
    video = MagicMock(spec=Video)
    video.id = 1
    video.title = "Test Video"
    video.vimeo_id = "123456789"
    video.vimeo_url = "https://vimeo.com/123456789"
    video.status = "completed"
    video.duration = 60
    video.file_path = "/tmp/test_video.mp4"
    video.subtitles = MagicMock()
    video.subtitles.all.return_value = []
    video.summary = None
    return video


@pytest.fixture
def mock_subtitle():
    subtitle = MagicMock(spec=Subtitle)
    subtitle.id = 1
    subtitle.video_id = 1
    subtitle.language_code = "en"
    subtitle.vtt_file_path = "/tmp/test_subtitle.vtt"
    subtitle.srt_file_path = "/tmp/test_subtitle.srt"
    subtitle.status = "completed"
    return subtitle


@pytest.fixture
def mock_audio_file():
    audio = MagicMock(spec=AudioFile)
    audio.id = 1
    audio.video_id = 1
    audio.file_path = "/tmp/test_audio.mp3"
    audio.duration = 60
    return audio


@pytest.fixture
def mock_tts():
    tts = MagicMock(spec=TextToSpeech)
    tts.id = 1
    tts.subtitle_id = 1
    tts.file_path = "/tmp/test_tts.mp3"
    tts.status = "completed"
    return tts


@pytest.fixture
def mock_summary():
    summary = MagicMock(spec=VideoSummary)
    summary.id = 1
    summary.video_id = 1
    summary.title = "Test Title"
    summary.summary = "This is a test summary."
    summary.status = "completed"
    return summary


class TestSubtitleSerializer:
    
    def test_serialization(self, mock_subtitle):
        """Test serializing a Subtitle instance."""
        serializer = SubtitleSerializer(mock_subtitle)
        data = serializer.data
        
        assert data['id'] == 1
        assert data['language_code'] == "en"
        assert data['status'] == "completed"
        assert 'language_name' in data
        assert 'vtt_url' in data
        assert 'srt_url' in data
    
    @patch('app.api.serializers.get_language_name')
    def test_get_language_name(self, mock_get_language_name, mock_subtitle):
        """Test the get_language_name method."""
        mock_get_language_name.return_value = "English"
        
        serializer = SubtitleSerializer(mock_subtitle)
        language_name = serializer.get_language_name(mock_subtitle)
        
        assert language_name == "English"
        mock_get_language_name.assert_called_once_with("en")
    
    @patch('app.api.serializers.default_storage.url')
    def test_get_vtt_url(self, mock_url, mock_subtitle):
        """Test the get_vtt_url method."""
        mock_url.return_value = "https://example.com/test_subtitle.vtt"
        
        serializer = SubtitleSerializer(mock_subtitle)
        vtt_url = serializer.get_vtt_url(mock_subtitle)
        
        assert vtt_url == "https://example.com/test_subtitle.vtt"
        mock_url.assert_called_once_with("/tmp/test_subtitle.vtt")
    
    @patch('app.api.serializers.default_storage.url')
    def test_get_srt_url(self, mock_url, mock_subtitle):
        """Test the get_srt_url method."""
        mock_url.return_value = "https://example.com/test_subtitle.srt"
        
        serializer = SubtitleSerializer(mock_subtitle)
        srt_url = serializer.get_srt_url(mock_subtitle)
        
        assert srt_url == "https://example.com/test_subtitle.srt"
        mock_url.assert_called_once_with("/tmp/test_subtitle.srt")


class TestAudioFileSerializer:
    
    def test_serialization(self, mock_audio_file):
        """Test serializing an AudioFile instance."""
        serializer = AudioFileSerializer(mock_audio_file)
        data = serializer.data
        
        assert data['id'] == 1
        assert data['video'] == 1
        assert data['duration'] == 60


class TestTextToSpeechSerializer:
    
    def test_serialization(self, mock_tts):
        """Test serializing a TextToSpeech instance."""
        serializer = TextToSpeechSerializer(mock_tts)
        data = serializer.data
        
        assert data['id'] == 1
        assert data['subtitle'] == 1
        assert data['status'] == "completed"
        assert 'audio_url' in data
    
    @patch('app.api.serializers.default_storage.url')
    def test_get_audio_url(self, mock_url, mock_tts):
        """Test the get_audio_url method."""
        mock_url.return_value = "https://example.com/test_tts.mp3"
        
        serializer = TextToSpeechSerializer(mock_tts)
        audio_url = serializer.get_audio_url(mock_tts)
        
        assert audio_url == "https://example.com/test_tts.mp3"
        mock_url.assert_called_once_with("/tmp/test_tts.mp3")


class TestVideoSummarySerializer:
    
    def test_serialization(self, mock_summary):
        """Test serializing a VideoSummary instance."""
        serializer = VideoSummarySerializer(mock_summary)
        data = serializer.data
        
        assert data['id'] == 1
        assert data['video'] == 1
        assert data['title'] == "Test Title"
        assert data['summary'] == "This is a test summary."
        assert data['status'] == "completed"


class TestVideoSerializer:
    
    def test_serialization(self, mock_video, mock_subtitle, mock_summary):
        """Test serializing a Video instance with related objects."""
        # Setup related objects
        mock_video.subtitles.all.return_value = [mock_subtitle]
        mock_video.summary = mock_summary
        
        serializer = VideoSerializer(mock_video)
        data = serializer.data
        
        assert data['id'] == 1
        assert data['title'] == "Test Video"
        assert data['vimeo_id'] == "123456789"
        assert data['vimeo_url'] == "https://vimeo.com/123456789"
        assert data['status'] == "completed"
        assert data['duration'] == 60
        assert len(data['subtitles']) == 1
        assert data['subtitles'][0]['language_code'] == "en"
        assert data['summary']['title'] == "Test Title"


class TestVideoCreateSerializer:
    
    def test_validation_success(self):
        """Test successful validation of VideoCreateSerializer."""
        data = {
            'vimeo_id': '123456789',
            'vimeo_url': 'https://vimeo.com/123456789'
        }
        
        serializer = VideoCreateSerializer(data=data)
        assert serializer.is_valid()
    
    def test_validation_failure_missing_fields(self):
        """Test validation failure due to missing fields."""
        data = {}
        
        serializer = VideoCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'vimeo_id' in serializer.errors
        assert 'vimeo_url' in serializer.errors


class TestSubtitleCreateSerializer:
    
    def test_validation_success(self):
        """Test successful validation of SubtitleCreateSerializer."""
        # Patch settings.SUPPORTED_LANGUAGES
        with patch.dict(settings.SUPPORTED_LANGUAGES, {'en': 'English'}):
            data = {'language_code': 'en'}
            
            serializer = SubtitleCreateSerializer(data=data)
            assert serializer.is_valid()
    
    def test_validation_failure_unsupported_language(self):
        """Test validation failure due to unsupported language."""
        # Patch settings.SUPPORTED_LANGUAGES
        with patch.dict(settings.SUPPORTED_LANGUAGES, {'en': 'English'}):
            data = {'language_code': 'fr'}
            
            serializer = SubtitleCreateSerializer(data=data)
            assert not serializer.is_valid()
            assert 'language_code' in serializer.errors