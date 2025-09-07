import os
import pytest
from unittest.mock import patch, MagicMock
from django.conf import settings
from app.services.subtitle_service import SubtitleService
from app.utils.subtitle_utils import vtt_to_srt


@pytest.fixture
def subtitle_service():
    with patch('app.services.subtitle_service.openai') as mock_openai:
        # Mock the OpenAI client
        mock_client = MagicMock()
        mock_openai.OpenAI.return_value = mock_client
        
        # Create a mock response for the audio.transcriptions.create method
        mock_transcription = MagicMock()
        mock_transcription.text = "This is a test transcription."
        mock_client.audio.transcriptions.create.return_value = mock_transcription
        
        service = SubtitleService()
        yield service


@pytest.fixture
def mock_audio_file():
    # Create a temporary file path for testing
    return "/tmp/test_audio.mp3"


@pytest.fixture
def mock_vtt_content():
    return """WEBVTT

00:00:00.000 --> 00:00:05.000
This is a test subtitle.

00:00:05.000 --> 00:00:10.000
It has multiple lines.
"""


@pytest.fixture
def mock_srt_content():
    return """1
00:00:00,000 --> 00:00:05,000
This is a test subtitle.

2
00:00:05,000 --> 00:00:10,000
It has multiple lines.
"""


def test_init_openai_client(subtitle_service):
    """Test that the OpenAI client is initialized correctly."""
    assert subtitle_service.client is not None


@patch('app.services.subtitle_service.open')
@patch('app.services.subtitle_service.os.path.exists')
@patch('app.services.subtitle_service.os.makedirs')
@patch('app.services.subtitle_service.SubtitleService._convert_vtt_to_srt')
def test_generate_subtitles(mock_convert, mock_makedirs, mock_exists, mock_open, subtitle_service, mock_audio_file):
    """Test the generate_subtitles method."""
    # Setup
    mock_exists.return_value = False
    mock_file = MagicMock()
    mock_open.return_value.__enter__.return_value = mock_file
    mock_convert.return_value = "/tmp/test_subtitle.srt"
    
    # Call the method
    vtt_path, srt_path = subtitle_service.generate_subtitles(mock_audio_file, "en")
    
    # Assertions
    assert vtt_path.endswith(".vtt")
    assert srt_path.endswith(".srt")
    assert subtitle_service.client.audio.transcriptions.create.called
    mock_makedirs.assert_called_once()
    mock_file.write.assert_called_once()


def test_convert_vtt_to_srt(subtitle_service, mock_vtt_content, mock_srt_content):
    """Test the _convert_vtt_to_srt method."""
    # Setup
    vtt_path = "/tmp/test_subtitle.vtt"
    expected_srt_path = "/tmp/test_subtitle.srt"
    
    # Mock file operations
    with patch('app.services.subtitle_service.open', create=True) as mock_open:
        mock_file_vtt = MagicMock()
        mock_file_srt = MagicMock()
        mock_open.side_effect = [mock_file_vtt, mock_file_srt]
        mock_file_vtt.__enter__.return_value.read.return_value = mock_vtt_content
        
        # Call the method
        srt_path = subtitle_service._convert_vtt_to_srt(vtt_path)
        
        # Assertions
        assert srt_path == expected_srt_path
        mock_file_srt.__enter__.return_value.write.assert_called_once()


def test_vtt_to_srt_conversion(mock_vtt_content, mock_srt_content):
    """Test the vtt_to_srt utility function."""
    # Call the function
    result = vtt_to_srt(mock_vtt_content)
    
    # Clean up whitespace for comparison
    result = result.strip()
    expected = mock_srt_content.strip()
    
    # Assertions
    assert result == expected