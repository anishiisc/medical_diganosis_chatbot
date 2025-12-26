"""
============================================
ChromaDB Retriever Module
============================================
Handles vector similarity search using ChromaDB.
"""

import os
from typing import List, Optional, Dict, Any

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from backend.config import settings


class MedicalRetriever:
    """
    Retrieves relevant medical documents from ChromaDB vector store.
    
    Usage:
        retriever = MedicalRetriever()
        results = retriever.retrieve("What is the dosage for amoxicillin?")
    """
    
    def __init__(
        self,
        chroma_path: Optional[str] = None,
        collection_name: str = "medical_docs",
        embedding_model: Optional[str] = None
    ):
        """
        Initialize the retriever.
        
        Args:
            chroma_path: Path to ChromaDB storage (default from settings)
            collection_name: Name of the collection in ChromaDB
            embedding_model: OpenAI embedding model to use
        """
        self.chroma_path = chroma_path or settings.chroma_db_path
        self.collection_name = collection_name
        self.embedding_model = embedding_model or settings.embedding_model
        
        self.embeddings = None
        self.vectorstore = None
        self._is_ready = False
        
        # Try to load the vector store
        self._load_vectorstore()
    
    def _load_vectorstore(self) -> None:
        """Load the ChromaDB vector store"""
        if not os.path.exists(self.chroma_path):
            print(f"[WARNING] ChromaDB not found at {self.chroma_path}")
            self._is_ready = False
            return
        
        try:
            self.embeddings = OpenAIEmbeddings(
                model=self.embedding_model
            )
            
            self.vectorstore = Chroma(
                persist_directory=self.chroma_path,
                embedding_function=self.embeddings,
                collection_name=self.collection_name
            )
            
            self._is_ready = True
            print(f"[INFO] Loaded ChromaDB from {self.chroma_path}")
            
        except Exception as e:
            print(f"[ERROR] Failed to load ChromaDB: {e}")
            self._is_ready = False
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        score_threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: The search query
            top_k: Number of results to return
            score_threshold: Optional maximum score (lower = more relevant)
            
        Returns:
            List of dicts with content, metadata, and score
        """
        if not self._is_ready or not self.vectorstore:
            raise RuntimeError(
                "Vector store not loaded. Run 'python scripts/build_rag.py' first."
            )
        
        # Perform similarity search with scores
        results = self.vectorstore.similarity_search_with_score(
            query, k=top_k
        )
        
        # Format results
        retrieved_docs = []
        for doc, score in results:
            # Apply score threshold if specified (lower score = more relevant)
            if score_threshold and score > score_threshold:
                continue
            
            retrieved_docs.append({
                "content": doc.page_content,
                "metadata": {
                    "source_file": doc.metadata.get("source_file", "Unknown"),
                    "page": doc.metadata.get("page"),
                    "chunk_index": doc.metadata.get("chunk_index"),
                },
                "score": float(score)
            })
        
        return retrieved_docs
    
    def get_document_count(self) -> int:
        """Get the total number of documents in the store"""
        if not self._is_ready or not self.vectorstore:
            return 0
        try:
            return self.vectorstore._collection.count()
        except:
            return 0
    
    def is_ready(self) -> bool:
        """Check if the retriever is ready for queries"""
        return self._is_ready and self.vectorstore is not None
    
    def format_context(
        self,
        results: List[Dict[str, Any]],
        max_length: Optional[int] = 8000
    ) -> str:
        """
        Format retrieved results as context for LLM.
        
        Args:
            results: Retrieved documents from retrieve()
            max_length: Optional maximum context length
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        for i, result in enumerate(results, 1):
            source = result["metadata"].get("source_file", "Unknown")
            page = result["metadata"].get("page", "N/A")
            content = result["content"]
            
            part = f"[Source {i}: {source}, Page {page}]\n{content}"
            context_parts.append(part)
        
        context = "\n\n---\n\n".join(context_parts)
        
        # Truncate if needed
        if max_length and len(context) > max_length:
            context = context[:max_length] + "\n\n[Context truncated...]"
        
        return context
    
    def format_citations(
        self,
        results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Format results as citations for response.
        
        Args:
            results: Retrieved documents from retrieve()
            
        Returns:
            List of citation dicts
        """
        citations = []
        
        for result in results:
            citations.append({
                "source_file": result["metadata"].get("source_file", "Unknown"),
                "page": result["metadata"].get("page"),
                "content_snippet": result["content"][:200] + "..." if len(result["content"]) > 200 else result["content"],
                "relevance_score": result["score"]
            })
        
        return citations


# Singleton instance
_retriever_instance: Optional[MedicalRetriever] = None


def get_retriever() -> MedicalRetriever:
    """Get or create the singleton retriever instance"""
    global _retriever_instance
    
    if _retriever_instance is None:
        _retriever_instance = MedicalRetriever()
    
    return _retriever_instance
