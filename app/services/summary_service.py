"""Service for generating video summaries using RAG with LangChain."""

import os
from typing import Dict, List, Optional, Tuple

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS, Chroma
from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from django.conf import settings


class SummaryService:
    """Service for generating video summaries using RAG with LangChain.
    
    This service provides methods for generating summaries from subtitle files
    using RAG (Retrieval-Augmented Generation) with LangChain and vector databases.
    """
    
    def __init__(self, use_chroma: bool = False):
        """Initialize the summary service.
        
        Args:
            use_chroma: Whether to use Chroma DB instead of FAISS (default: False).
        """
        self.embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
        self.use_chroma = use_chroma
        self.chroma_persist_directory = settings.CHROMA_PERSIST_DIRECTORY
        
        # Text splitter for chunking the subtitle text
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        # LLM for generating summaries
        self.llm = ChatOpenAI(
            model_name="gpt-4",
            temperature=0.2,
            api_key=settings.OPENAI_API_KEY
        )
    
    def generate_summary(self, subtitle_path: str, video_id: str) -> Tuple[str, str]:
        """Generate a summary from a subtitle file.
        
        Args:
            subtitle_path: Path to the subtitle file (SRT format).
            video_id: ID of the video (used for Chroma collection name).
            
        Returns:
            A tuple containing the generated title and summary.
            
        Raises:
            Exception: If there is an error generating the summary.
        """
        try:
            # Read the subtitle file
            with open(subtitle_path, 'r', encoding='utf-8') as f:
                subtitle_content = f.read()
            
            # Extract the text from the subtitles
            subtitle_text = self._extract_text_from_srt(subtitle_content)
            
            # Split the text into chunks
            chunks = self.text_splitter.create_documents([subtitle_text])
            
            # Create a vector store from the chunks
            vector_store = self._create_vector_store(chunks, video_id)
            
            # Generate the summary using RAG
            summary = self._generate_summary_with_rag(vector_store)
            
            # Generate the title using RAG
            title = self._generate_title_with_rag(vector_store, summary)
            
            return title, summary
        except Exception as e:
            raise Exception(f"Error generating summary: {str(e)}")
    
    def _extract_text_from_srt(self, srt_content: str) -> str:
        """Extract text from SRT subtitle content.
        
        Args:
            srt_content: SRT subtitle content.
            
        Returns:
            Extracted text from the subtitles.
        """
        lines = srt_content.strip().split('\n')
        text_lines = []
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Skip empty lines, subtitle indices, and timestamps
            if not line or line.isdigit() or '-->' in line:
                i += 1
                continue
            
            # Add the subtitle text
            text_lines.append(line)
            i += 1
        
        return ' '.join(text_lines)
    
    def _create_vector_store(self, chunks: List[Document], collection_name: str):
        """Create a vector store from the chunks.
        
        Args:
            chunks: List of document chunks.
            collection_name: Name of the collection (used for Chroma).
            
        Returns:
            Vector store instance.
        """
        if self.use_chroma:
            # Use Chroma DB for production
            return Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=self.chroma_persist_directory,
                collection_name=f"video_{collection_name}"
            )
        else:
            # Use FAISS for development
            return FAISS.from_documents(chunks, self.embeddings)
    
    def _generate_summary_with_rag(self, vector_store) -> str:
        """Generate a summary using RAG.
        
        Args:
            vector_store: Vector store instance.
            
        Returns:
            Generated summary.
        """
        # Create a retrieval QA chain
        summary_template = """
        You are an expert video summarizer. Your task is to create a comprehensive summary of a video based on its transcript.
        
        Use the following transcript to create a detailed summary that captures the main points, key insights, and important details from the video.
        
        Transcript: {context}
        
        Instructions:
        1. Provide a comprehensive summary of the video content.
        2. Focus on the main topics, key points, and important details.
        3. Maintain a coherent narrative flow.
        4. Keep the summary informative and engaging.
        5. The summary should be between 300-500 words.
        
        Summary:
        """
        
        SUMMARY_PROMPT = PromptTemplate(
            template=summary_template,
            input_variables=["context"]
        )
        
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=vector_store.as_retriever(search_kwargs={"k": 5}),
            chain_type_kwargs={"prompt": SUMMARY_PROMPT}
        )
        
        # Run the chain to generate the summary
        result = qa_chain.invoke({"query": "Generate a comprehensive summary of this video transcript."})
        
        return result["result"]
    
    def _generate_title_with_rag(self, vector_store, summary: str) -> str:
        """Generate a title using RAG.
        
        Args:
            vector_store: Vector store instance.
            summary: Generated summary.
            
        Returns:
            Generated title.
        """
        # Create a retrieval QA chain
        title_template = """
        You are an expert at creating engaging and descriptive video titles. Your task is to create a title for a video based on its transcript and summary.
        
        Use the following transcript and summary to create a concise, engaging, and descriptive title for the video.
        
        Transcript: {context}
        
        Summary: {summary}
        
        Instructions:
        1. Create a concise title that captures the essence of the video.
        2. Make the title engaging and attention-grabbing.
        3. Keep the title under 10 words.
        4. Do not use clickbait tactics or misleading information.
        
        Title:
        """
        
        TITLE_PROMPT = PromptTemplate(
            template=title_template,
            input_variables=["context", "summary"]
        )
        
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=vector_store.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt": TITLE_PROMPT}
        )
        
        # Run the chain to generate the title
        result = qa_chain.invoke({
            "query": "Generate a concise and engaging title for this video.",
            "summary": summary
        })
        
        return result["result"]