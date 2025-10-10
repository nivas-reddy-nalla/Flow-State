"""Integration tests for database functionality."""

import pytest
import tempfile
import os
from datetime import datetime, timedelta

from database.main import (
    initialize_database,
    verify_database_schema,
    create_sample_data,
    get_database_status,
    reset_database,
    ActivityRepository,
    ActivityType,
    Activity,
    get_db_manager
)
from main.config_loader import get_config


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    # Create temporary database file
    temp_fd, temp_path = tempfile.mkstemp(suffix='.db')
    os.close(temp_fd)
    
    # Override config for testing
    config = get_config()
    original_path = config.get('database.path')
    config._config['database']['path'] = temp_path
    
    yield temp_path
    
    # Cleanup
    config._config['database']['path'] = original_path
    if os.path.exists(temp_path):
        os.unlink(temp_path)
    
    # Reset database manager
    db_manager = get_db_manager()
    if db_manager._engine:
        db_manager.close()


class TestDatabaseIntegration:
    """Test database integration functionality."""
    
    def test_database_initialization(self, temp_db):
        """Test complete database initialization."""
        # Initialize database
        assert initialize_database() is True
        
        # Verify schema
        assert verify_database_schema() is True
        
        # Check database status
        status = get_database_status()
        assert status['connection_status'] == 'connected'
        assert status['schema_valid'] is True
        assert 'activities' in status['tables']
        assert 'activity_sessions' in status['tables']
    
    def test_database_reset(self, temp_db):
        """Test database reset functionality."""
        # Initialize and add some data
        assert initialize_database() is True
        assert create_sample_data() is True
        
        # Verify data exists
        repo = ActivityRepository()
        activities = repo.get_all()
        assert len(activities) > 0
        
        # Reset database
        assert reset_database() is True
        
        # Verify data is gone but schema exists
        activities = repo.get_all()
        assert len(activities) == 0
        assert verify_database_schema() is True
    
    def test_sample_data_creation(self, temp_db):
        """Test creating sample data."""
        assert initialize_database() is True
        assert create_sample_data() is True
        
        # Verify sample data was created
        repo = ActivityRepository()
        activities = repo.get_all()
        assert len(activities) > 0
        
        # Check that different activity types exist
        activity_types = {activity.activity_type for activity in activities}
        assert len(activity_types) > 1
        
        # Verify statistics
        stats = repo.get_statistics()
        assert stats['total_activities'] > 0
        assert any(count > 0 for count in stats['activity_type_counts'].values())
    
    def test_crud_operations(self, temp_db):
        """Test complete CRUD operations on activities."""
        assert initialize_database() is True
        
        repo = ActivityRepository()
        
        # CREATE
        activity_data = {
            'title': 'Integration Test Activity',
            'description': 'Testing CRUD operations',
            'activity_type': ActivityType.LEARNING,
            'timestamp': datetime.utcnow(),
            'confidence_score': 0.95,
            'processing_time': 1.5,
            'llm_model': 'test-model',
            'tags': 'integration,test,crud'
        }
        
        created_activity = repo.create(activity_data)
        assert created_activity.id is not None
        assert created_activity.title == 'Integration Test Activity'
        assert created_activity.activity_type == ActivityType.LEARNING
        
        # READ
        retrieved_activity = repo.get_by_id(created_activity.id)
        assert retrieved_activity is not None
        assert retrieved_activity.title == 'Integration Test Activity'
        
        # UPDATE
        updated_activity = repo.update(created_activity.id, {
            'title': 'Updated Integration Test Activity',
            'description': 'Updated description'
        })
        assert updated_activity is not None
        assert updated_activity.title == 'Updated Integration Test Activity'
        assert updated_activity.description == 'Updated description'
        assert updated_activity.updated_at is not None
        
        # DELETE
        delete_result = repo.delete(created_activity.id)
        assert delete_result is True
        
        # Verify deletion
        deleted_activity = repo.get_by_id(created_activity.id)
        assert deleted_activity is None
    
    def test_search_functionality(self, temp_db):
        """Test activity search functionality."""
        assert initialize_database() is True
        assert create_sample_data() is True
        
        repo = ActivityRepository()
        
        # Search by title content
        results = repo.search("Database")
        assert len(results) > 0
        assert any("Database" in activity.title for activity in results)
        
        # Search by description content
        results = repo.search("implementing")
        assert len(results) > 0
        
        # Search with limit
        results = repo.search("test", limit=2)
        assert len(results) <= 2
        
        # Search for non-existent term
        results = repo.search("nonexistentterm12345")
        assert len(results) == 0
    
    def test_date_range_queries(self, temp_db):
        """Test date range query functionality."""
        assert initialize_database() is True
        
        repo = ActivityRepository()
        
        # Create activities with specific timestamps
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        week_ago = now - timedelta(days=7)
        
        # Create activities at different times
        for i, timestamp in enumerate([week_ago, yesterday, now]):
            repo.create({
                'title': f'Activity {i}',
                'description': f'Activity created at {timestamp}',
                'activity_type': ActivityType.LEARNING,
                'timestamp': timestamp
            })
        
        # Test date range queries
        recent_activities = repo.get_by_date_range(yesterday, now)
        assert len(recent_activities) >= 2  # yesterday and now
        
        week_activities = repo.get_by_date_range(week_ago, now)
        assert len(week_activities) >= 3  # all three
        
        # Test with activity type filtering
        learning_activities = repo.get_by_date_range(
            week_ago, now, [ActivityType.LEARNING]
        )
        assert len(learning_activities) >= 3
        assert all(activity.activity_type == ActivityType.LEARNING 
                  for activity in learning_activities)
    
    def test_activity_type_filtering(self, temp_db):
        """Test filtering activities by type."""
        assert initialize_database() is True
        
        repo = ActivityRepository()
        
        # Create activities of different types
        for activity_type in [ActivityType.LEARNING, ActivityType.SOLVING, ActivityType.VIEWING]:
            repo.create({
                'title': f'{activity_type.value.title()} Activity',
                'description': f'Activity of type {activity_type.value}',
                'activity_type': activity_type,
                'timestamp': datetime.utcnow()
            })
        
        # Test filtering by each type
        for activity_type in [ActivityType.LEARNING, ActivityType.SOLVING, ActivityType.VIEWING]:
            activities = repo.get_by_type(activity_type)
            assert len(activities) >= 1
            assert all(activity.activity_type == activity_type for activity in activities)
    
    def test_archive_functionality(self, temp_db):
        """Test activity archiving functionality."""
        assert initialize_database() is True
        
        repo = ActivityRepository()
        
        # Create test activity
        activity = repo.create({
            'title': 'Archive Test Activity',
            'description': 'Testing archive functionality',
            'activity_type': ActivityType.OTHER,
            'timestamp': datetime.utcnow()
        })
        
        # Verify it appears in normal queries
        all_activities = repo.get_all(include_archived=False)
        assert any(a.id == activity.id for a in all_activities)
        
        # Archive the activity
        assert repo.archive(activity.id) is True
        
        # Verify it's no longer in normal queries
        all_activities = repo.get_all(include_archived=False)
        assert not any(a.id == activity.id for a in all_activities)
        
        # Verify it appears when including archived
        all_activities = repo.get_all(include_archived=True)
        assert any(a.id == activity.id and a.is_archived for a in all_activities)
        
        # Unarchive and verify
        assert repo.unarchive(activity.id) is True
        all_activities = repo.get_all(include_archived=False)
        assert any(a.id == activity.id for a in all_activities)
    
    def test_statistics_generation(self, temp_db):
        """Test statistics generation."""
        assert initialize_database() is True
        assert create_sample_data() is True
        
        repo = ActivityRepository()
        stats = repo.get_statistics()
        
        # Verify required fields
        required_fields = [
            'total_activities', 'archived_activities', 'activity_type_counts',
            'last_24_hours', 'last_7_days', 'generated_at'
        ]
        for field in required_fields:
            assert field in stats
        
        # Verify data types
        assert isinstance(stats['total_activities'], int)
        assert isinstance(stats['activity_type_counts'], dict)
        assert isinstance(stats['last_24_hours'], int)
        assert isinstance(stats['last_7_days'], int)
        
        # Verify activity type counts
        for activity_type in ActivityType:
            assert activity_type.value in stats['activity_type_counts']
            assert isinstance(stats['activity_type_counts'][activity_type.value], int)
    
    def test_recent_activities(self, temp_db):
        """Test getting recent activities."""
        assert initialize_database() is True
        
        repo = ActivityRepository()
        
        # Create activities at different times
        now = datetime.utcnow()
        recent_time = now - timedelta(hours=1)
        old_time = now - timedelta(days=2)
        
        recent_activity = repo.create({
            'title': 'Recent Activity',
            'activity_type': ActivityType.LEARNING,
            'timestamp': recent_time
        })
        
        old_activity = repo.create({
            'title': 'Old Activity',
            'activity_type': ActivityType.LEARNING,
            'timestamp': old_time
        })
        
        # Get recent activities (last 6 hours)
        recent_activities = repo.get_recent_activities(hours=6, limit=10)
        
        # Should include recent but not old
        recent_ids = [a.id for a in recent_activities]
        assert recent_activity.id in recent_ids
        assert old_activity.id not in recent_ids
    
    def test_pagination(self, temp_db):
        """Test activity pagination."""
        assert initialize_database() is True
        
        repo = ActivityRepository()
        
        # Create multiple activities
        for i in range(10):
            repo.create({
                'title': f'Activity {i}',
                'activity_type': ActivityType.LEARNING,
                'timestamp': datetime.utcnow() + timedelta(seconds=i)  # Ensure different timestamps
            })
        
        # Test pagination
        page_1 = repo.get_all(limit=3, offset=0)
        page_2 = repo.get_all(limit=3, offset=3)
        page_3 = repo.get_all(limit=3, offset=6)
        
        assert len(page_1) == 3
        assert len(page_2) == 3
        assert len(page_3) == 3
        
        # Verify no overlap between pages
        page_1_ids = {a.id for a in page_1}
        page_2_ids = {a.id for a in page_2}
        page_3_ids = {a.id for a in page_3}
        
        assert len(page_1_ids & page_2_ids) == 0
        assert len(page_2_ids & page_3_ids) == 0
        assert len(page_1_ids & page_3_ids) == 0


class TestDatabaseErrors:
    """Test error handling in database operations."""
    
    def test_invalid_database_path(self):
        """Test handling of invalid database path."""
        config = get_config()
        original_path = config.get('database.path')
        
        # Set invalid path
        config._config['database']['path'] = '/invalid/path/database.db'
        
        try:
            # Should still work because SQLAlchemy creates directories
            result = initialize_database()
            # Depending on permissions, this might succeed or fail
            # We just verify it doesn't crash
            assert isinstance(result, bool)
        finally:
            config._config['database']['path'] = original_path 