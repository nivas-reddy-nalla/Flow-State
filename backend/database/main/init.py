"""Database initialization and migration utilities for FlowState."""

import os
from datetime import datetime
from typing import Optional

from database.main.connection import get_db_manager, DatabaseManager
from database.main.models import Base, Activity, ActivitySession, ActivityType
from database.main.repository import ActivityRepository
from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


def initialize_database(force_recreate: bool = False) -> bool:
    """Initialize the database with all tables.
    
    Args:
        force_recreate: If True, drop existing tables and recreate them
        
    Returns:
        True if initialization successful, False otherwise
    """
    try:
        logger.info("Initializing FlowState database...")
        
        db_manager = get_db_manager()
        
        # Test connection first
        if not db_manager.test_connection():
            logger.error("Cannot connect to database")
            return False
        
        if force_recreate:
            logger.warning("Force recreating database tables...")
            db_manager.drop_tables()
        
        # Create all tables
        db_manager.create_tables()
        
        # Verify tables were created
        db_info = db_manager.get_database_info()
        logger.info(f"Database initialization complete. Tables: {db_info.get('tables', [])}")
        
        return True
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False


def verify_database_schema() -> bool:
    """Verify that all required tables exist with correct schema.
    
    Returns:
        True if schema is valid, False otherwise
    """
    try:
        logger.info("Verifying database schema...")
        
        db_manager = get_db_manager()
        db_info = db_manager.get_database_info()
        
        required_tables = ['activities', 'activity_sessions']
        existing_tables = db_info.get('tables', [])
        
        missing_tables = [table for table in required_tables if table not in existing_tables]
        
        if missing_tables:
            logger.error(f"Missing required tables: {missing_tables}")
            return False
        
        logger.info("Database schema verification successful")
        return True
        
    except Exception as e:
        logger.error(f"Database schema verification failed: {e}")
        return False


def create_sample_data() -> bool:
    """Create sample activities for testing and demonstration.
    
    Returns:
        True if sample data created successfully, False otherwise
    """
    try:
        logger.info("Creating sample data...")
        
        from datetime import datetime, timedelta
        
        repo = ActivityRepository()
        
        # Sample activities
        sample_activities = [
            {
                'title': 'Reading Python Documentation',
                'description': 'Learning about SQLAlchemy ORM patterns and best practices',
                'activity_type': ActivityType.LEARNING,
                'raw_text': 'SQLAlchemy Documentation - ORM Tutorial...',
                'window_title': 'SQLAlchemy Documentation - Browser',
                'application_name': 'Chrome',
                'timestamp': datetime.utcnow() - timedelta(hours=2),
                'confidence_score': 0.95,
                'processing_time': 1.2,
                'llm_model': 'llama2',
                'tags': 'python,sqlalchemy,orm,documentation'
            },
            {
                'title': 'Fixing Database Connection Bug',
                'description': 'Solving an issue with database connection pooling in production',
                'activity_type': ActivityType.SOLVING,
                'raw_text': 'ERROR: Connection pool limit reached...',
                'window_title': 'Terminal - debug.log',
                'application_name': 'Terminal',
                'timestamp': datetime.utcnow() - timedelta(hours=1),
                'confidence_score': 0.87,
                'processing_time': 2.1,
                'llm_model': 'llama2',
                'tags': 'debugging,database,production,error'
            },
            {
                'title': 'Project Status Meeting',
                'description': 'Viewing team progress and milestone updates in project dashboard',
                'activity_type': ActivityType.VIEWING,
                'raw_text': 'Project Dashboard - Sprint 3 Progress: 85% complete...',
                'window_title': 'Project Dashboard - FlowState',
                'application_name': 'Browser',
                'timestamp': datetime.utcnow() - timedelta(minutes=30),
                'confidence_score': 0.78,
                'processing_time': 0.8,
                'llm_model': 'llama2',
                'tags': 'meeting,project,dashboard,progress'
            },
            {
                'title': 'Database Module Implementation',
                'description': 'Successfully implementing the database layer for FlowState application',
                'activity_type': ActivityType.ACHIEVING,
                'raw_text': 'All tests passing... Database module implementation complete',
                'window_title': 'VS Code - database/main/repository.py',
                'application_name': 'Visual Studio Code',
                'timestamp': datetime.utcnow() - timedelta(minutes=5),
                'confidence_score': 0.92,
                'processing_time': 1.5,
                'llm_model': 'llama2',
                'tags': 'achievement,database,implementation,success'
            }
        ]
        
        created_count = 0
        for activity_data in sample_activities:
            try:
                activity = repo.create(activity_data)
                created_count += 1
                logger.debug(f"Created sample activity: {activity.title}")
            except Exception as e:
                logger.warning(f"Failed to create sample activity: {e}")
        
        logger.info(f"Created {created_count} sample activities")
        return created_count > 0
        
    except Exception as e:
        logger.error(f"Failed to create sample data: {e}")
        return False


def get_database_status() -> dict:
    """Get comprehensive database status information.
    
    Returns:
        Dictionary containing database status and statistics
    """
    try:
        db_manager = get_db_manager()
        config = get_config()
        
        # Basic database info
        status = {
            'database_type': config.get('database.type', 'unknown'),
            'database_path': config.get('database.path', 'unknown'),
            'connection_status': 'unknown',
            'schema_valid': False,
            'last_checked': datetime.utcnow().isoformat()
        }
        
        # Test connection
        if db_manager.test_connection():
            status['connection_status'] = 'connected'
            
            # Get database info
            db_info = db_manager.get_database_info()
            status.update(db_info)
            
            # Verify schema
            status['schema_valid'] = verify_database_schema()
            
            # Get activity statistics
            if status['schema_valid']:
                repo = ActivityRepository()
                stats = repo.get_statistics()
                status['activity_statistics'] = stats
        else:
            status['connection_status'] = 'failed'
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting database status: {e}")
        return {
            'connection_status': 'error',
            'error': str(e),
            'last_checked': datetime.utcnow().isoformat()
        }


def reset_database() -> bool:
    """Reset the database by dropping and recreating all tables.
    
    WARNING: This will delete ALL data!
    
    Returns:
        True if reset successful, False otherwise
    """
    try:
        logger.warning("Resetting database - ALL DATA WILL BE LOST!")
        
        # Initialize with force recreate
        success = initialize_database(force_recreate=True)
        
        if success:
            logger.info("Database reset completed successfully")
        else:
            logger.error("Database reset failed")
        
        return success
        
    except Exception as e:
        logger.error(f"Database reset failed: {e}")
        return False


def backup_database(backup_path: Optional[str] = None) -> bool:
    """Create a backup of the database.
    
    Args:
        backup_path: Path where to store the backup. If None, uses default path.
        
    Returns:
        True if backup successful, False otherwise
    """
    try:
        config = get_config()
        db_type = config.get('database.type', 'sqlite')
        
        if db_type != 'sqlite':
            logger.error(f"Backup not implemented for database type: {db_type}")
            return False
        
        import shutil
        from datetime import datetime
        
        # Source database path
        source_db = config.get('database.path', 'flowstate.db')
        if not os.path.exists(source_db):
            logger.error(f"Source database not found: {source_db}")
            return False
        
        # Backup path
        if backup_path is None:
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            backup_path = f"flowstate_backup_{timestamp}.db"
        
        # Create backup
        logger.info(f"Creating database backup: {backup_path}")
        shutil.copy2(source_db, backup_path)
        
        # Verify backup
        if os.path.exists(backup_path) and os.path.getsize(backup_path) > 0:
            logger.info(f"Database backup created successfully: {backup_path}")
            return True
        else:
            logger.error("Backup verification failed")
            return False
        
    except Exception as e:
        logger.error(f"Database backup failed: {e}")
        return False


if __name__ == "__main__":
    # Command-line interface for database operations
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m database.main.init <command>")
        print("Commands: init, verify, sample, status, reset, backup")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == 'init':
        success = initialize_database()
        sys.exit(0 if success else 1)
    elif command == 'verify':
        success = verify_database_schema()
        sys.exit(0 if success else 1)
    elif command == 'sample':
        success = create_sample_data()
        sys.exit(0 if success else 1)
    elif command == 'status':
        status = get_database_status()
        import json
        print(json.dumps(status, indent=2))
        sys.exit(0)
    elif command == 'reset':
        success = reset_database()
        sys.exit(0 if success else 1)
    elif command == 'backup':
        backup_path = sys.argv[2] if len(sys.argv) > 2 else None
        success = backup_database(backup_path)
        sys.exit(0 if success else 1)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1) 