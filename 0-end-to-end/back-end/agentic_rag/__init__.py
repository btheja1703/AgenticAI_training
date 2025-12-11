"""
Agentic RAG Package
A modular implementation of an Agentic Retrieval-Augmented Generation system.
"""

from .agent import create_agent, run_agent, stream_agent
from .config import Config

__version__ = "0.1.0"
__all__ = ["create_agent", "run_agent", "stream_agent", "Config"]
