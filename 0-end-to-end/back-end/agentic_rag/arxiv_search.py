"""
ArXiv search tool for Agentic RAG
"""

from langchain_community.tools import ArxivQueryRun
from langchain_community.utilities import ArxivAPIWrapper
from .config import Config


def create_arxiv_tool(config: Config):
    """
    Create and return the ArXiv search tool.
    
    Args:
        config: Configuration object containing settings
        
    Returns:
        ArXiv search tool instance
    """
    arxiv_wrapper = ArxivAPIWrapper(
        top_k_results=1,
        doc_content_chars_max=config.arxiv_max_chars
    )
    
    arxiv = ArxivQueryRun(api_wrapper=arxiv_wrapper)
    
    return arxiv
