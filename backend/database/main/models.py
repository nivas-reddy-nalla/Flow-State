"""SQLAlchemy models for FlowState application."""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, Enum as SqlEnum
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class ActivityType(Enum):
    """Enumeration for activity types."""
    LEARNING = "learning"
    VIEWING = "viewing"
    ACHIEVING = "achieving"
    SOLVING = "solving"
    OTHER = "other"


class Activity(Base):
    """Model for user activities captured by FlowState."""
    
    __tablename__ = "activities"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    timestamp = Column(DateTime(timezone=True), nullable=False)  # When activity occurred
    
    # Activity classification
    activity_type = Column(SqlEnum(ActivityType), nullable=False, default=ActivityType.OTHER)
    title = Column(String(255), nullable=False)  # Brief title/description
    description = Column(Text)  # Detailed description from LLM analysis
    
    # Content data
    raw_text = Column(Text)  # Raw OCR extracted text
    screenshot_path = Column(String(500))  # Path to screenshot file
    window_title = Column(String(255))  # Active window title when captured
    application_name = Column(String(100))  # Application being used
    
    # Analysis metadata
    confidence_score = Column(Float)  # LLM confidence in classification (0.0-1.0)
    processing_time = Column(Float)  # Time taken for processing (seconds)
    llm_model = Column(String(100))  # LLM model used for analysis
    llm_prompt = Column(Text)  # Prompt sent to LLM
    llm_response = Column(Text)  # Full LLM response
    
    # Additional metadata
    tags = Column(String(500))  # Comma-separated tags
    notes = Column(Text)  # User-added notes
    is_archived = Column(Boolean, default=False)  # Whether activity is archived
    is_sensitive = Column(Boolean, default=False)  # Whether contains sensitive info
    
    # OCR metadata
    ocr_confidence = Column(Float)  # OCR confidence score
    ocr_processing_time = Column(Float)  # Time taken for OCR processing
    
    def __repr__(self) -> str:
        """String representation of Activity."""
        return f"<Activity(id={self.id}, type={self.activity_type}, title='{self.title}', timestamp={self.timestamp})>"
    
    def to_dict(self) -> dict:
        """Convert activity to dictionary representation."""
        return {
            'id': self.id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'activity_type': self.activity_type.value if self.activity_type else None,
            'title': self.title,
            'description': self.description,
            'raw_text': self.raw_text,
            'screenshot_path': self.screenshot_path,
            'window_title': self.window_title,
            'application_name': self.application_name,
            'confidence_score': self.confidence_score,
            'processing_time': self.processing_time,
            'llm_model': self.llm_model,
            'llm_prompt': self.llm_prompt,
            'llm_response': self.llm_response,
            'tags': self.tags,
            'notes': self.notes,
            'is_archived': self.is_archived,
            'is_sensitive': self.is_sensitive,
            'ocr_confidence': self.ocr_confidence,
            'ocr_processing_time': self.ocr_processing_time,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Activity':
        """Create Activity instance from dictionary."""
        # Convert string timestamps back to datetime objects
        if isinstance(data.get('timestamp'), str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        if isinstance(data.get('created_at'), str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if isinstance(data.get('updated_at'), str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        
        # Convert string activity_type back to enum
        if isinstance(data.get('activity_type'), str):
            data['activity_type'] = ActivityType(data['activity_type'])
        
        return cls(**data)


class ActivitySession(Base):
    """Model for grouping related activities into sessions."""
    
    __tablename__ = "activity_sessions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True))
    
    # Session metadata
    title = Column(String(255), nullable=False)
    description = Column(Text)
    primary_activity_type = Column(SqlEnum(ActivityType))
    
    # Statistics
    total_activities = Column(Integer, default=0)
    duration_minutes = Column(Float)  # Session duration in minutes
    
    def __repr__(self) -> str:
        """String representation of ActivitySession."""
        return f"<ActivitySession(id={self.id}, title='{self.title}', start={self.start_time})>" 