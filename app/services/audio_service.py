"""Service for extracting audio from videos."""

import os
import tempfile
from typing import Optional

from pydub import AudioSegment


class AudioService:
    """Service for extracting audio from videos.
    
    This service provides methods for extracting audio from videos
    and saving it to a file.
    """
    
    @staticmethod
    def extract_audio(video_path: str, output_format: str = 'mp3') -> str:
        """Extract audio from a video file.
        
        Args:
            video_path: Path to the video file.
            output_format: Format of the output audio file (default: mp3).
            
        Returns:
            Path to the extracted audio file.
            
        Raises:
            Exception: If there is an error extracting the audio.
        """
        try:
            # Create a temporary file for the audio
            fd, temp_audio_path = tempfile.mkstemp(suffix=f'.{output_format}')
            os.close(fd)
            
            # Extract audio using pydub
            video = AudioSegment.from_file(video_path)
            video.export(temp_audio_path, format=output_format)
            
            return temp_audio_path
        except Exception as e:
            raise Exception(f"Error extracting audio: {str(e)}")
    
    @staticmethod
    def get_audio_duration(audio_path: str) -> float:
        """Get the duration of an audio file in seconds.
        
        Args:
            audio_path: Path to the audio file.
            
        Returns:
            Duration of the audio file in seconds.
            
        Raises:
            Exception: If there is an error getting the audio duration.
        """
        try:
            audio = AudioSegment.from_file(audio_path)
            return len(audio) / 1000.0  # Convert milliseconds to seconds
        except Exception as e:
            raise Exception(f"Error getting audio duration: {str(e)}")