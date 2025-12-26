"""
============================================
PDF Processor Module
============================================
Handles PDF text extraction and preprocessing for the RAG pipeline.

This module provides utilities for:
- Loading single or multiple PDF files
- Extracting text with metadata
- Cleaning and normalizing text
- Chunking documents for embedding
"""

import os
import re
from pathlib import Path
from typing import List, Optional, Dict, Any

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


class PDFProcessor:
    """
    Processes PDF files for RAG ingestion.
    
    Usage:
        processor = PDFProcessor(chunk_size=1000, chunk_overlap=200)
        chunks = processor.process_directory("./pdfs")
    """
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        clean_text: bool = True
    ):
        """
        Initialize the PDF processor.
        
        Args:
            chunk_size: Target size for text chunks (in characters)
            chunk_overlap: Overlap between consecutive chunks
            clean_text: Whether to clean/normalize extracted text
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.clean_text = clean_text
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def load_pdf(self, pdf_path: str) -> List[Document]:
        """
        Load a single PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of Document objects (one per page)
        """
        path = Path(pdf_path)
        
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        if not path.suffix.lower() == '.pdf':
            raise ValueError(f"Not a PDF file: {pdf_path}")
        
        loader = PyPDFLoader(str(path))
        documents = loader.load()
        
        # Add metadata
        for doc in documents:
            doc.metadata["source_file"] = path.name
            doc.metadata["source_path"] = str(path.absolute())
            
            # Clean text if enabled
            if self.clean_text:
                doc.page_content = self._clean_text(doc.page_content)
        
        return documents
    
    def load_directory(self, directory: str) -> List[Document]:
        """
        Load all PDF files from a directory.
        
        Args:
            directory: Path to directory containing PDFs
            
        Returns:
            List of all Document objects from all PDFs
        """
        dir_path = Path(directory)
        
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        pdf_files = list(dir_path.glob("*.pdf"))
        
        if not pdf_files:
            raise ValueError(f"No PDF files found in: {directory}")
        
        all_documents = []
        
        for pdf_path in pdf_files:
            try:
                docs = self.load_pdf(str(pdf_path))
                all_documents.extend(docs)
            except Exception as e:
                print(f"Warning: Failed to load {pdf_path.name}: {e}")
                continue
        
        return all_documents
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into smaller chunks.
        
        Args:
            documents: List of Document objects to chunk
            
        Returns:
            List of chunked Document objects
        """
        chunks = self.text_splitter.split_documents(documents)
        
        # Add chunk index to metadata
        for i, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = i
        
        return chunks
    
    def process_directory(self, directory: str) -> List[Document]:
        """
        Complete pipeline: Load PDFs from directory and chunk them.
        
        Args:
            directory: Path to directory containing PDFs
            
        Returns:
            List of chunked Document objects ready for embedding
        """
        documents = self.load_directory(directory)
        chunks = self.chunk_documents(documents)
        return chunks
    
    def process_pdf(self, pdf_path: str) -> List[Document]:
        """
        Complete pipeline: Load a single PDF and chunk it.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of chunked Document objects ready for embedding
        """
        documents = self.load_pdf(pdf_path)
        chunks = self.chunk_documents(documents)
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Replace multiple newlines with double newline
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Replace multiple spaces with single space
        text = re.sub(r' {2,}', ' ', text)
        
        # Remove page numbers (common patterns)
        text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def get_stats(self, chunks: List[Document]) -> Dict[str, Any]:
        """
        Get statistics about the processed chunks.
        
        Args:
            chunks: List of chunked documents
            
        Returns:
            Dictionary with statistics
        """
        if not chunks:
            return {"total_chunks": 0}
        
        lengths = [len(chunk.page_content) for chunk in chunks]
        sources = set(chunk.metadata.get("source_file", "unknown") for chunk in chunks)
        
        return {
            "total_chunks": len(chunks),
            "total_characters": sum(lengths),
            "avg_chunk_size": sum(lengths) / len(lengths),
            "min_chunk_size": min(lengths),
            "max_chunk_size": max(lengths),
            "unique_sources": len(sources),
            "source_files": list(sources)
        }


# ============================================
# Convenience Functions
# ============================================

def process_pdfs(
    pdf_dir: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> List[Document]:
    """
    Convenience function to process all PDFs in a directory.
    
    Args:
        pdf_dir: Directory containing PDF files
        chunk_size: Size of text chunks
        chunk_overlap: Overlap between chunks
        
    Returns:
        List of chunked documents
    """
    processor = PDFProcessor(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    return processor.process_directory(pdf_dir)


# ============================================
# CLI Usage
# ============================================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pdf_processor.py <pdf_directory>")
        print("       python pdf_processor.py <pdf_file.pdf>")
        sys.exit(1)
    
    path = sys.argv[1]
    processor = PDFProcessor()
    
    if os.path.isdir(path):
        chunks = processor.process_directory(path)
    else:
        chunks = processor.process_pdf(path)
    
    stats = processor.get_stats(chunks)
    
    print("\nProcessing Statistics:")
    print("-" * 40)
    for key, value in stats.items():
        print(f"  {key}: {value}")
