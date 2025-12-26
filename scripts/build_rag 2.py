"""
============================================
RAG Database Builder
============================================
Processes PDF files from the pdfs/ directory and creates 
a ChromaDB vector store for semantic search.

Usage:
    python scripts/build_rag.py

Requirements:
    - PDF files in ./pdfs/ directory
    - Valid OPENAI_API_KEY in .env file
    - Python packages: langchain, chromadb, pypdf, openai
"""

import os
import sys
import shutil
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# ============================================
# Configuration
# ============================================
PDF_DIR = os.getenv("PDF_DIRECTORY", "./pdfs")
CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
COLLECTION_NAME = "medical_docs"

# Chunking parameters
CHUNK_SIZE = 1000          # Characters per chunk
CHUNK_OVERLAP = 200        # Overlap between chunks

# Embedding model
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

# ============================================
# Color output helpers
# ============================================
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_status(msg):
    print(f"{Colors.BLUE}[INFO]{Colors.END} {msg}")

def print_success(msg):
    print(f"{Colors.GREEN}[SUCCESS]{Colors.END} {msg}")

def print_warning(msg):
    print(f"{Colors.YELLOW}[WARNING]{Colors.END} {msg}")

def print_error(msg):
    print(f"{Colors.RED}[ERROR]{Colors.END} {msg}")

# ============================================
# Main Functions
# ============================================

def check_prerequisites():
    """Check all prerequisites before building"""
    print_status("Checking prerequisites...")
    
    # Check OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "sk-your-openai-api-key-here":
        print_error("OPENAI_API_KEY not configured in .env file!")
        print_error("Please edit .env and add your OpenAI API key.")
        sys.exit(1)
    print_success("OpenAI API key found")
    
    # Check PDF directory exists
    if not os.path.exists(PDF_DIR):
        print_error(f"PDF directory not found: {PDF_DIR}")
        print_error("Please create the directory and add PDF files.")
        sys.exit(1)
    
    # Check for PDF files
    pdf_files = list(Path(PDF_DIR).glob("*.pdf"))
    if not pdf_files:
        print_error(f"No PDF files found in {PDF_DIR}")
        print_error("Please add at least one PDF file to process.")
        sys.exit(1)
    
    print_success(f"Found {len(pdf_files)} PDF file(s) in {PDF_DIR}")
    return pdf_files


def load_pdfs(pdf_files: list) -> list:
    """Load all PDF files and extract text"""
    print_status("Loading PDF files...")
    
    all_documents = []
    
    for pdf_path in pdf_files:
        print_status(f"  Processing: {pdf_path.name}")
        
        try:
            loader = PyPDFLoader(str(pdf_path))
            documents = loader.load()
            
            # Add source metadata to each document
            for doc in documents:
                doc.metadata["source_file"] = pdf_path.name
                doc.metadata["source_path"] = str(pdf_path)
            
            all_documents.extend(documents)
            print_success(f"    Extracted {len(documents)} pages")
            
        except Exception as e:
            print_warning(f"    Failed to process {pdf_path.name}: {str(e)}")
            continue
    
    if not all_documents:
        print_error("No documents were successfully loaded!")
        sys.exit(1)
    
    print_success(f"Total pages loaded: {len(all_documents)}")
    return all_documents


def chunk_documents(documents: list) -> list:
    """Split documents into smaller chunks for embedding"""
    print_status(f"Chunking documents (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    
    print_success(f"Created {len(chunks)} chunks from {len(documents)} pages")
    
    # Print chunk statistics
    chunk_lengths = [len(chunk.page_content) for chunk in chunks]
    avg_length = sum(chunk_lengths) / len(chunk_lengths) if chunk_lengths else 0
    print_status(f"  Average chunk size: {avg_length:.0f} characters")
    print_status(f"  Min chunk size: {min(chunk_lengths)} characters")
    print_status(f"  Max chunk size: {max(chunk_lengths)} characters")
    
    return chunks


def create_vector_store(chunks: list) -> None:
    """Create ChromaDB vector store with embeddings"""
    print_status("Creating vector embeddings...")
    print_status(f"  Using model: {EMBEDDING_MODEL}")
    print_status("  This may take a few minutes depending on document size...")
    
    # Initialize embeddings
    embeddings = OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # Clear existing database if present
    if os.path.exists(CHROMA_PATH):
        print_warning(f"Removing existing database at {CHROMA_PATH}")
        shutil.rmtree(CHROMA_PATH)
    
    # Create the vector store
    start_time = time.time()
    
    print_status("Storing vectors in ChromaDB...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH,
        collection_name=COLLECTION_NAME
    )
    
    elapsed_time = time.time() - start_time
    
    print_success(f"Vector store created in {elapsed_time:.1f} seconds")
    print_success(f"Database location: {CHROMA_PATH}")
    
    # Verify the store
    print_status("Verifying vector store...")
    collection = vectorstore._collection
    count = collection.count()
    print_success(f"Verified: {count} vectors stored in database")


def print_summary(pdf_files: list, chunks: list):
    """Print final summary"""
    print("")
    print("=" * 50)
    print("  RAG Database Build Complete!")
    print("=" * 50)
    print("")
    print(f"  PDFs processed:     {len(pdf_files)}")
    print(f"  Total chunks:       {len(chunks)}")
    print(f"  Database location:  {CHROMA_PATH}")
    print(f"  Collection name:    {COLLECTION_NAME}")
    print("")
    print("  Next steps:")
    print("    1. Run: python scripts/test_retrieval.py")
    print("    2. Start the backend: ./scripts/start_backend.sh")
    print("")


# ============================================
# Main Entry Point
# ============================================

def main():
    print("")
    print("=" * 50)
    print("  Medical Diagnosis Chatbot - RAG Database Builder")
    print("=" * 50)
    print("")
    
    # Step 1: Check prerequisites
    pdf_files = check_prerequisites()
    
    # Step 2: Load PDFs
    print("")
    documents = load_pdfs(pdf_files)
    
    # Step 3: Chunk documents
    print("")
    chunks = chunk_documents(documents)
    
    # Step 4: Create vector store
    print("")
    create_vector_store(chunks)
    
    # Step 5: Print summary
    print_summary(pdf_files, chunks)


if __name__ == "__main__":
    main()
