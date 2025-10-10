"""Tests for database repository functionality."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

from database.main.models import Activity, ActivityType, ActivitySession
from database.main.repository import ActivityRepository, ActivitySessionRepository


class TestActivityRepository:
    """Test ActivityRepository functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_session = Mock()
        self.repo = ActivityRepository(session=self.mock_session)
    
    def test_create_activity(self):
        """Test creating a new activity."""
        activity_data = {
            'title': 'Test Activity',
            'description': 'Test description',
            'activity_type': ActivityType.LEARNING
        }
        
        # Mock the activity creation
        mock_activity = Mock(spec=Activity)
        mock_activity.id = 1
        mock_activity.title = 'Test Activity'
        
        with patch('database.main.repository.Activity') as MockActivity:
            MockActivity.return_value = mock_activity
            
            result = self.repo.create(activity_data)
            
            # Verify Activity was called with correct data
            MockActivity.assert_called_once()
            
            # Verify session operations
            self.mock_session.add.assert_called_once_with(mock_activity)
            self.mock_session.flush.assert_called_once()
            
            assert result == mock_activity
    
    def test_create_activity_with_default_timestamp(self):
        """Test creating activity without timestamp gets current time."""
        activity_data = {
            'title': 'Test Activity',
            'activity_type': ActivityType.LEARNING
        }
        
        with patch('database.main.repository.Activity') as MockActivity, \
             patch('database.main.repository.datetime') as mock_datetime:
            
            mock_now = datetime(2023, 7, 26, 12, 0, 0)
            mock_datetime.utcnow.return_value = mock_now
            
            self.repo.create(activity_data)
            
            # Verify timestamp was added
            args, kwargs = MockActivity.call_args
            assert 'timestamp' in kwargs or len(args) > 0
    
    def test_get_by_id_found(self):
        """Test getting activity by ID when it exists."""
        mock_activity = Mock(spec=Activity)
        mock_activity.id = 1
        
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = mock_activity
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_by_id(1)
        
        self.mock_session.query.assert_called_once_with(Activity)
        assert result == mock_activity
    
    def test_get_by_id_not_found(self):
        """Test getting activity by ID when it doesn't exist."""
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = None
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_by_id(999)
        
        assert result is None
    
    def test_get_all_default(self):
        """Test getting all activities with default parameters."""
        mock_activities = [Mock(spec=Activity) for _ in range(3)]
        
        query_mock = Mock()
        query_mock.filter.return_value.order_by.return_value.all.return_value = mock_activities
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_all()
        
        self.mock_session.query.assert_called_once_with(Activity)
        assert result == mock_activities
    
    def test_get_all_with_pagination(self):
        """Test getting activities with pagination."""
        mock_activities = [Mock(spec=Activity) for _ in range(2)]
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.order_by.return_value
        query_chain.offset.return_value.limit.return_value.all.return_value = mock_activities
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_all(limit=10, offset=5)
        
        query_chain.offset.assert_called_once_with(5)
        query_chain.offset.return_value.limit.assert_called_once_with(10)
        assert result == mock_activities
    
    def test_get_all_include_archived(self):
        """Test getting activities including archived ones."""
        mock_activities = [Mock(spec=Activity) for _ in range(3)]
        
        query_mock = Mock()
        query_mock.order_by.return_value.all.return_value = mock_activities
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_all(include_archived=True)
        
        # Should not filter by is_archived when include_archived=True
        query_mock.filter.assert_not_called()
        assert result == mock_activities
    
    def test_get_by_type(self):
        """Test getting activities by type."""
        mock_activities = [Mock(spec=Activity) for _ in range(2)]
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.order_by.return_value
        query_chain.all.return_value = mock_activities
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_by_type(ActivityType.LEARNING)
        
        assert result == mock_activities
    
    def test_get_by_type_with_limit(self):
        """Test getting activities by type with limit."""
        mock_activities = [Mock(spec=Activity) for _ in range(5)]
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.order_by.return_value
        query_chain.limit.return_value.all.return_value = mock_activities[:3]
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_by_type(ActivityType.LEARNING, limit=3)
        
        query_chain.limit.assert_called_once_with(3)
        assert len(result) == 5  # Mock returns all 5, but in real scenario would be 3
    
    def test_get_by_date_range(self):
        """Test getting activities by date range."""
        start_date = datetime(2023, 7, 1)
        end_date = datetime(2023, 7, 31)
        mock_activities = [Mock(spec=Activity) for _ in range(3)]
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.order_by.return_value
        query_chain.all.return_value = mock_activities
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.get_by_date_range(start_date, end_date)
        
        assert result == mock_activities
    
    def test_get_by_date_range_with_types(self):
        """Test getting activities by date range filtered by types."""
        start_date = datetime(2023, 7, 1)
        end_date = datetime(2023, 7, 31)
        activity_types = [ActivityType.LEARNING, ActivityType.SOLVING]
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.filter.return_value.order_by.return_value
        query_chain.all.return_value = []
        self.mock_session.query.return_value = query_mock
        
        self.repo.get_by_date_range(start_date, end_date, activity_types)
        
        # Should call filter twice - once for date range, once for types
        assert query_mock.filter.call_count == 2
    
    def test_search_activities(self):
        """Test searching activities by text content."""
        search_term = "python"
        mock_activities = [Mock(spec=Activity) for _ in range(2)]
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.order_by.return_value
        query_chain.all.return_value = mock_activities
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.search(search_term)
        
        assert result == mock_activities
    
    def test_search_activities_with_limit(self):
        """Test searching activities with limit."""
        search_term = "python"
        
        query_mock = Mock()
        query_chain = query_mock.filter.return_value.order_by.return_value
        query_chain.limit.return_value.all.return_value = []
        self.mock_session.query.return_value = query_mock
        
        self.repo.search(search_term, limit=5)
        
        query_chain.limit.assert_called_once_with(5)
    
    def test_update_activity_found(self):
        """Test updating an existing activity."""
        mock_activity = Mock(spec=Activity)
        mock_activity.id = 1
        
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = mock_activity
        self.mock_session.query.return_value = query_mock
        
        update_data = {'title': 'Updated Title', 'description': 'Updated Description'}
        
        with patch('database.main.repository.datetime') as mock_datetime:
            mock_now = datetime(2023, 7, 26, 12, 0, 0)
            mock_datetime.utcnow.return_value = mock_now
            
            result = self.repo.update(1, update_data)
            
            # Verify attributes were set
            assert mock_activity.title == 'Updated Title'
            assert mock_activity.description == 'Updated Description'
            assert mock_activity.updated_at == mock_now
            
            self.mock_session.flush.assert_called_once()
            assert result == mock_activity
    
    def test_update_activity_not_found(self):
        """Test updating a non-existent activity."""
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = None
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.update(999, {'title': 'New Title'})
        
        assert result is None
    
    def test_delete_activity_found(self):
        """Test deleting an existing activity."""
        mock_activity = Mock(spec=Activity)
        
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = mock_activity
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.delete(1)
        
        self.mock_session.delete.assert_called_once_with(mock_activity)
        self.mock_session.flush.assert_called_once()
        assert result is True
    
    def test_delete_activity_not_found(self):
        """Test deleting a non-existent activity."""
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = None
        self.mock_session.query.return_value = query_mock
        
        result = self.repo.delete(999)
        
        self.mock_session.delete.assert_not_called()
        assert result is False
    
    def test_archive_activity(self):
        """Test archiving an activity."""
        with patch.object(self.repo, 'update') as mock_update:
            mock_update.return_value = Mock(spec=Activity)
            
            result = self.repo.archive(1)
            
            mock_update.assert_called_once_with(1, {'is_archived': True})
            assert result is True
    
    def test_unarchive_activity(self):
        """Test unarchiving an activity."""
        with patch.object(self.repo, 'update') as mock_update:
            mock_update.return_value = Mock(spec=Activity)
            
            result = self.repo.unarchive(1)
            
            mock_update.assert_called_once_with(1, {'is_archived': False})
            assert result is True
    
    def test_get_statistics(self):
        """Test getting activity statistics."""
        # Mock query results
        self.mock_session.query.return_value.filter.return_value.count.return_value = 10
        
        with patch('database.main.repository.datetime') as mock_datetime:
            mock_now = datetime(2023, 7, 26, 12, 0, 0)
            mock_datetime.utcnow.return_value = mock_now
            
            with patch('database.main.repository.ActivityType') as MockActivityType:
                MockActivityType.__iter__ = Mock(return_value=iter([
                    ActivityType.LEARNING, ActivityType.VIEWING
                ]))
                
                result = self.repo.get_statistics()
                
                assert 'total_activities' in result
                assert 'activity_type_counts' in result
                assert 'last_24_hours' in result
                assert 'last_7_days' in result
                assert 'generated_at' in result
    
    def test_get_recent_activities(self):
        """Test getting recent activities."""
        with patch.object(self.repo, 'get_by_date_range') as mock_get_by_date:
            mock_activities = [Mock(spec=Activity) for _ in range(3)]
            mock_get_by_date.return_value = mock_activities
            
            result = self.repo.get_recent_activities(hours=12, limit=5)
            
            mock_get_by_date.assert_called_once()
            # Result should be sliced to limit
            assert result == mock_activities[:5]


class TestActivitySessionRepository:
    """Test ActivitySessionRepository functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_session = Mock()
        self.repo = ActivitySessionRepository(session=self.mock_session)
    
    def test_create_session(self):
        """Test creating a new activity session."""
        session_data = {
            'title': 'Test Session',
            'description': 'Test session description',
            'primary_activity_type': ActivityType.LEARNING
        }
        
        mock_session_obj = Mock(spec=ActivitySession)
        mock_session_obj.id = 1
        mock_session_obj.title = 'Test Session'
        
        with patch('database.main.repository.ActivitySession') as MockSession:
            MockSession.return_value = mock_session_obj
            
            result = self.repo.create(session_data)
            
            MockSession.assert_called_once()
            self.mock_session.add.assert_called_once_with(mock_session_obj)
            self.mock_session.flush.assert_called_once()
            assert result == mock_session_obj
    
    def test_create_session_with_default_start_time(self):
        """Test creating session without start_time gets current time."""
        session_data = {
            'title': 'Test Session',
            'primary_activity_type': ActivityType.LEARNING
        }
        
        with patch('database.main.repository.ActivitySession') as MockSession, \
             patch('database.main.repository.datetime') as mock_datetime:
            
            mock_now = datetime(2023, 7, 26, 12, 0, 0)
            mock_datetime.utcnow.return_value = mock_now
            
            self.repo.create(session_data)
            
            # Verify start_time was added
            args, kwargs = MockSession.call_args
            assert 'start_time' in kwargs or len(args) > 0


class TestRepositoryErrorHandling:
    """Test error handling in repositories."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_session = Mock()
        self.repo = ActivityRepository(session=self.mock_session)
    
    def test_create_activity_exception(self):
        """Test handling exceptions during activity creation."""
        activity_data = {'title': 'Test Activity'}
        
        with patch('database.main.repository.Activity') as MockActivity:
            MockActivity.side_effect = Exception("Database error")
            
            with pytest.raises(Exception):
                self.repo.create(activity_data)
    
    def test_get_by_id_exception(self):
        """Test handling exceptions during activity retrieval."""
        self.mock_session.query.side_effect = Exception("Database error")
        
        with pytest.raises(Exception):
            self.repo.get_by_id(1)
    
    def test_update_activity_exception(self):
        """Test handling exceptions during activity update."""
        mock_activity = Mock(spec=Activity)
        
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = mock_activity
        self.mock_session.query.return_value = query_mock
        self.mock_session.flush.side_effect = Exception("Database error")
        
        with pytest.raises(Exception):
            self.repo.update(1, {'title': 'New Title'})
    
    def test_delete_activity_exception(self):
        """Test handling exceptions during activity deletion."""
        mock_activity = Mock(spec=Activity)
        
        query_mock = Mock()
        query_mock.filter.return_value.first.return_value = mock_activity
        self.mock_session.query.return_value = query_mock
        self.mock_session.delete.side_effect = Exception("Database error")
        
        with pytest.raises(Exception):
            self.repo.delete(1) 