"""
Database connection and session management using SQLAlchemy.
"""

import logging
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from .models import Base, ProductSequence
from .exceptions import DatabaseError
from .config import Config

logger = logging.getLogger(__name__)


class Database:
    """Manages SQLAlchemy database connections and sessions."""
    
    def __init__(self, db_path: str = None):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to the SQLite database file (optional, uses config if not provided)
        """
        self.db_path = db_path or Config.get_database_path()
        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            echo=False,
            connect_args={"check_same_thread": False}
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        self._init_schema()
        logger.info(f"Database initialized at {self.db_path}")
    
    @contextmanager
    def get_session(self) -> Session:
        """
        Context manager for database sessions.
        
        Yields:
            Session: SQLAlchemy session
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database error: {e}")
            raise DatabaseError(f"Database operation failed: {e}")
        finally:
            session.close()
    
    def _init_schema(self):
        """Initialize database schema."""
        try:
            # Create all tables
            Base.metadata.create_all(bind=self.engine)
            
            # Initialize product sequence if not exists
            with self.get_session() as session:
                sequence = session.query(ProductSequence).filter_by(id=1).first()
                if not sequence:
                    sequence = ProductSequence(id=1, next_value=1)
                    session.add(sequence)
                    session.commit()
            
            logger.info("Database schema initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize schema: {e}")
            raise DatabaseError(f"Schema initialization failed: {e}")
    
    def get_next_product_id(self) -> str:
        """
        Generate next sequential product ID.
        
        Returns:
            str: Product ID in format PROD-0001, PROD-0002, etc.
        """
        try:
            with self.get_session() as session:
                # Get and increment the next value
                sequence = session.query(ProductSequence).filter_by(id=1).with_for_update().first()
                
                if not sequence:
                    # Initialize if somehow missing
                    sequence = ProductSequence(id=1, next_value=1)
                    session.add(sequence)
                    session.commit()
                
                current_value = sequence.next_value
                sequence.next_value += 1
                session.commit()
                
                # Format as PROD-0001
                product_id = f"PROD-{current_value:04d}"
                logger.debug(f"Generated product ID: {product_id}")
                
                return product_id
        except Exception as e:
            logger.error(f"Failed to generate product ID: {e}")
            raise DatabaseError(f"Product ID generation failed: {e}")
