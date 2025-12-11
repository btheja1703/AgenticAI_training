# Agentic RAG Architecture

## Sequence Diagram

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Config as config.py
    participant Agent as agent.py
    participant Google as google_search.py
    participant Wiki as wikipedia_search.py
    participant Arxiv as arxiv_search.py
    participant Retriever as retriever.py
    participant LangChain as LangChain/LangGraph
    participant LLM as OpenAI GPT-4o
    participant APIs as External APIs

    %% Initialization Phase
    Main->>Config: Config()
    Config->>Config: load_dotenv()
    Config->>Config: validate API keys
    Config-->>Main: config instance

    Main->>Agent: create_agent(config)
    
    %% LLM Initialization
    Agent->>LangChain: ChatOpenAI(model, tokens, temp)
    LangChain-->>Agent: llm instance
    
    %% Tool Creation Phase
    Agent->>Google: create_google_search_tool()
    Google-->>Agent: google_tool
    
    Agent->>Wiki: create_wikipedia_tool(config)
    Wiki->>LangChain: WikipediaAPIWrapper()
    LangChain-->>Wiki: api_wrapper
    Wiki->>LangChain: WikipediaQueryRun()
    LangChain-->>Wiki: wiki_tool
    Wiki-->>Agent: wiki_tool
    
    Agent->>Arxiv: create_arxiv_tool(config)
    Arxiv->>LangChain: ArxivAPIWrapper()
    LangChain-->>Arxiv: arxiv_wrapper
    Arxiv->>LangChain: ArxivQueryRun()
    LangChain-->>Arxiv: arxiv_tool
    Arxiv-->>Agent: arxiv_tool
    
    %% Retriever Creation (Vectorization)
    Agent->>Retriever: create_retriever_tool(config)
    Retriever->>Config: load_urls()
    Config-->>Retriever: list of URLs
    
    loop For each URL
        Retriever->>LangChain: WebBaseLoader(url)
        LangChain->>APIs: HTTP GET url
        APIs-->>LangChain: HTML content
        LangChain-->>Retriever: documents
    end
    
    Retriever->>LangChain: RecursiveCharacterTextSplitter()
    LangChain-->>Retriever: chunked documents
    
    Retriever->>LangChain: OpenAIEmbeddings()
    LangChain->>LLM: Generate embeddings
    LLM-->>LangChain: embeddings
    LangChain-->>Retriever: embeddings
    
    Retriever->>LangChain: FAISS.from_documents()
    LangChain-->>Retriever: vector database
    
    Retriever->>LangChain: create_retriever_tool()
    LangChain-->>Retriever: retriever_tool
    Retriever-->>Agent: retriever_tool
    
    %% Agent Assembly
    Agent->>LangChain: create_react_agent(llm, tools)
    LangChain-->>Agent: agent_executor
    Agent-->>Main: agent_executor
    
    %% Query Execution Phase
    Main->>Agent: run_agent(agent, query)
    Agent->>LangChain: agent_executor.invoke(messages)
    
    %% Agent Reasoning Loop
    loop ReAct Loop (Reason + Act)
        LangChain->>LLM: Process query with context
        LLM-->>LangChain: Reasoning + Tool selection
        
        alt Use Google Search
            LangChain->>Google: google_search(query)
            Google->>APIs: GoogleSerperAPIWrapper.run()
            APIs-->>Google: search results
            Google-->>LangChain: results
        else Use Wikipedia
            LangChain->>Wiki: wiki.run(query)
            Wiki->>APIs: Wikipedia API
            APIs-->>Wiki: wiki content
            Wiki-->>LangChain: results
        else Use ArXiv
            LangChain->>Arxiv: arxiv.run(query)
            Arxiv->>APIs: ArXiv API
            APIs-->>Arxiv: papers
            Arxiv-->>LangChain: results
        else Use Document Search
            LangChain->>Retriever: retriever.run(query)
            Retriever->>Retriever: Vector similarity search
            Retriever-->>LangChain: relevant chunks
        end
        
        LangChain->>LLM: Synthesize with tool results
        LLM-->>LangChain: Continue or Final answer
    end
    
    LangChain-->>Agent: response (messages)
    Agent-->>Main: response
    
    Main->>Main: Extract and display answer
```

## Component Flow

### 1. **Initialization** (One-time setup)
- `main.py` → Creates `Config` instance
- `Config` → Loads environment variables from `.env`
- `main.py` → Calls `create_agent(config)`

### 2. **Agent Creation** (One-time setup)
- `agent.py` → Initializes LLM (GPT-4o)
- `agent.py` → Creates 4 tools:
  - **Google Search** → Direct tool decorator
  - **Wikipedia** → Via LangChain wrapper
  - **ArXiv** → Via LangChain wrapper
  - **Retriever** → Loads URLs, vectorizes content (ONCE)
- `agent.py` → Assembles ReAct agent with all tools

### 3. **Query Execution** (Per query)
- `main.py` → Calls `run_agent(agent, query)`
- `agent.py` → Invokes agent with messages
- **ReAct Loop** (Iterative):
  - LLM reasons about the query
  - LLM selects appropriate tool(s)
  - Tool executes and returns results
  - LLM synthesizes information
  - Repeat until final answer

### 4. **Tool Execution** (On-demand)
Each tool is called only when the agent determines it's needed:
- **Google Search** → Live web search via Serper API
- **Wikipedia** → Wikipedia API lookup
- **ArXiv** → Academic paper search
- **Document Retriever** → Vector similarity search in pre-loaded docs

## Key Design Principles

1. **Single Vectorization**: URLs are loaded and vectorized only once during agent creation
2. **Agent Reusability**: Same agent instance can handle multiple queries
3. **Lazy Tool Execution**: Tools are only called when needed by the ReAct agent
4. **Modular Tools**: Each tool is independent and can be modified/replaced easily
5. **Config-Driven**: All settings externalized to `.env` and `urls.txt`

## Data Flow

```
.env → Config → Agent → [Tools] → ReAct Agent
                                       ↓
urls.txt → Retriever → Vector DB → ReAct Agent
                                       ↓
Query → run_agent() → LLM Reasoning → Tool Selection → Results → Answer
```
