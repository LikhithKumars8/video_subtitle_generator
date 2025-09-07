import pytest
from django.db import models
from django.utils import timezone
from app.core.models import TimeStampedModel, Video, Subtitle, AudioFile, TextToSpeech, VideoSummary


class TestTimeStampedModel:
    
    def test_fields(self):
        """Test that TimeStampedModel has the expected fields."""
        # Check created_at field
        created_at_field = TimeStampedModel._meta.get_field('created_at')
        assert isinstance(created_at_field, models.DateTimeField)
        assert created_at_field.auto_now_add is True
        
        # Check updated_at field
        updated_at_field = TimeStampedModel._meta.get_field('updated_at')
        assert isinstance(updated_at_field, models.DateTimeField)
        assert updated_at_field.auto_now is True
        
        # Check Meta class
        assert TimeStampedModel._meta.abstract is True


@pytest.mark.django_db
class TestVideo:
    
    def test_create_video(self):
        """Test creating a Video instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789",
            status="pending",
            duration=60,
            file_path="/tmp/test_video.mp4"
        )
        
        assert video.id is not None
        assert video.title == "Test Video"
        assert video.vimeo_id == "123456789"
        assert video.vimeo_url == "https://vimeo.com/123456789"
        assert video.status == "pending"
        assert video.duration == 60
        assert video.file_path == "/tmp/test_video.mp4"
        assert video.created_at is not None
        assert video.updated_at is not None
    
    def test_video_str(self):
        """Test the string representation of a Video instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        assert str(video) == "Test Video"


@pytest.mark.django_db
class TestSubtitle:
    
    def test_create_subtitle(self):
        """Test creating a Subtitle instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        subtitle = Subtitle.objects.create(
            video=video,
            language_code="en",
            vtt_file_path="/tmp/test_subtitle.vtt",
            srt_file_path="/tmp/test_subtitle.srt",
            status="completed"
        )
        
        assert subtitle.id is not None
        assert subtitle.video == video
        assert subtitle.language_code == "en"
        assert subtitle.vtt_file_path == "/tmp/test_subtitle.vtt"
        assert subtitle.srt_file_path == "/tmp/test_subtitle.srt"
        assert subtitle.status == "completed"
        assert subtitle.created_at is not None
        assert subtitle.updated_at is not None
    
    def test_subtitle_str(self):
        """Test the string representation of a Subtitle instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        subtitle = Subtitle.objects.create(
            video=video,
            language_code="en"
        )
        
        assert str(subtitle) == "Test Video - en"


@pytest.mark.django_db
class TestAudioFile:
    
    def test_create_audio_file(self):
        """Test creating an AudioFile instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        audio_file = AudioFile.objects.create(
            video=video,
            file_path="/tmp/test_audio.mp3",
            duration=60
        )
        
        assert audio_file.id is not None
        assert audio_file.video == video
        assert audio_file.file_path == "/tmp/test_audio.mp3"
        assert audio_file.duration == 60
        assert audio_file.created_at is not None
        assert audio_file.updated_at is not None
    
    def test_audio_file_str(self):
        """Test the string representation of an AudioFile instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        audio_file = AudioFile.objects.create(
            video=video,
            file_path="/tmp/test_audio.mp3"
        )
        
        assert str(audio_file) == "Audio for Test Video"


@pytest.mark.django_db
class TestTextToSpeech:
    
    def test_create_tts(self):
        """Test creating a TextToSpeech instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        subtitle = Subtitle.objects.create(
            video=video,
            language_code="en"
        )
        
        tts = TextToSpeech.objects.create(
            subtitle=subtitle,
            file_path="/tmp/test_tts.mp3",
            status="completed"
        )
        
        assert tts.id is not None
        assert tts.subtitle == subtitle
        assert tts.file_path == "/tmp/test_tts.mp3"
        assert tts.status == "completed"
        assert tts.created_at is not None
        assert tts.updated_at is not None
    
    def test_tts_str(self):
        """Test the string representation of a TextToSpeech instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        subtitle = Subtitle.objects.create(
            video=video,
            language_code="en"
        )
        
        tts = TextToSpeech.objects.create(
            subtitle=subtitle,
            file_path="/tmp/test_tts.mp3"
        )
        
        assert str(tts) == "TTS for Test Video - en"


@pytest.mark.django_db
class TestVideoSummary:
    
    def test_create_summary(self):
        """Test creating a VideoSummary instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        summary = VideoSummary.objects.create(
            video=video,
            title="Test Title",
            summary="This is a test summary.",
            status="completed"
        )
        
        assert summary.id is not None
        assert summary.video == video
        assert summary.title == "Test Title"
        assert summary.summary == "This is a test summary."
        assert summary.status == "completed"
        assert summary.created_at is not None
        assert summary.updated_at is not None
    
    def test_summary_str(self):
        """Test the string representation of a VideoSummary instance."""
        video = Video.objects.create(
            title="Test Video",
            vimeo_id="123456789",
            vimeo_url="https://vimeo.com/123456789"
        )
        
        summary = VideoSummary.objects.create(
            video=video,
            title="Test Title"
        )
        
        assert str(summary) == "Summary for Test Video"