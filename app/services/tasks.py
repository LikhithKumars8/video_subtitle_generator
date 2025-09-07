"""Celery tasks for the video subtitle generator project."""

import os
import tempfile
from typing import Optional

from celery import shared_task
from django.core.files import File
from django.conf import settings

from app.core.models import Video, Subtitle, AudioFile, TextToSpeech, VideoSummary
from app.services.vimeo_service import VimeoService
from app.services.audio_service import AudioService
from app.services.subtitle_service import SubtitleService
from app.services.tts_service import TextToSpeechService
from app.services.summary_service import SummaryService


@shared_task
def process_video_task(video_id: int):
    """Process a video to extract audio and metadata.
    
    Args:
        video_id: ID of the video to process.
    """
    try:
        # Get the video from the database
        video = Video.objects.get(id=video_id)
        
        # Update the video status
        video.status = 'processing'
        video.save(update_fields=['status'])
        
        # Initialize the Vimeo service
        vimeo_service = VimeoService()
        
        # Get video metadata from Vimeo
        metadata = vimeo_service.get_video_metadata(video.vimeo_id)
        
        # Update the video with metadata
        video.title = metadata.get('title', '')
        video.description = metadata.get('description', '')
        video.duration = metadata.get('duration', 0)
        video.save(update_fields=['title', 'description', 'duration'])
        
        # Download the video from Vimeo
        video_path, _ = vimeo_service.download_video(video.vimeo_id)
        
        try:
            # Extract audio from the video
            audio_service = AudioService()
            audio_path = audio_service.extract_audio(video_path)
            
            # Create an AudioFile object
            audio_file = AudioFile.objects.create(video=video, status='completed')
            
            # Save the audio file to the database
            with open(audio_path, 'rb') as f:
                audio_file.file.save(f"video_{video.id}_audio.mp3", File(f))
            
            # Update the video status
            video.status = 'completed'
            video.save(update_fields=['status'])
            
            # Clean up temporary files
            os.unlink(video_path)
            os.unlink(audio_path)
        except Exception as e:
            # Update the video status to failed
            video.status = 'failed'
            video.error_message = str(e)
            video.save(update_fields=['status', 'error_message'])
            
            # Clean up temporary files
            if os.path.exists(video_path):
                os.unlink(video_path)
            
            # Re-raise the exception
            raise
    except Video.DoesNotExist:
        # Log the error
        print(f"Video with ID {video_id} does not exist.")
    except Exception as e:
        # Log the error
        print(f"Error processing video {video_id}: {str(e)}")
        
        # Try to update the video status if it exists
        try:
            video = Video.objects.get(id=video_id)
            video.status = 'failed'
            video.error_message = str(e)
            video.save(update_fields=['status', 'error_message'])
        except:
            pass


@shared_task
def generate_subtitles_task(subtitle_id: int):
    """Generate subtitles for a video.
    
    Args:
        subtitle_id: ID of the subtitle to generate.
    """
    try:
        # Get the subtitle from the database
        subtitle = Subtitle.objects.get(id=subtitle_id)
        
        # Update the subtitle status
        subtitle.status = 'processing'
        subtitle.save(update_fields=['status'])
        
        # Get the video and audio file
        video = subtitle.video
        audio_file = video.audio
        
        # Check if the audio file exists
        if not audio_file or not audio_file.file:
            raise Exception("Audio file not found. Please process the video first.")
        
        # Initialize the subtitle service
        subtitle_service = SubtitleService()
        
        # Generate subtitles
        vtt_path, srt_path = subtitle_service.generate_subtitles(
            audio_file.file.path,
            subtitle.language_code
        )
        
        try:
            # Save the subtitle files to the database
            with open(vtt_path, 'rb') as f:
                subtitle.vtt_file.save(
                    f"video_{video.id}_{subtitle.language_code}.vtt",
                    File(f)
                )
            
            with open(srt_path, 'rb') as f:
                subtitle.srt_file.save(
                    f"video_{video.id}_{subtitle.language_code}.srt",
                    File(f)
                )
            
            # Update the subtitle status
            subtitle.status = 'completed'
            subtitle.save(update_fields=['status'])
            
            # Clean up temporary files
            os.unlink(vtt_path)
            os.unlink(srt_path)
        except Exception as e:
            # Update the subtitle status to failed
            subtitle.status = 'failed'
            subtitle.error_message = str(e)
            subtitle.save(update_fields=['status', 'error_message'])
            
            # Clean up temporary files
            if os.path.exists(vtt_path):
                os.unlink(vtt_path)
            if os.path.exists(srt_path):
                os.unlink(srt_path)
            
            # Re-raise the exception
            raise
    except Subtitle.DoesNotExist:
        # Log the error
        print(f"Subtitle with ID {subtitle_id} does not exist.")
    except Exception as e:
        # Log the error
        print(f"Error generating subtitles {subtitle_id}: {str(e)}")
        
        # Try to update the subtitle status if it exists
        try:
            subtitle = Subtitle.objects.get(id=subtitle_id)
            subtitle.status = 'failed'
            subtitle.error_message = str(e)
            subtitle.save(update_fields=['status', 'error_message'])
        except:
            pass


@shared_task
def generate_tts_task(tts_id: int):
    """Generate text-to-speech for a subtitle.
    
    Args:
        tts_id: ID of the text-to-speech to generate.
    """
    try:
        # Get the text-to-speech from the database
        tts = TextToSpeech.objects.get(id=tts_id)
        
        # Update the text-to-speech status
        tts.status = 'processing'
        tts.save(update_fields=['status'])
        
        # Get the subtitle
        subtitle = tts.subtitle
        
        # Check if the subtitle file exists
        if not subtitle or not subtitle.srt_file:
            raise Exception("Subtitle file not found. Please generate subtitles first.")
        
        # Initialize the text-to-speech service
        tts_service = TextToSpeechService()
        
        # Generate text-to-speech
        audio_path = tts_service.generate_tts_from_subtitles(
            subtitle.srt_file.path,
            subtitle.language_code
        )
        
        try:
            # Save the audio file to the database
            with open(audio_path, 'rb') as f:
                tts.audio_file.save(
                    f"video_{subtitle.video.id}_{subtitle.language_code}_tts.mp3",
                    File(f)
                )
            
            # Update the text-to-speech status
            tts.status = 'completed'
            tts.save(update_fields=['status'])
            
            # Clean up temporary files
            os.unlink(audio_path)
        except Exception as e:
            # Update the text-to-speech status to failed
            tts.status = 'failed'
            tts.error_message = str(e)
            tts.save(update_fields=['status', 'error_message'])
            
            # Clean up temporary files
            if os.path.exists(audio_path):
                os.unlink(audio_path)
            
            # Re-raise the exception
            raise
    except TextToSpeech.DoesNotExist:
        # Log the error
        print(f"TextToSpeech with ID {tts_id} does not exist.")
    except Exception as e:
        # Log the error
        print(f"Error generating text-to-speech {tts_id}: {str(e)}")
        
        # Try to update the text-to-speech status if it exists
        try:
            tts = TextToSpeech.objects.get(id=tts_id)
            tts.status = 'failed'
            tts.error_message = str(e)
            tts.save(update_fields=['status', 'error_message'])
        except:
            pass


@shared_task
def generate_summary_task(summary_id: int):
    """Generate a summary for a video.
    
    Args:
        summary_id: ID of the summary to generate.
    """
    try:
        # Get the summary from the database
        summary = VideoSummary.objects.get(id=summary_id)
        
        # Update the summary status
        summary.status = 'processing'
        summary.save(update_fields=['status'])
        
        # Get the video
        video = summary.video
        
        # Check if the video has English subtitles
        try:
            english_subtitle = video.subtitles.get(language_code='en')
        except Subtitle.DoesNotExist:
            raise Exception("English subtitles not found. Please generate English subtitles first.")
        
        # Check if the subtitle file exists
        if not english_subtitle.srt_file:
            raise Exception("English subtitle file not found. Please generate English subtitles first.")
        
        # Initialize the summary service
        summary_service = SummaryService(use_chroma=settings.DEBUG is False)
        
        # Generate summary and title
        title, summary_text = summary_service.generate_summary(
            english_subtitle.srt_file.path,
            str(video.id)
        )
        
        # Update the summary
        summary.title = title
        summary.summary = summary_text
        summary.status = 'completed'
        summary.save(update_fields=['title', 'summary', 'status'])
    except VideoSummary.DoesNotExist:
        # Log the error
        print(f"VideoSummary with ID {summary_id} does not exist.")
    except Exception as e:
        # Log the error
        print(f"Error generating summary {summary_id}: {str(e)}")
        
        # Try to update the summary status if it exists
        try:
            summary = VideoSummary.objects.get(id=summary_id)
            summary.status = 'failed'
            summary.error_message = str(e)
            summary.save(update_fields=['status', 'error_message'])
        except:
            pass