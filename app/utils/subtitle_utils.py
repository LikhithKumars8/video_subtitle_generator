"""Utility functions for subtitle file operations."""

import re
from typing import List, Dict, Tuple, Optional


def vtt_to_srt(vtt_content: str) -> str:
    """Convert VTT content to SRT format.
    
    Args:
        vtt_content: Content of a VTT file.
        
    Returns:
        Content in SRT format.
    """
    # Remove WebVTT header
    lines = vtt_content.replace('WEBVTT\n\n', '').split('\n')
    
    srt_lines = []
    subtitle_index = 1
    i = 0
    
    while i < len(lines):
        # Skip empty lines
        if not lines[i].strip():
            i += 1
            continue
        
        # Check if this line contains a timestamp
        timestamp_match = re.match(r'(\d{2}:\d{2}:\d{2}\.\d{3}) --> (\d{2}:\d{2}:\d{2}\.\d{3})', lines[i])
        if timestamp_match:
            # Add subtitle index
            srt_lines.append(str(subtitle_index))
            subtitle_index += 1
            
            # Convert VTT timestamp format to SRT format
            start_time = timestamp_match.group(1).replace('.', ',')
            end_time = timestamp_match.group(2).replace('.', ',')
            srt_lines.append(f"{start_time} --> {end_time}")
            
            # Add subtitle text
            i += 1
            while i < len(lines) and lines[i].strip():
                srt_lines.append(lines[i])
                i += 1
            
            # Add an empty line after each subtitle
            srt_lines.append('')
        else:
            i += 1
    
    return '\n'.join(srt_lines)


def extract_text_from_srt(srt_content: str) -> str:
    """Extract plain text from SRT content.
    
    Args:
        srt_content: Content of an SRT file.
        
    Returns:
        Plain text without timestamps and indices.
    """
    lines = srt_content.split('\n')
    text_lines = []
    i = 0
    
    while i < len(lines):
        # Skip empty lines
        if not lines[i].strip():
            i += 1
            continue
        
        # Skip subtitle index lines (just numbers)
        if re.match(r'^\d+$', lines[i].strip()):
            i += 1
            continue
        
        # Skip timestamp lines
        if re.match(r'\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}', lines[i]):
            i += 1
            continue
        
        # Add text lines
        text_lines.append(lines[i])
        i += 1
    
    return ' '.join(text_lines)


def get_subtitle_segments(srt_content: str) -> List[Dict[str, str]]:
    """Extract subtitle segments with timestamps from SRT content.
    
    Args:
        srt_content: Content of an SRT file.
        
    Returns:
        List of dictionaries with 'start', 'end', and 'text' keys.
    """
    lines = srt_content.split('\n')
    segments = []
    i = 0
    
    while i < len(lines):
        # Skip empty lines
        if not lines[i].strip():
            i += 1
            continue
        
        # Check for subtitle index
        if re.match(r'^\d+$', lines[i].strip()):
            # Next line should be timestamp
            i += 1
            if i < len(lines):
                timestamp_match = re.match(r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})', lines[i])
                if timestamp_match:
                    start_time = timestamp_match.group(1)
                    end_time = timestamp_match.group(2)
                    
                    # Collect text lines
                    i += 1
                    text_lines = []
                    while i < len(lines) and lines[i].strip() and not re.match(r'^\d+$', lines[i].strip()):
                        text_lines.append(lines[i])
                        i += 1
                    
                    segments.append({
                        'start': start_time,
                        'end': end_time,
                        'text': ' '.join(text_lines)
                    })
                    continue
        
        i += 1
    
    return segments