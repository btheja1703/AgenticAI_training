"""
Google Search tool for Agentic RAG
"""

from langchain_core.tools import tool
from langchain_community.utilities import GoogleSerperAPIWrapper


@tool("GoogleSearch")
def google_search(query_string: str) -> str:
    """
    Useful to search for any kinds of information and
    when you need to search the internet for any kinds of information, use this tool.
    Prefer this tool when you search for long queries.
    Should not be used for Article search or Topic Search.
    
    Args:
        query_string: The search query to execute
        
    Returns:
        Search results as a string
    """
    search = GoogleSerperAPIWrapper()
    return search.run(query_string)


def create_google_search_tool():
    """
    Create and return the Google Search tool.
    
    Returns:
        Google search tool instance
    """
    return google_search
