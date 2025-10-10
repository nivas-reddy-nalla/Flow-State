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

# Note: Connection, repository, and init modules are imported on demand
# to avoid circular import issues. Use direct imports when needed:
#
# from database.main.connection import get_db_manager, db_session
# from database.main.repository import ActivityRepository
# from database.main.init import initialize_database

__all__ = [
    # Models
    'Base',
    'Activity',
    'ActivitySession',
    'ActivityType',
]
