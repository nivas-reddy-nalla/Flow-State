"""Database connection and session management for FlowState."""

import os
from contextlib import contextmanager
from typing import Generator, Optional

from sqlalchemy import create_engine, Engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from main.config_loader import get_config
from main.logger import get_logger
from database.main.models import Base

logger = get_logger(__name__)


class DatabaseManager:
    """Manages database connections and sessions."""
    
    def __init__(self):
        self.config = get_config()
        self._engine: Optional[Engine] = None
        self._session_factory: Optional[sessionmaker] = None
        
    @property
    def engine(self) -> Engine:
        """Get or create database engine."""
        if self._engine is None:
            self._create_engine()
        return self._engine
    
    @property
    def session_factory(self) -> sessionmaker:
        """Get or create session factory."""
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                bind=self.engine,
                autoflush=False,
                autocommit=False
            )
        return self._session_factory
    
    def _create_engine(self) -> None:
        """Create SQLAlchemy engine based on configuration."""
        db_type = self.config.get('database.type', 'sqlite')
        
        if db_type == 'sqlite':
            db_path = self.config.get('database.path', 'flowstate.db')
            
            # Use absolute path if relative path is provided
            if not os.path.isabs(db_path):
                db_path = os.path.abspath(db_path)
            
            # Ensure directory exists
            db_dir = os.path.dirname(db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
            
            database_url = f"sqlite:///{db_path}"
            
            # SQLite-specific engine options
            engine_kwargs = {
                'poolclass': StaticPool,
                'connect_args': {
                    'check_same_thread': False,  # Allow multi-threading
                    'timeout': 30,  # Connection timeout
                },
                'echo': self.config.get('database.echo', False),  # Log SQL queries
            }
            
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        logger.info(f"Creating database engine for {db_type} at {database_url}")
        self._engine = create_engine(database_url, **engine_kwargs)
    
    def create_tables(self) -> None:
        """Create all database tables."""
        logger.info("Creating database tables...")
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {e}")
            raise
    
    def drop_tables(self) -> None:
        """Drop all database tables. USE WITH CAUTION!"""
        logger.warning("Dropping all database tables...")
        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Error dropping database tables: {e}")
            raise
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.session_factory()
    
    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """Provide a transactional scope around a series of operations."""
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception as e:
            logger.error(f"Database session error: {e}")
            session.rollback()
            raise
        finally:
            session.close()
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            with self.session_scope() as session:
                # Simple query to test connection
                session.execute(text("SELECT 1"))
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def get_database_info(self) -> dict:
        """Get database information and statistics."""
        try:
            with self.session_scope() as session:
                # Get table information
                if self.config.get('database.type') == 'sqlite':
                    # SQLite-specific queries
                    tables_result = session.execute(
                        text("SELECT name FROM sqlite_master WHERE type='table'")
                    ).fetchall()
                    tables = [row[0] for row in tables_result]
                    
                    # Get database size
                    db_path = self.config.get('database.path', 'flowstate.db')
                    if os.path.exists(db_path):
                        db_size = os.path.getsize(db_path)
                    else:
                        db_size = 0
                    
                    info = {
                        'database_type': 'sqlite',
                        'database_path': db_path,
                        'database_size_bytes': db_size,
                        'tables': tables,
                        'connection_status': 'connected'
                    }
                    
                    # Get row counts for each table
                    for table in tables:
                        if table.startswith('sqlite_'):  # Skip system tables
                            continue
                        try:
                            count_result = session.execute(text(f"SELECT COUNT(*) FROM {table}")).fetchone()
                            info[f'{table}_count'] = count_result[0] if count_result else 0
                        except Exception as e:
                            logger.warning(f"Could not get count for table {table}: {e}")
                            info[f'{table}_count'] = 'unknown'
                    
                    return info
                    
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {
                'database_type': self.config.get('database.type', 'unknown'),
                'connection_status': 'error',
                'error': str(e)
            }
    
    def close(self) -> None:
        """Close database connections."""
        if self._engine:
            logger.info("Closing database engine")
            self._engine.dispose()
            self._engine = None
            self._session_factory = None


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
    """Get global database manager instance."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager


def get_db_session() -> Session:
    """Get a new database session."""
    return get_db_manager().get_session()


@contextmanager
def db_session() -> Generator[Session, None, None]:
    """Context manager for database sessions."""
    manager = get_db_manager()
    with manager.session_scope() as session:
        yield session 