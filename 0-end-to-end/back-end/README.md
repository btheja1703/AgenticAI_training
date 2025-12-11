# Agentic RAG Package

A modular implementation of an Agentic Retrieval-Augmented Generation (RAG) system using LangChain and LangGraph, exposed via REST API.

## Features

- **Multi-Tool Orchestration**: Integrates Google Search, Wikipedia, ArXiv, and custom document retrieval
- **Configurable RAG**: Load and vectorize multiple URLs for domain-specific knowledge
- **ReAct Agent**: Intelligent tool selection and reasoning
- **REST API**: FastAPI-based endpoints with OpenAPI/Swagger documentation
- **WebSocket Streaming**: Real-time streaming responses with step-by-step updates
- **Prometheus Metrics**: Built-in monitoring and observability
- **Docker Support**: Production-ready containerization with Alpine images
- **CORS Enabled**: Full cross-origin support
- **Request Tracing**: Unique request IDs for debugging and monitoring

## Installation

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your environment:
   - Edit `.env` and add your API keys:
     - `OPENAI_API_KEY`: Your OpenAI API key
     - `SERPER_API_KEY`: Your Google Serper API key
   
3. Configure URLs to vectorize:
   - Edit `urls.txt` and add URLs (one per line)

4. Run the API:
```bash
python app.py
```

The API will be available at `http://localhost:55000`

### Docker Deployment

1. Update `.env.docker` with your API keys

2. Build and run with Docker Compose:
```bash
docker-compose up -d
```

3. Check logs:
```bash
docker-compose logs -f
```

4. Stop the service:
```bash
docker-compose down
```

## API Endpoints

### Base URL
- **Local**: `http://localhost:55000`
- **Docker**: `http://localhost:55000`

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "agent_ready": true,
  "timestamp": "2025-12-11T10:30:00Z"
}
```

### Direct Query (Complete Response)
```http
POST /query
Content-Type: application/json

{
  "query": "Tell me about langsmith",
  "system_message": "You are a helpful assistant" // optional
}
```

**Response:**
```json
{
  "request_id": "req_abc123",
  "query": "Tell me about langsmith",
  "answer": "LangSmith is a platform for...",
  "metadata": {
    "model": "gpt-4o",
    "processing_time_ms": 1234.56,
    "tools_used": ["document_search"]
  },
  "timestamp": "2025-12-11T10:30:00Z"
}
```

### WebSocket Streaming Query
```javascript
const ws = new WebSocket('ws://localhost:55000/ws/query');

ws.onopen = () => {
  ws.send(JSON.stringify({
    query: "Tell me about langsmith",
    system_message: "You are a helpful assistant" // optional
  }));
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log(message);
  // Message types: "step", "complete", "error"
};
```

**Message Format:**
```json
{
  "type": "step",
  "content": "Step 1: Searching documents...",
  "metadata": {
    "request_id": "req_abc123",
    "step": 1
  }
}
```

### Metrics (Prometheus)
```http
GET /metrics
```

Returns Prometheus-compatible metrics including:
- Total requests by endpoint, method, and status
- Response times (histogram)
- Active requests (gauge)
- Error counts by type
- Tool usage statistics
- Agent readiness status

### API Documentation
- **Swagger UI**: `http://localhost:55000/docs`
- **ReDoc**: `http://localhost:55000/redoc`
- **OpenAPI JSON**: `http://localhost:55000/openapi.json`

## Usage Examples

### Python (requests)
```python
import requests

# Direct query
response = requests.post(
    "http://localhost:55000/query",
    json={"query": "Tell me about langsmith"}
)
print(response.json())
```

### cURL
```bash
# Direct query
curl -X POST http://localhost:55000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about langsmith"}'

# Health check
curl http://localhost:55000/health

# Metrics
curl http://localhost:55000/metrics
```

### Python (WebSocket)
```python
import asyncio
import websockets
import json

async def stream_query():
    uri = "ws://localhost:55000/ws/query"
    async with websockets.connect(uri) as websocket:
        # Send query
        await websocket.send(json.dumps({
            "query": "Tell me about langsmith"
        }))
        
        # Receive streaming responses
        async for message in websocket:
            data = json.loads(message)
            print(f"{data['type']}: {data['content']}")
            
            if data['type'] == 'complete':
                break

asyncio.run(stream_query())
```

## Project Structure

```
back-end/
├── agentic_rag/              # Core RAG package
│   ├── __init__.py
│   ├── config.py             # Configuration management
│   ├── agent.py              # Agent orchestration
│   ├── google_search.py      # Google Search tool
│   ├── wikipedia_search.py   # Wikipedia tool
│   ├── arxiv_search.py       # ArXiv tool
│   └── retriever.py          # RAG retriever tool
├── api/                      # FastAPI application
│   ├── __init__.py
│   ├── models.py             # Pydantic models
│   ├── metrics.py            # Prometheus metrics
│   └── logging_config.py     # Logging setup
├── app.py                    # FastAPI application entry point
├── main.py                   # CLI demo (optional)
├── .env                      # Local environment variables
├── .env.docker               # Docker environment variables
├── urls.txt                  # URLs to vectorize
├── requirements.txt          # Python dependencies
├── Dockerfile                # Alpine-based Docker image
├── docker-compose.yml        # Docker Compose configuration
├── .gitignore                # Git ignore rules
├── .dockerignore             # Docker ignore rules
├── LICENSE                   # MIT License
└── README.md                 # This file
```

## Configuration

### Environment Variables (.env)

```bash
# API Keys
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key

# LLM Configuration
LLM_MODEL=gpt-4o
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=2000

# URLs Configuration
URLS_FILE=urls.txt

# Vector Store Settings
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Tool Settings
WIKI_MAX_CHARS=1000
ARXIV_MAX_CHARS=1000

# API Configuration
API_PORT=55000
LOG_LEVEL=INFO
```

## Monitoring

### Prometheus Metrics

Access metrics at `http://localhost:55000/metrics`

Available metrics:
- `agentic_rag_requests_total` - Total requests (by endpoint, method, status)
- `agentic_rag_response_time_seconds` - Response time histogram
- `agentic_rag_active_requests` - Currently processing requests
- `agentic_rag_errors_total` - Error counts by type
- `agentic_rag_agent_ready` - Agent readiness status
- `agentic_rag_tool_usage_total` - Tool usage statistics
- `agentic_rag_vector_db_documents` - Vector database size

### Logging

Configure log level via `LOG_LEVEL` environment variable:
- `DEBUG` - Detailed debugging information
- `INFO` - General information (default)
- `WARNING` - Warning messages
- `ERROR` - Error messages only

All logs include request IDs for tracing.

## Docker

### Image Details
- **Name**: `mm-agentic-rag-back-end`
- **Base**: `python:3.12-alpine`
- **Port**: `55000`
- **User**: Non-root user `appuser`

### Volume Mounts
- `./urls.txt:/app/urls.txt:ro` - URLs configuration (read-only)
- `./logs:/app/logs` - Application logs

### Building Manually
```bash
docker build -t mm-agentic-rag-back-end .
```

### Running Manually
```bash
docker run -p 55000:55000 \
  --env-file .env.docker \
  -v $(pwd)/urls.txt:/app/urls.txt:ro \
  mm-agentic-rag-back-end
```

## Requirements

- Python 3.12+
- OpenAI API key
- Google Serper API key
- Docker & Docker Compose (for containerized deployment)

## License

MIT License - see [LICENSE](LICENSE) file for details

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed component diagrams and flow documentation.

## Notes

- URLs are vectorized **once** at startup (eager loading)
- The agent is initialized on application startup
- All endpoints support CORS from any origin
- WebSocket connections close automatically after response completion
- Request tracing via unique request IDs in all responses and logs

