"""
Configuration management for the product manager package.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration settings for the product manager."""
    
    # Database settings
    DATABASE_PATH = os.getenv("DATABASE_PATH", "db/electronic_products.db")
    
    # Logging settings
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/product_manager.log")
    
    @classmethod
    def get_database_path(cls) -> str:
        """Get the database file path, ensuring the directory exists."""
        db_path = cls.DATABASE_PATH
        # Create db directory if it doesn't exist
        db_dir = Path(db_path).parent
        if db_dir and str(db_dir) != '.':
            db_dir.mkdir(parents=True, exist_ok=True)
        return db_path
    
    @classmethod
    def get_log_level(cls) -> str:
        """Get the logging level."""
        return cls.LOG_LEVEL
    
    @classmethod
    def get_log_file(cls) -> str:
        """Get the log file path, ensuring the directory exists."""
        log_file = cls.LOG_FILE
        # Create logs directory if it doesn't exist
        log_dir = Path(log_file).parent
        if log_dir and str(log_dir) != '.':
            log_dir.mkdir(parents=True, exist_ok=True)
        return log_file
