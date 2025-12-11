"""
Agent creation and orchestration for Agentic RAG
"""

from typing import Dict, Any, Generator
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage

from .config import Config
from .google_search import create_google_search_tool
from .wikipedia_search import create_wikipedia_tool
from .arxiv_search import create_arxiv_tool
from .retriever import create_retriever_tool


def create_agent(config: Config):
    """
    Create and return an agentic RAG system with all configured tools.
    
    This function:
    1. Initializes the LLM with configured settings
    2. Creates all tools (Google Search, Wikipedia, ArXiv, Retriever)
    3. Assembles them into a ReAct agent
    
    Args:
        config: Configuration object containing all settings
        
    Returns:
        Configured agent executor ready for queries
    """
    print("Initializing Agentic RAG system...")
    
    # Initialize LLM
    llm = ChatOpenAI(
        model=config.llm_model,
        max_tokens=config.llm_max_tokens,
        temperature=config.llm_temperature,
        openai_api_key=config.openai_api_key
    )
    print(f"✓ LLM initialized: {config.llm_model}")
    
    # Create all tools
    print("\nCreating tools...")
    google_tool = create_google_search_tool()
    print("✓ Google Search tool created")
    
    wiki_tool = create_wikipedia_tool(config)
    print("✓ Wikipedia tool created")
    
    arxiv_tool = create_arxiv_tool(config)
    print("✓ ArXiv tool created")
    
    # Create retriever tool (this will load and vectorize URLs)
    print()
    retriever_tool = create_retriever_tool(config)
    
    # Assemble all tools
    tools = [arxiv_tool, google_tool, wiki_tool, retriever_tool]
    
    # Create agent
    print("Creating ReAct agent...")
    agent_executor = create_react_agent(llm, tools=tools)
    print("✓ Agent created successfully!\n")
    
    return agent_executor


def run_agent(agent_executor, query: str, system_message: str = None) -> Dict[str, Any]:
    """
    Run the agent with a single query and return the complete response.
    
    Args:
        agent_executor: The agent executor instance
        query: The user query to process
        system_message: Optional system message to guide the agent
        
    Returns:
        Dictionary containing the agent's response
    """
    messages = []
    
    if system_message:
        messages.append(SystemMessage(content=system_message))
    
    messages.append(HumanMessage(content=query))
    
    response = agent_executor.invoke({"messages": messages})
    
    return response


def stream_agent(agent_executor, query: str, system_message: str = None) -> Generator[Dict[str, Any], None, None]:
    """
    Stream the agent's response as it processes the query.
    
    Args:
        agent_executor: The agent executor instance
        query: The user query to process
        system_message: Optional system message to guide the agent
        
    Yields:
        Dictionary chunks of the agent's response
    """
    messages = []
    
    if system_message:
        messages.append(SystemMessage(content=system_message))
    
    messages.append(HumanMessage(content=query))
    
    for chunk in agent_executor.stream({"messages": messages}):
        yield chunk
