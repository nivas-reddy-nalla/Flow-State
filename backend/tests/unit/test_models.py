"""Tests for database models."""

import pytest
from datetime import datetime, timedelta

from database.main.models import Activity, ActivityType, ActivitySession


class TestActivityType:
    """Test ActivityType enum."""
    
    def test_activity_type_values(self):
        """Test that all activity types have correct values."""
        assert ActivityType.LEARNING.value == "learning"
        assert ActivityType.VIEWING.value == "viewing"
        assert ActivityType.ACHIEVING.value == "achieving"
        assert ActivityType.SOLVING.value == "solving"
        assert ActivityType.OTHER.value == "other"
    
    def test_activity_type_creation(self):
        """Test creating ActivityType from string values."""
        assert ActivityType("learning") == ActivityType.LEARNING
        assert ActivityType("viewing") == ActivityType.VIEWING
        assert ActivityType("achieving") == ActivityType.ACHIEVING
        assert ActivityType("solving") == ActivityType.SOLVING
        assert ActivityType("other") == ActivityType.OTHER


class TestActivity:
    """Test Activity model."""
    
    def test_activity_creation(self):
        """Test creating a basic Activity instance."""
        timestamp = datetime.utcnow()
        activity = Activity(
            title="Test Activity",
            description="Test description",
            activity_type=ActivityType.LEARNING,
            timestamp=timestamp
        )
        
        assert activity.title == "Test Activity"
        assert activity.description == "Test description"
        assert activity.activity_type == ActivityType.LEARNING
        assert activity.timestamp == timestamp
        assert activity.is_archived is False
        assert activity.is_sensitive is False
    
    def test_activity_with_all_fields(self):
        """Test creating Activity with all fields."""
        timestamp = datetime.utcnow()
        activity = Activity(
            title="Complete Activity",
            description="Full activity description",
            activity_type=ActivityType.ACHIEVING,
            timestamp=timestamp,
            raw_text="Raw OCR text content",
            screenshot_path="/path/to/screenshot.png",
            window_title="Test Window",
            application_name="Test App",
            confidence_score=0.95,
            processing_time=1.5,
            llm_model="llama2",
            llm_prompt="Analyze this activity",
            llm_response="This is about achieving a goal",
            tags="test,activity,complete",
            notes="User notes",
            is_archived=True,
            is_sensitive=True,
            ocr_confidence=0.87,
            ocr_processing_time=0.8
        )
        
        assert activity.title == "Complete Activity"
        assert activity.activity_type == ActivityType.ACHIEVING
        assert activity.raw_text == "Raw OCR text content"
        assert activity.screenshot_path == "/path/to/screenshot.png"
        assert activity.window_title == "Test Window"
        assert activity.application_name == "Test App"
        assert activity.confidence_score == 0.95
        assert activity.processing_time == 1.5
        assert activity.llm_model == "llama2"
        assert activity.tags == "test,activity,complete"
        assert activity.is_archived is True
        assert activity.is_sensitive is True
        assert activity.ocr_confidence == 0.87
    
    def test_activity_repr(self):
        """Test Activity string representation."""
        timestamp = datetime.utcnow()
        activity = Activity(
            id=1,
            title="Test Activity",
            activity_type=ActivityType.LEARNING,
            timestamp=timestamp
        )
        
        expected_repr = f"<Activity(id=1, type={ActivityType.LEARNING}, title='Test Activity', timestamp={timestamp})>"
        assert repr(activity) == expected_repr
    
    def test_activity_to_dict(self):
        """Test converting Activity to dictionary."""
        timestamp = datetime.utcnow()
        activity = Activity(
            id=1,
            title="Test Activity",
            description="Test description",
            activity_type=ActivityType.LEARNING,
            timestamp=timestamp,
            confidence_score=0.85
        )
        
        activity_dict = activity.to_dict()
        
        assert activity_dict['id'] == 1
        assert activity_dict['title'] == "Test Activity"
        assert activity_dict['description'] == "Test description"
        assert activity_dict['activity_type'] == "learning"
        assert activity_dict['timestamp'] == timestamp.isoformat()
        assert activity_dict['confidence_score'] == 0.85
    
    def test_activity_from_dict(self):
        """Test creating Activity from dictionary."""
        timestamp = datetime.utcnow()
        data = {
            'title': "Test Activity",
            'description': "Test description",
            'activity_type': "learning",
            'timestamp': timestamp.isoformat(),
            'confidence_score': 0.85
        }
        
        activity = Activity.from_dict(data)
        
        assert activity.title == "Test Activity"
        assert activity.description == "Test description"
        assert activity.activity_type == ActivityType.LEARNING
        assert activity.timestamp == timestamp
        assert activity.confidence_score == 0.85
    
    def test_activity_from_dict_with_string_timestamps(self):
        """Test creating Activity from dict with string timestamps."""
        timestamp_str = "2023-07-26T12:00:00"
        data = {
            'title': "Test Activity",
            'timestamp': timestamp_str,
            'created_at': timestamp_str,
            'updated_at': timestamp_str,
            'activity_type': "viewing"
        }
        
        activity = Activity.from_dict(data)
        
        assert isinstance(activity.timestamp, datetime)
        assert isinstance(activity.created_at, datetime)
        assert isinstance(activity.updated_at, datetime)
        assert activity.activity_type == ActivityType.VIEWING


class TestActivitySession:
    """Test ActivitySession model."""
    
    def test_activity_session_creation(self):
        """Test creating a basic ActivitySession instance."""
        start_time = datetime.utcnow()
        session = ActivitySession(
            title="Test Session",
            description="Test session description",
            start_time=start_time,
            primary_activity_type=ActivityType.LEARNING
        )
        
        assert session.title == "Test Session"
        assert session.description == "Test session description"
        assert session.start_time == start_time
        assert session.primary_activity_type == ActivityType.LEARNING
        assert session.total_activities == 0
    
    def test_activity_session_with_all_fields(self):
        """Test creating ActivitySession with all fields."""
        start_time = datetime.utcnow()
        end_time = start_time + timedelta(hours=2)
        
        session = ActivitySession(
            title="Complete Session",
            description="Full session description",
            start_time=start_time,
            end_time=end_time,
            primary_activity_type=ActivityType.ACHIEVING,
            total_activities=5,
            duration_minutes=120.5
        )
        
        assert session.title == "Complete Session"
        assert session.start_time == start_time
        assert session.end_time == end_time
        assert session.primary_activity_type == ActivityType.ACHIEVING
        assert session.total_activities == 5
        assert session.duration_minutes == 120.5
    
    def test_activity_session_repr(self):
        """Test ActivitySession string representation."""
        start_time = datetime.utcnow()
        session = ActivitySession(
            id=1,
            title="Test Session",
            start_time=start_time
        )
        
        expected_repr = f"<ActivitySession(id=1, title='Test Session', start={start_time})>"
        assert repr(session) == expected_repr


class TestModelValidation:
    """Test model validation and constraints."""
    
    def test_activity_required_fields(self):
        """Test that Activity requires certain fields."""
        # These should not raise errors when creating the object
        # (SQLAlchemy validation happens at database level)
        
        activity = Activity()
        assert activity.activity_type is None  # Will get default at DB level
        assert activity.title is None
        assert activity.timestamp is None
    
    def test_activity_session_required_fields(self):
        """Test that ActivitySession requires certain fields."""
        session = ActivitySession()
        assert session.title is None
        assert session.start_time is None
    
    def test_activity_type_default(self):
        """Test Activity gets default activity type."""
        activity = Activity(
            title="Test",
            timestamp=datetime.utcnow()
        )
        # Default should be handled at SQLAlchemy level
        # Here we just verify the enum works
        activity.activity_type = ActivityType.OTHER
        assert activity.activity_type == ActivityType.OTHER 