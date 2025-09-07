"""Service for interacting with the Vimeo API."""

import os
import tempfile
from typing import Dict, Any, Optional, Tuple

import vimeo
from django.conf import settings


class VimeoService:
    """Service for interacting with the Vimeo API.
    
    This service provides methods for interacting with the Vimeo API,
    including downloading videos and extracting metadata.
    """
    
    def __init__(self):
        """Initialize the Vimeo client."""
        self.client = vimeo.VimeoClient(
            token=settings.VIMEO_ACCESS_TOKEN,
            key=settings.VIMEO_CLIENT_ID,
            secret=settings.VIMEO_CLIENT_SECRET
        )
    
    def get_video_info(self, vimeo_id: str) -> Dict[str, Any]:
        """Get information about a video from Vimeo.
        
        Args:
            vimeo_id: The Vimeo ID of the video.
            
        Returns:
            A dictionary containing video information.
            
        Raises:
            Exception: If there is an error getting the video information.
        """
        response = self.client.get(f'/videos/{vimeo_id}')
        
        if response.status_code != 200:
            raise Exception(f"Error getting video info: {response.text}")
        
        return response.json()
    
    def download_video(self, vimeo_id: str) -> Tuple[str, str]:
        """Download a video from Vimeo.
        
        Args:
            vimeo_id: The Vimeo ID of the video.
            
        Returns:
            A tuple containing the path to the downloaded video and the video title.
            
        Raises:
            Exception: If there is an error downloading the video.
        """
        # Get video info to find download links
        video_info = self.get_video_info(vimeo_id)
        
        # Get the download links
        download_links = video_info.get('download', [])
        
        if not download_links:
            raise Exception(f"No download links available for video {vimeo_id}")
        
        # Find the highest quality MP4 download link
        mp4_links = [link for link in download_links if link.get('type') == 'video/mp4']
        if not mp4_links:
            raise Exception(f"No MP4 download links available for video {vimeo_id}")
        
        # Sort by quality (higher quality has higher size)
        mp4_links.sort(key=lambda x: x.get('size', 0), reverse=True)
        download_link = mp4_links[0]['link']
        
        # Download the video to a temporary file
        response = self.client.get(download_link)
        
        if response.status_code != 200:
            raise Exception(f"Error downloading video: {response.text}")
        
        # Create a temporary file with the .mp4 extension
        fd, temp_path = tempfile.mkstemp(suffix='.mp4')
        os.close(fd)
        
        # Write the video content to the temporary file
        with open(temp_path, 'wb') as f:
            f.write(response.content)
        
        # Get the video title
        video_title = video_info.get('name', f"Video {vimeo_id}")
        
        return temp_path, video_title
    
    def get_video_metadata(self, vimeo_id: str) -> Dict[str, Any]:
        """Get metadata for a video from Vimeo.
        
        Args:
            vimeo_id: The Vimeo ID of the video.
            
        Returns:
            A dictionary containing video metadata.
            
        Raises:
            Exception: If there is an error getting the video metadata.
        """
        video_info = self.get_video_info(vimeo_id)
        
        metadata = {
            'title': video_info.get('name', ''),
            'description': video_info.get('description', ''),
            'duration': video_info.get('duration', 0),  # Duration in seconds
            'width': video_info.get('width', 0),
            'height': video_info.get('height', 0),
            'created_time': video_info.get('created_time', ''),
            'modified_time': video_info.get('modified_time', ''),
            'privacy': video_info.get('privacy', {}),
        }
        
        return metadata