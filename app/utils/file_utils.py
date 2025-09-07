"""Utility functions for file operations."""

import os
import tempfile
from typing import Optional


def create_temp_file(suffix: str = None) -> str:
    """Create a temporary file.
    
    Args:
        suffix: Optional suffix for the temporary file.
        
    Returns:
        Path to the temporary file.
    """
    fd, temp_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return temp_path


def ensure_directory_exists(directory_path: str) -> None:
    """Ensure that a directory exists, creating it if necessary.
    
    Args:
        directory_path: Path to the directory.
    """
    if not os.path.exists(directory_path):
        os.makedirs(directory_path, exist_ok=True)


def get_file_extension(file_path: str) -> str:
    """Get the extension of a file.
    
    Args:
        file_path: Path to the file.
        
    Returns:
        Extension of the file (without the dot).
    """
    return os.path.splitext(file_path)[1][1:]


def get_file_name(file_path: str, with_extension: bool = True) -> str:
    """Get the name of a file.
    
    Args:
        file_path: Path to the file.
        with_extension: Whether to include the extension in the name.
        
    Returns:
        Name of the file.
    """
    if with_extension:
        return os.path.basename(file_path)
    else:
        return os.path.splitext(os.path.basename(file_path))[0]