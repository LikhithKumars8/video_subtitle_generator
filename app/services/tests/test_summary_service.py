import os
import pytest
from unittest.mock import patch, MagicMock
from django.conf import settings
from app.services.summary_service import SummaryService
from app.utils.subtitle_utils import extract_text_from_srt


@pytest.fixture
def mock_srt_content():
    return """1
00:00:00,000 --> 00:00:05,000
This is a test subtitle.

2
00:00:05,000 --> 00:00:10,000
It contains information about video processing.

3
00:00:10,000 --> 00:00:15,000
We can use this to generate a summary.
"""


@pytest.fixture
def mock_extracted_text():
    return "This is a test subtitle. It contains information about video processing. We can use this to generate a summary."


@pytest.fixture
def summary_service():
    with patch('app.services.summary_service.OpenAIEmbeddings') as mock_embeddings, \
         patch('app.services.summary_service.FAISS') as mock_faiss, \
         patch('app.services.summary_service.Chroma') as mock_chroma, \
         patch('app.services.summary_service.ChatOpenAI') as mock_chat_openai:
        
        # Mock the embeddings
        mock_embeddings_instance = MagicMock()
        mock_embeddings.return_value = mock_embeddings_instance
        
        # Mock the vector store
        mock_vector_store = MagicMock()
        mock_faiss.from_documents.return_value = mock_vector_store
        mock_chroma.from_documents.return_value = mock_vector_store
        
        # Mock the retriever
        mock_retriever = MagicMock()
        mock_vector_store.as_retriever.return_value = mock_retriever
        
        # Mock the chat model
        mock_chat_model = MagicMock()
        mock_chat_openai.return_value = mock_chat_model
        
        # Mock the invoke method to return a summary and title
        mock_chat_model.invoke.side_effect = [
            MagicMock(content="This is a test summary."),
            MagicMock(content="Test Video Title")
        ]
        
        service = SummaryService()
        yield service


def test_extract_text_from_srt(mock_srt_content, mock_extracted_text):
    """Test the extract_text_from_srt utility function."""
    result = extract_text_from_srt(mock_srt_content)
    assert result == mock_extracted_text


@patch('app.services.summary_service.open')
def test_extract_text_from_srt_file(mock_open, summary_service, mock_srt_content, mock_extracted_text):
    """Test the _extract_text_from_srt_file method."""
    # Setup
    mock_file = MagicMock()
    mock_open.return_value.__enter__.return_value.read.return_value = mock_srt_content
    mock_open.return_value.__enter__.return_value = mock_file
    
    # Call the method
    result = summary_service._extract_text_from_srt_file("/tmp/test.srt")
    
    # Assertions
    assert result == mock_extracted_text
    mock_open.assert_called_once_with("/tmp/test.srt", "r", encoding="utf-8")


@patch('app.services.summary_service.chunk_subtitle_text')
def test_create_vector_store(mock_chunk, summary_service, mock_extracted_text):
    """Test the _create_vector_store method."""
    # Setup
    mock_documents = [MagicMock(), MagicMock()]
    mock_chunk.return_value = mock_documents
    
    # Call the method
    vector_store = summary_service._create_vector_store(mock_extracted_text)
    
    # Assertions
    mock_chunk.assert_called_once_with(mock_extracted_text)
    assert vector_store is not None
    if settings.DEBUG:
        from app.services.summary_service import FAISS
        FAISS.from_documents.assert_called_once()
    else:
        from app.services.summary_service import Chroma
        Chroma.from_documents.assert_called_once()


def test_generate_summary_and_title(summary_service, mock_extracted_text):
    """Test the generate_summary_and_title method."""
    # Setup
    with patch.object(summary_service, '_extract_text_from_srt_file') as mock_extract, \
         patch.object(summary_service, '_create_vector_store') as mock_create_store:
        
        mock_extract.return_value = mock_extracted_text
        mock_vector_store = MagicMock()
        mock_retriever = MagicMock()
        mock_vector_store.as_retriever.return_value = mock_retriever
        mock_create_store.return_value = mock_vector_store
        
        # Call the method
        summary, title = summary_service.generate_summary_and_title("/tmp/test.srt")
        
        # Assertions
        assert summary == "This is a test summary."
        assert title == "Test Video Title"
        mock_extract.assert_called_once_with("/tmp/test.srt")
        mock_create_store.assert_called_once_with(mock_extracted_text)
        mock_vector_store.as_retriever.assert_called_once()
        assert summary_service.llm.invoke.call_count == 2