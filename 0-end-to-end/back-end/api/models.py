"""
Request and Response models for the API
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class QueryRequest(BaseModel):
    """Request model for query endpoints."""
    
    query: str = Field(..., description="The user query to process", min_length=1)
    system_message: Optional[str] = Field(None, description="Optional system message to guide the agent")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "Tell me about langsmith",
                "system_message": "You are a helpful technical assistant."
            }
        }


class QueryResponse(BaseModel):
    """Response model for direct query endpoint."""
    
    request_id: str = Field(..., description="Unique request identifier for tracing")
    query: str = Field(..., description="The original query")
    answer: str = Field(..., description="The generated answer")
    metadata: Dict[str, Any] = Field(..., description="Additional metadata about the response")
    timestamp: datetime = Field(..., description="Response timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "request_id": "req_abc123",
                "query": "Tell me about langsmith",
                "answer": "LangSmith is a platform for...",
                "metadata": {
                    "model": "gpt-4o",
                    "processing_time_ms": 1234,
                    "tools_used": ["document_search"]
                },
                "timestamp": "2025-12-11T10:30:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response model."""
    
    request_id: str = Field(..., description="Unique request identifier for tracing")
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Detailed error message")
    status_code: int = Field(..., description="HTTP status code")
    timestamp: datetime = Field(..., description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "request_id": "req_abc123",
                "error": "ValidationError",
                "message": "Query cannot be empty",
                "status_code": 400,
                "timestamp": "2025-12-11T10:30:00Z"
            }
        }


class HealthResponse(BaseModel):
    """Health check response model."""
    
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    agent_ready: bool = Field(..., description="Whether the agent is initialized and ready")
    timestamp: datetime = Field(..., description="Health check timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "0.1.0",
                "agent_ready": True,
                "timestamp": "2025-12-11T10:30:00Z"
            }
        }


class WebSocketMessage(BaseModel):
    """WebSocket message model for streaming."""
    
    type: str = Field(..., description="Message type: step, answer, error, complete")
    content: str = Field(..., description="Message content")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "type": "step",
                "content": "Searching documents...",
                "metadata": {"tool": "document_search"}
            }
        }
