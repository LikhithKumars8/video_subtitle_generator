"""Utility functions for optimized text chunking for RAG."""

from typing import List, Dict, Any, Optional
from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    SentenceTransformersTokenTextSplitter
)


def get_optimized_text_splitter(chunk_size: int = 1000, chunk_overlap: int = 200):
    """Get an optimized text splitter for RAG.
    
    This function returns a RecursiveCharacterTextSplitter that is optimized
    for RAG applications. It splits text into chunks of a specified size with
    a specified overlap, and tries to split on sentence boundaries.
    
    Args:
        chunk_size: Size of each chunk in characters.
        chunk_overlap: Overlap between chunks in characters.
        
    Returns:
        An optimized text splitter.
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
    )


def get_semantic_text_splitter(chunk_size: int = 256, chunk_overlap: int = 20):
    """Get a semantic text splitter for RAG.
    
    This function returns a SentenceTransformersTokenTextSplitter that splits
    text based on semantic meaning rather than just character count.
    
    Args:
        chunk_size: Size of each chunk in tokens.
        chunk_overlap: Overlap between chunks in tokens.
        
    Returns:
        A semantic text splitter.
    """
    return SentenceTransformersTokenTextSplitter(
        chunk_overlap=chunk_overlap,
        chunk_size=chunk_size
    )


def chunk_text(text: str, splitter=None) -> List[Document]:
    """Split text into chunks using a text splitter.
    
    Args:
        text: Text to split into chunks.
        splitter: Text splitter to use. If None, uses the optimized text splitter.
        
    Returns:
        List of document chunks.
    """
    if splitter is None:
        splitter = get_optimized_text_splitter()
    
    return splitter.create_documents([text])


def chunk_subtitle_text(subtitle_text: str) -> List[Document]:
    """Split subtitle text into optimized chunks for RAG.
    
    This function is specifically designed for subtitle text, which often
    has a different structure than regular text. It uses a smaller chunk size
    and larger overlap to ensure that context is preserved.
    
    Args:
        subtitle_text: Subtitle text to split into chunks.
        
    Returns:
        List of document chunks.
    """
    # Use a smaller chunk size and larger overlap for subtitle text
    splitter = get_optimized_text_splitter(chunk_size=800, chunk_overlap=300)
    
    return chunk_text(subtitle_text, splitter)