"""Utility functions for language operations."""

from django.conf import settings
from typing import Dict, List, Optional


def get_language_name(language_code: str) -> str:
    """Get the name of a language from its code.
    
    Args:
        language_code: ISO 639-1 language code.
        
    Returns:
        Name of the language, or the code if not found.
    """
    return settings.SUPPORTED_LANGUAGES.get(language_code, language_code)


def get_supported_languages() -> Dict[str, str]:
    """Get a dictionary of supported languages.
    
    Returns:
        Dictionary mapping language codes to language names.
    """
    return settings.SUPPORTED_LANGUAGES


def is_language_supported(language_code: str) -> bool:
    """Check if a language is supported.
    
    Args:
        language_code: ISO 639-1 language code.
        
    Returns:
        True if the language is supported, False otherwise.
    """
    return language_code in settings.SUPPORTED_LANGUAGES