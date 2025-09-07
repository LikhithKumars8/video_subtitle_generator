"""Service for generating subtitles using OpenAI's Whisper model."""

import os
import tempfile
from typing import Dict, List, Optional, Tuple

from openai import OpenAI
from django.conf import settings


class SubtitleService:
    """Service for generating subtitles using OpenAI's Whisper model.
    
    This service provides methods for generating subtitles from audio files
    using OpenAI's Whisper model and converting between subtitle formats.
    """
    
    def __init__(self):
        """Initialize the OpenAI client."""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    def generate_subtitles(self, audio_path: str, language: str = None) -> Tuple[str, str]:
        """Generate subtitles from an audio file using Whisper.
        
        Args:
            audio_path: Path to the audio file.
            language: Language code for the audio (optional).
            
        Returns:
            A tuple containing the paths to the VTT and SRT subtitle files.
            
        Raises:
            Exception: If there is an error generating the subtitles.
        """
        try:
            # Open the audio file
            with open(audio_path, 'rb') as audio_file:
                # Call the Whisper API to transcribe the audio
                response = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    response_format="vtt",
                    language=language
                )
            
            # Create a temporary file for the VTT subtitles
            fd_vtt, temp_vtt_path = tempfile.mkstemp(suffix='.vtt')
            os.close(fd_vtt)
            
            # Write the VTT subtitles to the temporary file
            with open(temp_vtt_path, 'w', encoding='utf-8') as f:
                f.write(response)
            
            # Convert VTT to SRT
            temp_srt_path = self.convert_vtt_to_srt(temp_vtt_path)
            
            return temp_vtt_path, temp_srt_path
        except Exception as e:
            raise Exception(f"Error generating subtitles: {str(e)}")
    
    def convert_vtt_to_srt(self, vtt_path: str) -> str:
        """Convert VTT subtitles to SRT format.
        
        Args:
            vtt_path: Path to the VTT subtitle file.
            
        Returns:
            Path to the SRT subtitle file.
            
        Raises:
            Exception: If there is an error converting the subtitles.
        """
        try:
            # Create a temporary file for the SRT subtitles
            fd_srt, temp_srt_path = tempfile.mkstemp(suffix='.srt')
            os.close(fd_srt)
            
            # Read the VTT file
            with open(vtt_path, 'r', encoding='utf-8') as vtt_file:
                vtt_content = vtt_file.read()
            
            # Parse the VTT content and convert to SRT
            srt_content = self._parse_vtt_to_srt(vtt_content)
            
            # Write the SRT content to the temporary file
            with open(temp_srt_path, 'w', encoding='utf-8') as srt_file:
                srt_file.write(srt_content)
            
            return temp_srt_path
        except Exception as e:
            raise Exception(f"Error converting VTT to SRT: {str(e)}")
    
    def _parse_vtt_to_srt(self, vtt_content: str) -> str:
        """Parse VTT content and convert to SRT format.
        
        Args:
            vtt_content: VTT subtitle content.
            
        Returns:
            SRT subtitle content.
        """
        # Split the VTT content into lines
        lines = vtt_content.strip().split('\n')
        
        # Remove the WEBVTT header and any metadata
        while lines and not lines[0].strip().replace('-->', '').isdigit() and '-->' not in lines[0]:
            lines.pop(0)
        
        srt_lines = []
        subtitle_index = 1
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Skip empty lines
            if not line:
                i += 1
                continue
            
            # Check if the line contains a timestamp
            if '-->' in line:
                # Add the subtitle index
                srt_lines.append(str(subtitle_index))
                subtitle_index += 1
                
                # Convert the timestamp format from VTT to SRT
                # VTT: 00:00:00.000 --> 00:00:05.000
                # SRT: 00:00:00,000 --> 00:00:05,000
                timestamp = line.replace('.', ',').replace(' align:start position:0%', '')
                srt_lines.append(timestamp)
                
                # Add the subtitle text
                i += 1
                while i < len(lines) and lines[i].strip() and '-->' not in lines[i]:
                    srt_lines.append(lines[i].strip())
                    i += 1
                
                # Add an empty line between subtitles
                srt_lines.append('')
            else:
                i += 1
        
        return '\n'.join(srt_lines)