import pytest
from unittest.mock import patch, MagicMock
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from app.core.models import Video, Subtitle, AudioFile, TextToSpeech, VideoSummary


@pytest.fixture
def api_client():
    return APIClient()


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


@pytest.mark.django_db
class TestVideoViews:
    
    @patch('app.api.views.Video.objects.all')
    def test_video_list(self, mock_videos, api_client, mock_video):
        # Setup
        mock_videos.return_value = [mock_video]
        url = reverse('video-list')
        
        # Execute
        response = api_client.get(url)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['data']) == 1
        assert response.data['data'][0]['title'] == "Test Video"
    
    @patch('app.api.views.Video.objects.create')
    @patch('app.api.views.process_video_task.delay')
    def test_video_create(self, mock_task, mock_create, api_client, mock_video):
        # Setup
        mock_create.return_value = mock_video
        url = reverse('video-list')
        data = {
            'vimeo_id': '123456789',
            'vimeo_url': 'https://vimeo.com/123456789'
        }
        
        # Execute
        response = api_client.post(url, data, format='json')
        
        # Assert
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['data']['vimeo_id'] == '123456789'
        mock_task.assert_called_once_with(mock_video.id)
    
    @patch('app.api.views.Video.objects.get')
    def test_video_detail(self, mock_get, api_client, mock_video):
        # Setup
        mock_get.return_value = mock_video
        url = reverse('video-detail', args=[1])
        
        # Execute
        response = api_client.get(url)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        assert response.data['data']['title'] == "Test Video"


@pytest.mark.django_db
class TestSubtitleViews:
    
    @patch('app.api.views.Video.objects.get')
    def test_subtitle_list(self, mock_get, api_client, mock_video, mock_subtitle):
        # Setup
        mock_video.subtitles.all.return_value = [mock_subtitle]
        mock_get.return_value = mock_video
        url = reverse('subtitle-list', args=[1])
        
        # Execute
        response = api_client.get(url)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['data']) == 1
        assert response.data['data'][0]['language_code'] == "en"
    
    @patch('app.api.views.Video.objects.get')
    @patch('app.api.views.Subtitle.objects.create')
    @patch('app.api.views.AudioFile.objects.filter')
    @patch('app.api.views.generate_subtitles_task.delay')
    def test_subtitle_create(self, mock_task, mock_audio_filter, mock_create, mock_get, 
                             api_client, mock_video, mock_subtitle, mock_audio_file):
        # Setup
        mock_get.return_value = mock_video
        mock_create.return_value = mock_subtitle
        mock_audio_filter.return_value.first.return_value = mock_audio_file
        url = reverse('subtitle-list', args=[1])
        data = {
            'language_code': 'en'
        }
        
        # Execute
        response = api_client.post(url, data, format='json')
        
        # Assert
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['data']['language_code'] == "en"
        mock_task.assert_called_once_with(mock_subtitle.id, mock_audio_file.file_path, 'en')
    
    @patch('app.api.views.Subtitle.objects.get')
    def test_subtitle_detail(self, mock_get, api_client, mock_subtitle):
        # Setup
        mock_get.return_value = mock_subtitle
        url = reverse('subtitle-detail', args=[1])
        
        # Execute
        response = api_client.get(url)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        assert response.data['data']['language_code'] == "en"


@pytest.mark.django_db
class TestTextToSpeechViews:
    
    @patch('app.api.views.Subtitle.objects.get')
    @patch('app.api.views.TextToSpeech.objects.create')
    @patch('app.api.views.generate_tts_task.delay')
    def test_tts_create(self, mock_task, mock_create, mock_get, 
                        api_client, mock_subtitle, mock_tts):
        # Setup
        mock_get.return_value = mock_subtitle
        mock_create.return_value = mock_tts
        url = reverse('tts-create', args=[1])
        
        # Execute
        response = api_client.post(url, {}, format='json')
        
        # Assert
        assert response.status_code == status.HTTP_201_CREATED
        mock_task.assert_called_once_with(mock_tts.id, mock_subtitle.srt_file_path)
    
    @patch('app.api.views.TextToSpeech.objects.get')
    def test_tts_detail(self, mock_get, api_client, mock_tts):
        # Setup
        mock_get.return_value = mock_tts
        url = reverse('tts-detail', args=[1])
        
        # Execute
        response = api_client.get(url)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        assert response.data['data']['status'] == "completed"


@pytest.mark.django_db
class TestVideoSummaryViews:
    
    @patch('app.api.views.Video.objects.get')
    @patch('app.api.views.Subtitle.objects.filter')
    @patch('app.api.views.VideoSummary.objects.create')
    @patch('app.api.views.generate_summary_task.delay')
    def test_summary_create(self, mock_task, mock_create, mock_subtitle_filter, mock_get, 
                           api_client, mock_video, mock_subtitle, mock_summary):
        # Setup
        mock_get.return_value = mock_video
        mock_subtitle_filter.return_value.filter.return_value.first.return_value = mock_subtitle
        mock_create.return_value = mock_summary
        url = reverse('summary-create', args=[1])
        
        # Execute
        response = api_client.post(url, {}, format='json')
        
        # Assert
        assert response.status_code == status.HTTP_201_CREATED
        mock_task.assert_called_once_with(mock_summary.id, mock_subtitle.srt_file_path)
    
    @patch('app.api.views.VideoSummary.objects.get')
    def test_summary_detail(self, mock_get, api_client, mock_summary):
        # Setup
        mock_get.return_value = mock_summary
        url = reverse('summary-detail', args=[1])
        
        # Execute
        response = api_client.get(url)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        assert response.data['data']['title'] == "Test Title"
        assert response.data['data']['summary'] == "This is a test summary."