"""Database module for FlowState application.

This module provides all database functionality including:
- SQLAlchemy models for activities and sessions
- Database connection and session management
- Repository pattern for CRUD operations
- Database initialization and migration utilities
"""

# Import models first (no dependencies)
from database.main.models import (
    Base,
    Activity,
    ActivitySession,
    ActivityType
)

# Import other database utilities
from database.main.connection import get_db_manager, db_session
from database.main.repository import ActivityRepository, ActivitySessionRepository
from database.main.init import initialize_database, verify_database_schema, get_database_status

__all__ = [
    # Models
    'Base',
    'Activity',
    'ActivitySession',
    'ActivityType',
    # Connection
    'get_db_manager',
    'db_session',
    # Repositories
    'ActivityRepository',
    'ActivitySessionRepository',
    # Initialization
    'initialize_database',
    'verify_database_schema',
    'get_database_status',
]
