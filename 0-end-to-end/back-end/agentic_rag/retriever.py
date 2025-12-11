"""
RAG Retriever tool for Agentic RAG
"""

from typing import List
from langchain_community.document_loaders import WebBaseLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.tools.retriever import create_retriever_tool as lc_create_retriever_tool
from .config import Config


def create_retriever_tool(config: Config):
    """
    Create and return the retriever tool with vectorized documents from configured URLs.
    
    This function:
    1. Loads all URLs from the configuration
    2. Splits documents into chunks
    3. Creates a FAISS vector database
    4. Returns a retriever tool for querying
    
    Args:
        config: Configuration object containing URLs and chunking settings
        
    Returns:
        Retriever tool instance
        
    Raises:
        Exception: If document loading or vectorization fails
    """
    # Load URLs from configuration
    urls = config.load_urls()
    
    print(f"Loading and vectorizing {len(urls)} URL(s)...")
    
    # Load documents from all URLs
    all_docs = []
    for url in urls:
        try:
            loader = WebBaseLoader(url)
            docs = loader.load()
            all_docs.extend(docs)
            print(f"  ✓ Loaded: {url}")
        except Exception as e:
            print(f"  ✗ Failed to load {url}: {str(e)}")
    
    if not all_docs:
        raise ValueError("No documents were successfully loaded from the provided URLs")
    
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap
    )
    documents = text_splitter.split_documents(all_docs)
    print(f"Created {len(documents)} document chunks")
    
    # Create vector database
    print("Creating vector database...")
    vectordatabase = FAISS.from_documents(documents, OpenAIEmbeddings())
    retriever = vectordatabase.as_retriever()
    
    # Create retriever tool
    retriever_tool = lc_create_retriever_tool(
        retriever,
        "document_search",
        "Search for information in the loaded documents. "
        "Use this tool for any questions related to the content from the configured URLs."
    )
    
    print("✓ Retriever tool created successfully\n")
    
    return retriever_tool
