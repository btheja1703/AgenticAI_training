"""
Prometheus metrics for the API
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import time
from typing import Dict
from collections import defaultdict


class MetricsCollector:
    """Centralized metrics collector for Prometheus."""
    
    def __init__(self):
        # Request counters
        self.request_count = Counter(
            'agentic_rag_requests_total',
            'Total number of requests',
            ['endpoint', 'method', 'status']
        )
        
        # Response time histogram
        self.response_time = Histogram(
            'agentic_rag_response_time_seconds',
            'Response time in seconds',
            ['endpoint']
        )
        
        # Active requests gauge
        self.active_requests = Gauge(
            'agentic_rag_active_requests',
            'Number of requests currently being processed',
            ['endpoint']
        )
        
        # Error counter
        self.error_count = Counter(
            'agentic_rag_errors_total',
            'Total number of errors',
            ['error_type']
        )
        
        # Agent status gauge
        self.agent_ready = Gauge(
            'agentic_rag_agent_ready',
            'Whether the agent is initialized and ready (1 = ready, 0 = not ready)'
        )
        
        # Tool usage counter
        self.tool_usage = Counter(
            'agentic_rag_tool_usage_total',
            'Number of times each tool was used',
            ['tool_name']
        )
        
        # Vector database size
        self.vector_db_size = Gauge(
            'agentic_rag_vector_db_documents',
            'Number of documents in vector database'
        )
        
        # Request timing tracking
        self._request_timings: Dict[str, float] = {}
    
    def track_request(self, endpoint: str, method: str, status: int):
        """Track a completed request."""
        self.request_count.labels(endpoint=endpoint, method=method, status=status).inc()
    
    def start_request(self, request_id: str, endpoint: str) -> float:
        """Start tracking request timing."""
        start_time = time.time()
        self._request_timings[request_id] = start_time
        self.active_requests.labels(endpoint=endpoint).inc()
        return start_time
    
    def end_request(self, request_id: str, endpoint: str):
        """End tracking request timing."""
        if request_id in self._request_timings:
            duration = time.time() - self._request_timings[request_id]
            self.response_time.labels(endpoint=endpoint).observe(duration)
            del self._request_timings[request_id]
        self.active_requests.labels(endpoint=endpoint).dec()
    
    def track_error(self, error_type: str):
        """Track an error occurrence."""
        self.error_count.labels(error_type=error_type).inc()
    
    def set_agent_ready(self, ready: bool):
        """Set agent readiness status."""
        self.agent_ready.set(1 if ready else 0)
    
    def track_tool_usage(self, tool_name: str):
        """Track tool usage."""
        self.tool_usage.labels(tool_name=tool_name).inc()
    
    def set_vector_db_size(self, size: int):
        """Set vector database document count."""
        self.vector_db_size.set(size)
    
    def generate_metrics(self) -> bytes:
        """Generate Prometheus metrics in text format."""
        return generate_latest()
    
    def get_content_type(self) -> str:
        """Get Prometheus metrics content type."""
        return CONTENT_TYPE_LATEST


# Global metrics instance
metrics = MetricsCollector()
