import os
import pytest
from unittest.mock import patch, MagicMock
from django.conf import settings

from app.utils.file_utils import (
    create_temp_file, ensure_directory_exists, 
    get_file_extension, get_file_name
)
from app.utils.language_utils import (
    get_language_name, get_supported_languages, is_language_supported
)
from app.utils.subtitle_utils import (
    vtt_to_srt, extract_text_from_srt, get_subtitle_segments
)
from app.utils.chunking_utils import (
    get_optimized_text_splitter, get_semantic_text_splitter,
    chunk_text, chunk_subtitle_text
)
from app.utils.vector_db_utils import (
    get_embeddings_model, get_vector_store, get_retriever
)
from app.utils.api_utils import (
    success_response, error_response, paginated_response
)


# File Utils Tests
class TestFileUtils:
    
    @patch('app.utils.file_utils.tempfile.mkstemp')
    @patch('app.utils.file_utils.os.close')
    def test_create_temp_file(self, mock_close, mock_mkstemp):
        """Test creating a temporary file."""
        mock_mkstemp.return_value = (123, '/tmp/test_file')
        
        result = create_temp_file(suffix='.txt')
        
        assert result == '/tmp/test_file'
        mock_mkstemp.assert_called_once_with(suffix='.txt')
        mock_close.assert_called_once_with(123)
    
    @patch('app.utils.file_utils.os.path.exists')
    @patch('app.utils.file_utils.os.makedirs')
    def test_ensure_directory_exists_not_exists(self, mock_makedirs, mock_exists):
        """Test ensuring a directory exists when it doesn't."""
        mock_exists.return_value = False
        
        ensure_directory_exists('/tmp/test_dir')
        
        mock_exists.assert_called_once_with('/tmp/test_dir')
        mock_makedirs.assert_called_once_with('/tmp/test_dir', exist_ok=True)
    
    @patch('app.utils.file_utils.os.path.exists')
    @patch('app.utils.file_utils.os.makedirs')
    def test_ensure_directory_exists_already_exists(self, mock_makedirs, mock_exists):
        """Test ensuring a directory exists when it already does."""
        mock_exists.return_value = True
        
        ensure_directory_exists('/tmp/test_dir')
        
        mock_exists.assert_called_once_with('/tmp/test_dir')
        mock_makedirs.assert_not_called()
    
    def test_get_file_extension(self):
        """Test getting a file extension."""
        assert get_file_extension('/tmp/test_file.txt') == 'txt'
        assert get_file_extension('file.with.multiple.dots.jpg') == 'jpg'
        assert get_file_extension('/path/to/file/without/extension') == ''
    
    def test_get_file_name(self):
        """Test getting a file name."""
        assert get_file_name('/tmp/test_file.txt') == 'test_file.txt'
        assert get_file_name('/tmp/test_file.txt', with_extension=False) == 'test_file'
        assert get_file_name('/path/to/file/without/extension') == 'extension'
        assert get_file_name('/path/to/file/without/extension', with_extension=False) == 'extension'


# Language Utils Tests
class TestLanguageUtils:
    
    def test_get_language_name(self):
        """Test getting a language name from its code."""
        with patch.dict(settings.SUPPORTED_LANGUAGES, {'en': 'English', 'fr': 'French'}):
            assert get_language_name('en') == 'English'
            assert get_language_name('fr') == 'French'
            assert get_language_name('de') == 'de'  # Not in supported languages
    
    def test_get_supported_languages(self):
        """Test getting all supported languages."""
        test_languages = {'en': 'English', 'fr': 'French'}
        with patch.dict(settings.SUPPORTED_LANGUAGES, test_languages):
            assert get_supported_languages() == test_languages
    
    def test_is_language_supported(self):
        """Test checking if a language is supported."""
        with patch.dict(settings.SUPPORTED_LANGUAGES, {'en': 'English', 'fr': 'French'}):
            assert is_language_supported('en') is True
            assert is_language_supported('fr') is True
            assert is_language_supported('de') is False


# Subtitle Utils Tests
class TestSubtitleUtils:
    
    def test_vtt_to_srt(self):
        """Test converting VTT content to SRT format."""
        vtt_content = """WEBVTT

00:00:00.000 --> 00:00:05.000
This is a test subtitle.

00:00:05.000 --> 00:00:10.000
It has multiple lines."""
        
        expected_srt = """1
00:00:00,000 --> 00:00:05,000
This is a test subtitle.

2
00:00:05,000 --> 00:00:10,000
It has multiple lines.
"""
        
        result = vtt_to_srt(vtt_content)
        
        # Clean up whitespace for comparison
        result = result.strip()
        expected_srt = expected_srt.strip()
        
        assert result == expected_srt
    
    def test_extract_text_from_srt(self):
        """Test extracting plain text from SRT content."""
        srt_content = """1
00:00:00,000 --> 00:00:05,000
This is a test subtitle.

2
00:00:05,000 --> 00:00:10,000
It has multiple lines."""
        
        expected_text = "This is a test subtitle. It has multiple lines."
        
        result = extract_text_from_srt(srt_content)
        
        assert result == expected_text
    
    def test_get_subtitle_segments(self):
        """Test extracting subtitle segments with timestamps from SRT content."""
        srt_content = """1
00:00:00,000 --> 00:00:05,000
This is a test subtitle.

2
00:00:05,000 --> 00:00:10,000
It has multiple lines."""
        
        expected_segments = [
            {
                'start': '00:00:00,000',
                'end': '00:00:05,000',
                'text': 'This is a test subtitle.'
            },
            {
                'start': '00:00:05,000',
                'end': '00:00:10,000',
                'text': 'It has multiple lines.'
            }
        ]
        
        result = get_subtitle_segments(srt_content)
        
        assert result == expected_segments


# Chunking Utils Tests
class TestChunkingUtils:
    
    def test_get_optimized_text_splitter(self):
        """Test getting an optimized text splitter."""
        splitter = get_optimized_text_splitter(chunk_size=500, chunk_overlap=100)
        
        assert splitter.chunk_size == 500
        assert splitter.chunk_overlap == 100
        assert splitter.length_function == len
    
    def test_get_semantic_text_splitter(self):
        """Test getting a semantic text splitter."""
        splitter = get_semantic_text_splitter(chunk_size=128, chunk_overlap=10)
        
        assert splitter.chunk_size == 128
        assert splitter.chunk_overlap == 10
    
    @patch('app.utils.chunking_utils.get_optimized_text_splitter')
    def test_chunk_text(self, mock_get_splitter):
        """Test chunking text."""
        mock_splitter = MagicMock()
        mock_documents = [MagicMock(), MagicMock()]
        mock_splitter.create_documents.return_value = mock_documents
        mock_get_splitter.return_value = mock_splitter
        
        result = chunk_text("This is a test text.")
        
        assert result == mock_documents
        mock_splitter.create_documents.assert_called_once_with(["This is a test text."])
    
    @patch('app.utils.chunking_utils.get_optimized_text_splitter')
    def test_chunk_subtitle_text(self, mock_get_splitter):
        """Test chunking subtitle text."""
        mock_splitter = MagicMock()
        mock_documents = [MagicMock(), MagicMock()]
        mock_splitter.create_documents.return_value = mock_documents
        mock_get_splitter.return_value = mock_splitter
        
        result = chunk_subtitle_text("This is a test subtitle text.")
        
        assert result == mock_documents
        mock_get_splitter.assert_called_once_with(chunk_size=800, chunk_overlap=300)
        mock_splitter.create_documents.assert_called_once_with(["This is a test subtitle text."])


# Vector DB Utils Tests
class TestVectorDBUtils:
    
    @patch('app.utils.vector_db_utils.OpenAIEmbeddings')
    def test_get_embeddings_model(self, mock_embeddings):
        """Test getting an embeddings model."""
        mock_embeddings_instance = MagicMock()
        mock_embeddings.return_value = mock_embeddings_instance
        
        result = get_embeddings_model()
        
        assert result == mock_embeddings_instance
        mock_embeddings.assert_called_once_with(
            openai_api_key=settings.OPENAI_API_KEY,
            model="text-embedding-ada-002"
        )
    
    @patch('app.utils.vector_db_utils.get_embeddings_model')
    @patch('app.utils.vector_db_utils.FAISS')
    def test_get_vector_store_debug_true(self, mock_faiss, mock_get_embeddings):
        """Test getting a vector store in debug mode."""
        mock_embeddings = MagicMock()
        mock_get_embeddings.return_value = mock_embeddings
        mock_vector_store = MagicMock()
        mock_faiss.from_documents.return_value = mock_vector_store
        
        documents = [MagicMock(), MagicMock()]
        
        with patch.object(settings, 'DEBUG', True):
            result = get_vector_store(documents)
        
        assert result == mock_vector_store
        mock_get_embeddings.assert_called_once()
        mock_faiss.from_documents.assert_called_once_with(documents, mock_embeddings)
    
    @patch('app.utils.vector_db_utils.get_embeddings_model')
    @patch('app.utils.vector_db_utils.Chroma')
    def test_get_vector_store_debug_false(self, mock_chroma, mock_get_embeddings):
        """Test getting a vector store in production mode."""
        mock_embeddings = MagicMock()
        mock_get_embeddings.return_value = mock_embeddings
        mock_vector_store = MagicMock()
        mock_chroma.from_documents.return_value = mock_vector_store
        
        documents = [MagicMock(), MagicMock()]
        
        with patch.object(settings, 'DEBUG', False):
            with patch.object(settings, 'CHROMA_PERSIST_DIRECTORY', '/tmp/chroma'):
                result = get_vector_store(documents)
        
        assert result == mock_vector_store
        mock_get_embeddings.assert_called_once()
        mock_chroma.from_documents.assert_called_once_with(
            documents=documents,
            embedding=mock_embeddings,
            persist_directory='/tmp/chroma'
        )
    
    def test_get_retriever(self):
        """Test getting a retriever from a vector store."""
        mock_vector_store = MagicMock()
        mock_retriever = MagicMock()
        mock_vector_store.as_retriever.return_value = mock_retriever
        
        result = get_retriever(mock_vector_store)
        
        assert result == mock_retriever
        mock_vector_store.as_retriever.assert_called_once_with(search_kwargs={"k": 4})


# API Utils Tests
class TestAPIUtils:
    
    def test_success_response(self):
        """Test creating a success response."""
        from rest_framework import status
        
        # Test with data
        response = success_response(data={"key": "value"}, message="Success message", status_code=status.HTTP_201_CREATED)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["status"] == "success"
        assert response.data["message"] == "Success message"
        assert response.data["data"] == {"key": "value"}
        
        # Test without data
        response = success_response(message="Success message")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == "success"
        assert response.data["message"] == "Success message"
        assert "data" not in response.data
    
    def test_error_response(self):
        """Test creating an error response."""
        from rest_framework import status
        
        # Test with errors
        response = error_response(
            message="Error message", 
            errors={"field": ["Error 1", "Error 2"]}, 
            status_code=status.HTTP_400_BAD_REQUEST
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["status"] == "error"
        assert response.data["message"] == "Error message"
        assert response.data["errors"] == {"field": ["Error 1", "Error 2"]}
        
        # Test without errors
        response = error_response(message="Error message")
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["status"] == "error"
        assert response.data["message"] == "Error message"
        assert "errors" not in response.data
    
    def test_paginated_response(self):
        """Test creating a paginated response."""
        from rest_framework import status
        
        paginated_data = {
            "count": 10,
            "next": "http://example.com/api/items?page=2",
            "previous": None,
            "results": [{"id": 1, "name": "Item 1"}, {"id": 2, "name": "Item 2"}]
        }
        
        response = paginated_response(paginated_data, message="Paginated data")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == "success"
        assert response.data["message"] == "Paginated data"
        assert response.data["data"] == paginated_data["results"]
        assert response.data["pagination"]["count"] == 10
        assert response.data["pagination"]["next"] == "http://example.com/api/items?page=2"
        assert response.data["pagination"]["previous"] is None