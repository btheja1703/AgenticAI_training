"""
Wikipedia search tool for Agentic RAG
"""

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from .config import Config


def create_wikipedia_tool(config: Config):
    """
    Create and return the Wikipedia search tool.
    
    Args:
        config: Configuration object containing settings
        
    Returns:
        Wikipedia search tool instance
    """
    api_wrapper = WikipediaAPIWrapper(
        top_k_results=1,
        doc_content_chars_max=config.wiki_max_chars
    )
    
    wiki = WikipediaQueryRun(
        name="WikipediaSearch",
        description=(
            "Use this tool when you want to analyze for information on Wikipedia "
            "by Terms, Keywords or any Topics."
        ),
        api_wrapper=api_wrapper
    )
    
    return wiki
