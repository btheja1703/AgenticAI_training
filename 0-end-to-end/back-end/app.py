"""
FastAPI application for Agentic RAG REST API
"""

import uuid
from datetime import datetime
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from agentic_rag import Config, create_agent, run_agent, stream_agent
from api.models import QueryRequest, QueryResponse, ErrorResponse, HealthResponse, WebSocketMessage
from api.metrics import metrics
from api.logging_config import setup_logging, get_logger
import os
import time


# Global variables
agent_executor = None
config = None
logger = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    global agent_executor, config, logger
    
    # Startup
    log_level = os.getenv("LOG_LEVEL", "INFO")
    logger = setup_logging(log_level)
    logger.info("Starting Agentic RAG API...")
    
    try:
        # Initialize configuration
        logger.info("Loading configuration...")
        config = Config()
        logger.info("Configuration loaded successfully")
        
        # Create agent (eager loading with vectorization)
        logger.info("Initializing agent (this may take a moment)...")
        start_time = time.time()
        agent_executor = create_agent(config)
        init_time = time.time() - start_time
        
        logger.info(f"Agent initialized successfully in {init_time:.2f}s")
        metrics.set_agent_ready(True)
        
    except Exception as e:
        logger.error(f"Failed to initialize agent: {str(e)}")
        metrics.set_agent_ready(False)
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Agentic RAG API...")
    metrics.set_agent_ready(False)


# Create FastAPI app
app = FastAPI(
    title="Agentic RAG API",
    description="REST API for Agentic Retrieval-Augmented Generation with multiple tools",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def generate_request_id() -> str:
    """Generate a unique request ID."""
    return f"req_{uuid.uuid4().hex[:12]}"


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware to log all requests and track metrics."""
    request_id = generate_request_id()
    request.state.request_id = request_id
    
    endpoint = request.url.path
    method = request.method
    
    logger.info(f"[{request_id}] {method} {endpoint} - Started")
    
    # Start metrics tracking
    start_time = metrics.start_request(request_id, endpoint)
    
    try:
        response = await call_next(request)
        status = response.status_code
        
        # Track successful request
        metrics.track_request(endpoint, method, status)
        
        duration = time.time() - start_time
        logger.info(f"[{request_id}] {method} {endpoint} - {status} - {duration:.3f}s")
        
        return response
        
    except Exception as e:
        # Track error
        metrics.track_error(type(e).__name__)
        logger.error(f"[{request_id}] {method} {endpoint} - Error: {str(e)}")
        raise
        
    finally:
        # End metrics tracking
        metrics.end_request(request_id, endpoint)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns service health status and agent readiness.
    """
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        agent_ready=agent_executor is not None,
        timestamp=datetime.utcnow()
    )


@app.get("/metrics", tags=["Monitoring"])
async def get_metrics():
    """
    Prometheus metrics endpoint.
    
    Returns metrics in Prometheus text format.
    """
    metrics_data = metrics.generate_metrics()
    return Response(
        content=metrics_data,
        media_type=metrics.get_content_type()
    )


@app.post("/query", response_model=QueryResponse, tags=["Query"])
async def query_endpoint(request: QueryRequest, req: Request):
    """
    Direct query endpoint with complete response.
    
    Processes the query and returns the complete answer in one response.
    """
    request_id = req.state.request_id
    
    if agent_executor is None:
        logger.error(f"[{request_id}] Agent not initialized")
        raise HTTPException(
            status_code=503,
            detail="Agent not initialized. Please try again later."
        )
    
    try:
        logger.info(f"[{request_id}] Processing query: {request.query[:100]}...")
        
        start_time = time.time()
        
        # Run agent
        response = run_agent(
            agent_executor,
            request.query,
            system_message=request.system_message
        )
        
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Extract answer from response
        messages = response.get("messages", [])
        answer = messages[-1].content if messages else "No response generated"
        
        # Extract tools used (if available in response)
        tools_used = []
        for msg in messages:
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                for tool_call in msg.tool_calls:
                    tool_name = tool_call.get('name', 'unknown')
                    tools_used.append(tool_name)
                    metrics.track_tool_usage(tool_name)
        
        logger.info(f"[{request_id}] Query processed successfully in {processing_time:.2f}ms")
        
        return QueryResponse(
            request_id=request_id,
            query=request.query,
            answer=answer,
            metadata={
                "model": config.llm_model,
                "processing_time_ms": round(processing_time, 2),
                "tools_used": list(set(tools_used))
            },
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"[{request_id}] Error processing query: {str(e)}")
        metrics.track_error(type(e).__name__)
        
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.websocket("/ws/query")
async def websocket_query_endpoint(websocket: WebSocket):
    """
    WebSocket streaming query endpoint.
    
    Processes the query and streams step-by-step updates.
    Connection closes automatically after response completes.
    """
    request_id = generate_request_id()
    await websocket.accept()
    
    logger.info(f"[{request_id}] WebSocket connection established")
    
    if agent_executor is None:
        error_msg = WebSocketMessage(
            type="error",
            content="Agent not initialized. Please try again later.",
            metadata={"request_id": request_id}
        )
        await websocket.send_json(error_msg.dict())
        await websocket.close()
        return
    
    try:
        # Receive query from client
        data = await websocket.receive_json()
        query = data.get("query")
        system_message = data.get("system_message")
        
        if not query:
            error_msg = WebSocketMessage(
                type="error",
                content="Query is required",
                metadata={"request_id": request_id}
            )
            await websocket.send_json(error_msg.dict())
            await websocket.close()
            return
        
        logger.info(f"[{request_id}] WebSocket query received: {query[:100]}...")
        
        # Start streaming response
        start_time = time.time()
        step_count = 0
        tools_used = set()
        
        for chunk in stream_agent(agent_executor, query, system_message=system_message):
            step_count += 1
            
            # Extract information from chunk
            chunk_str = str(chunk)
            
            # Detect tool usage
            if "tool_calls" in chunk_str.lower():
                msg = WebSocketMessage(
                    type="step",
                    content=f"Step {step_count}: Selecting and calling tools...",
                    metadata={"request_id": request_id, "step": step_count}
                )
                await websocket.send_json(msg.dict())
            
            # Detect agent messages
            elif "agent" in chunk_str.lower():
                # Extract tool names if present
                for tool_name in ["document_search", "GoogleSearch", "WikipediaSearch", "arxiv"]:
                    if tool_name.lower() in chunk_str.lower():
                        tools_used.add(tool_name)
                        metrics.track_tool_usage(tool_name)
                
                msg = WebSocketMessage(
                    type="step",
                    content=f"Step {step_count}: Agent processing...",
                    metadata={"request_id": request_id, "step": step_count}
                )
                await websocket.send_json(msg.dict())
            
            # Send chunk content
            else:
                msg = WebSocketMessage(
                    type="step",
                    content=chunk_str,
                    metadata={"request_id": request_id, "step": step_count}
                )
                await websocket.send_json(msg.dict())
        
        processing_time = (time.time() - start_time) * 1000
        
        # Send completion message
        complete_msg = WebSocketMessage(
            type="complete",
            content="Query processing completed",
            metadata={
                "request_id": request_id,
                "processing_time_ms": round(processing_time, 2),
                "total_steps": step_count,
                "tools_used": list(tools_used)
            }
        )
        await websocket.send_json(complete_msg.dict())
        
        logger.info(f"[{request_id}] WebSocket query completed in {processing_time:.2f}ms")
        
    except WebSocketDisconnect:
        logger.info(f"[{request_id}] WebSocket disconnected by client")
    
    except Exception as e:
        logger.error(f"[{request_id}] WebSocket error: {str(e)}")
        metrics.track_error(type(e).__name__)
        
        error_msg = WebSocketMessage(
            type="error",
            content=f"Error processing query: {str(e)}",
            metadata={"request_id": request_id}
        )
        
        try:
            await websocket.send_json(error_msg.dict())
        except:
            pass
    
    finally:
        # Always close the connection
        try:
            await websocket.close()
            logger.info(f"[{request_id}] WebSocket connection closed")
        except:
            pass


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom exception handler for HTTP exceptions."""
    request_id = getattr(request.state, "request_id", "unknown")
    
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            request_id=request_id,
            error=exc.__class__.__name__,
            message=exc.detail,
            status_code=exc.status_code,
            timestamp=datetime.utcnow()
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Custom exception handler for general exceptions."""
    request_id = getattr(request.state, "request_id", "unknown")
    
    logger.error(f"[{request_id}] Unhandled exception: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            request_id=request_id,
            error=exc.__class__.__name__,
            message=str(exc),
            status_code=500,
            timestamp=datetime.utcnow()
        ).dict()
    )


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", "55000"))
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=False,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
