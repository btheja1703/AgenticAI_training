"""
Logging configuration for the API
"""

import logging
import sys
from typing import Optional


def setup_logging(log_level: str = "INFO", request_id: Optional[str] = None) -> logging.Logger:
    """
    Setup and configure logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        request_id: Optional request ID for context
        
    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger("agentic_rag_api")
    
    # Set level
    level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(level)
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Create formatter with request ID support
    if request_id:
        formatter = logging.Formatter(
            f'%(asctime)s - %(name)s - [{request_id}] - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


def get_logger(request_id: Optional[str] = None) -> logging.Logger:
    """
    Get or create a logger instance.
    
    Args:
        request_id: Optional request ID for context
        
    Returns:
        Logger instance
    """
    logger = logging.getLogger("agentic_rag_api")
    
    # If logger is not configured, set it up with default INFO level
    if not logger.handlers:
        setup_logging("INFO", request_id)
    
    return logger
