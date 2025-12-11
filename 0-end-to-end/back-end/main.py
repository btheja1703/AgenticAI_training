"""
Main demonstration file for Agentic RAG package.

This script shows how to use the agentic_rag package programmatically.
"""

from agentic_rag import Config, create_agent, run_agent, stream_agent


def example_basic_query():
    """Example 1: Basic query with complete response."""
    print("=" * 80)
    print("EXAMPLE 1: Basic Query (Complete Response)")
    print("=" * 80)
    
    # Initialize configuration
    config = Config()
    
    # Create agent (this will load and vectorize URLs)
    agent = create_agent(config)
    
    # Run a query
    query = "Tell me about langsmith"
    print(f"\nQuery: {query}\n")
    
    response = run_agent(agent, query)
    
    # Extract the final answer
    messages = response.get("messages", [])
    if messages:
        final_message = messages[-1]
        print(f"Answer: {final_message.content}\n")
    
    return agent


def example_streaming_query(agent):
    """Example 2: Streaming query with real-time updates."""
    print("=" * 80)
    print("EXAMPLE 2: Streaming Query")
    print("=" * 80)
    
    query = "What are the key features of LangSmith?"
    print(f"\nQuery: {query}\n")
    print("Streaming response:\n")
    
    for chunk in stream_agent(agent, query):
        print(chunk)
        print("-" * 40)


def example_multiple_queries(agent):
    """Example 3: Multiple queries reusing the same agent."""
    print("=" * 80)
    print("EXAMPLE 3: Multiple Queries (Reusing Agent)")
    print("=" * 80)
    
    queries = [
        "Search Wikipedia for information about artificial intelligence",
        "Find recent papers on ArXiv about large language models",
        "What is LangChain used for?"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\nQuery {i}: {query}")
        response = run_agent(agent, query)
        messages = response.get("messages", [])
        if messages:
            final_message = messages[-1]
            print(f"Answer: {final_message.content[:200]}...")  # Print first 200 chars
        print()


def example_with_system_message(agent):
    """Example 4: Using system message to guide the agent."""
    print("=" * 80)
    print("EXAMPLE 4: Query with System Message")
    print("=" * 80)
    
    system_message = "You are a helpful assistant that provides concise, technical answers."
    query = "How do I trace my LangChain applications?"
    
    print(f"\nSystem Message: {system_message}")
    print(f"Query: {query}\n")
    
    response = run_agent(agent, query, system_message=system_message)
    messages = response.get("messages", [])
    if messages:
        final_message = messages[-1]
        print(f"Answer: {final_message.content}\n")


def main():
    """Main execution function."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "AGENTIC RAG DEMONSTRATION" + " " * 33 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")
    
    try:
        # Example 1: Create agent and run basic query
        # Note: The agent is created once and reused for efficiency
        agent = example_basic_query()
        
        print("\n" + "=" * 80 + "\n")
        
        # Example 2: Streaming query (uncomment to run)
        # example_streaming_query(agent)
        # print("\n" + "=" * 80 + "\n")
        
        # Example 3: Multiple queries (uncomment to run)
        # example_multiple_queries(agent)
        # print("\n" + "=" * 80 + "\n")
        
        # Example 4: Query with system message (uncomment to run)
        # example_with_system_message(agent)
        
        print("\n" + "=" * 80)
        print("✓ All examples completed successfully!")
        print("=" * 80 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}\n")
        raise


if __name__ == "__main__":
    main()
