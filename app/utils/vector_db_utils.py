"""Utility functions for vector database operations."""

import os
from typing import List, Dict, Any, Optional
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS, Chroma
from django.conf import settings


def get_embeddings_model():
    """Get the embeddings model.
    
    Returns:
        OpenAI embeddings model.
    """
    return OpenAIEmbeddings(
        openai_api_key=settings.OPENAI_API_KEY,
        model="text-embedding-ada-002"
    )


def get_vector_store(documents: List[Document], persist_directory: Optional[str] = None):
    """Get a vector store for the given documents.
    
    This function returns either a FAISS or Chroma vector store based on the
    environment. In development, it uses FAISS for in-memory storage. In
    production, it uses Chroma for persistent storage.
    
    Args:
        documents: List of documents to store in the vector store.
        persist_directory: Directory to persist the vector store to (for Chroma).
        
    Returns:
        A vector store containing the documents.
    """
    embeddings = get_embeddings_model()
    
    # Use FAISS for development (in-memory)
    if settings.DEBUG:
        return FAISS.from_documents(documents, embeddings)
    
    # Use Chroma for production (persistent)
    if persist_directory is None:
        persist_directory = settings.CHROMA_PERSIST_DIRECTORY
    
    return Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=persist_directory
    )


def get_retriever(vector_store, search_kwargs: Dict[str, Any] = None):
    """Get a retriever for the given vector store.
    
    Args:
        vector_store: Vector store to create a retriever from.
        search_kwargs: Search parameters for the retriever.
        
    Returns:
        A retriever for the vector store.
    """
    if search_kwargs is None:
        search_kwargs = {"k": 4}
    
    return vector_store.as_retriever(search_kwargs=search_kwargs)