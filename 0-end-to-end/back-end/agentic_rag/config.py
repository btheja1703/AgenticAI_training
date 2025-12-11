"""
Configuration management for Agentic RAG
"""

import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv


class Config:
    """Configuration class for managing environment variables and settings."""
    
    def __init__(self, env_path: Optional[str] = None):
        """
        Initialize configuration by loading environment variables.
        
        Args:
            env_path: Path to .env file. If None, looks for .env in current directory.
        """
        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()
        
        # API Keys
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.serper_api_key = os.getenv("SERPER_API_KEY")
        
        # LLM Settings
        self.llm_model = os.getenv("LLM_MODEL", "gpt-4o")
        self.llm_temperature = float(os.getenv("LLM_TEMPERATURE", "0.1"))
        self.llm_max_tokens = int(os.getenv("LLM_MAX_TOKENS", "2000"))
        
        # URLs configuration
        self.urls_file = os.getenv("URLS_FILE", "urls.txt")
        
        # Vector store settings
        self.chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        
        # Tool settings
        self.wiki_max_chars = int(os.getenv("WIKI_MAX_CHARS", "1000"))
        self.arxiv_max_chars = int(os.getenv("ARXIV_MAX_CHARS", "1000"))
        
        self._validate()
    
    def _validate(self):
        """Validate required configuration."""
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required in .env file")
        if not self.serper_api_key:
            raise ValueError("SERPER_API_KEY is required in .env file")
    
    def load_urls(self) -> List[str]:
        """
        Load URLs from the configured URLs file.
        
        Returns:
            List of URLs to vectorize.
        
        Raises:
            FileNotFoundError: If URLs file doesn't exist.
        """
        urls_path = Path(self.urls_file)
        if not urls_path.exists():
            raise FileNotFoundError(f"URLs file not found: {self.urls_file}")
        
        with open(urls_path, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        if not urls:
            raise ValueError(f"No valid URLs found in {self.urls_file}")
        
        return urls
    
    def __repr__(self):
        """String representation of config (hiding sensitive data)."""
        return (
            f"Config(model={self.llm_model}, "
            f"temperature={self.llm_temperature}, "
            f"max_tokens={self.llm_max_tokens}, "
            f"urls_file={self.urls_file})"
        )
