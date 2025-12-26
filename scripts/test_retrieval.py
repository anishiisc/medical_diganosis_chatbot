"""
============================================
Test Retrieval Script
============================================
Tests the RAG database by running sample queries and 
displaying retrieved results.

Usage:
    python scripts/test_retrieval.py
    python scripts/test_retrieval.py "your custom query here"
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# ============================================
# Configuration
# ============================================
CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
COLLECTION_NAME = "medical_docs"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

# Default test queries if none provided
DEFAULT_QUERIES = [
    "What is the recommended dosage for amoxicillin?",
    "What are the side effects of ibuprofen?",
    "How to diagnose diabetes?",
    "What are drug interactions to watch for?",
]

# ============================================
# Color output helpers
# ============================================
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_status(msg):
    print(f"{Colors.BLUE}[INFO]{Colors.END} {msg}")

def print_success(msg):
    print(f"{Colors.GREEN}[SUCCESS]{Colors.END} {msg}")

def print_error(msg):
    print(f"{Colors.RED}[ERROR]{Colors.END} {msg}")

# ============================================
# Main Functions
# ============================================

def load_vectorstore():
    """Load the ChromaDB vector store"""
    if not os.path.exists(CHROMA_PATH):
        print_error(f"ChromaDB not found at {CHROMA_PATH}")
        print_error("Run 'python scripts/build_rag.py' first to build the database.")
        sys.exit(1)
    
    print_status(f"Loading vector store from {CHROMA_PATH}...")
    
    embeddings = OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )
    
    vectorstore = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME
    )
    
    # Get collection count
    count = vectorstore._collection.count()
    print_success(f"Loaded vector store with {count} documents")
    
    return vectorstore


def test_query(vectorstore, query: str, top_k: int = 3):
    """Run a test query and display results"""
    print("")
    print(f"{Colors.CYAN}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}Query:{Colors.END} {query}")
    print(f"{Colors.CYAN}{'='*60}{Colors.END}")
    
    # Perform similarity search with scores
    results = vectorstore.similarity_search_with_score(query, k=top_k)
    
    if not results:
        print(f"{Colors.YELLOW}No results found.{Colors.END}")
        return
    
    print(f"\n{Colors.GREEN}Top {len(results)} Results:{Colors.END}\n")
    
    for i, (doc, score) in enumerate(results, 1):
        source = doc.metadata.get('source_file', 'Unknown')
        page = doc.metadata.get('page', 'N/A')
        content = doc.page_content[:300].replace('\n', ' ')
        
        # Lower score = more similar for L2 distance
        print(f"{Colors.BOLD}[{i}] Source:{Colors.END} {source}, Page: {page}")
        print(f"    {Colors.BOLD}Score:{Colors.END} {score:.4f} (lower = more relevant)")
        print(f"    {Colors.BOLD}Content:{Colors.END}")
        print(f"    {content}...")
        print("")


def run_interactive_mode(vectorstore):
    """Run interactive query mode"""
    print("")
    print(f"{Colors.CYAN}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}Interactive Query Mode{Colors.END}")
    print(f"Type your queries below. Type 'quit' or 'exit' to stop.")
    print(f"{Colors.CYAN}{'='*60}{Colors.END}")
    
    while True:
        print("")
        try:
            query = input(f"{Colors.GREEN}Enter query:{Colors.END} ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            break
        
        if not query:
            continue
        
        if query.lower() in ['quit', 'exit', 'q']:
            print("Exiting...")
            break
        
        test_query(vectorstore, query)


# ============================================
# Main Entry Point
# ============================================

def main():
    print("")
    print("=" * 50)
    print("  Medical Diagnosis Chatbot - Test Retrieval")
    print("=" * 50)
    print("")
    
    # Load vector store
    vectorstore = load_vectorstore()
    
    # Check for command line argument
    if len(sys.argv) > 1:
        # Single query from command line
        query = " ".join(sys.argv[1:])
        test_query(vectorstore, query)
    else:
        # Run default test queries
        print_status("Running default test queries...")
        
        for query in DEFAULT_QUERIES:
            test_query(vectorstore, query, top_k=2)
        
        # Offer interactive mode
        print("")
        print("-" * 50)
        response = input("Enter interactive mode? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            run_interactive_mode(vectorstore)


if __name__ == "__main__":
    main()
