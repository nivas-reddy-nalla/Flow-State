"""Repository pattern for FlowState database operations."""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Tuple

from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, and_, or_, func

from database.main.models import Activity, ActivityType, ActivitySession
from database.main.connection import db_session, get_db_manager
from main.logger import get_logger

logger = get_logger(__name__)


class ActivityRepository:
    """Repository for Activity model operations."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session."""
        self._session = session
    
    def _get_session(self) -> Session:
        """Get database session."""
        if self._session:
            return self._session
        return get_db_manager().get_session()
    
    def create(self, activity_data: Dict[str, Any]) -> Activity:
        """Create a new activity.
        
        Args:
            activity_data: Dictionary containing activity data
            
        Returns:
            Created Activity instance
        """
        try:
            # Ensure timestamp is set
            if 'timestamp' not in activity_data:
                activity_data['timestamp'] = datetime.utcnow()
            
            activity = Activity(**activity_data)
            
            if self._session:
                self._session.add(activity)
                self._session.flush()  # Get ID without committing
                self._session.refresh(activity)  # Refresh to get generated fields
            else:
                with db_session() as session:
                    session.add(activity)
                    session.flush()
                    session.refresh(activity)
                    # Return the activity with all fields populated
                    # Make a copy to avoid session binding issues
                    activity_dict = activity.to_dict()
                    activity = Activity.from_dict(activity_dict)
                    activity.id = session.query(Activity).filter(
                        Activity.title == activity.title,
                        Activity.timestamp == activity.timestamp
                    ).first().id
            
            logger.info(f"Created activity: {activity.id} - {activity.title}")
            return activity
            
        except Exception as e:
            logger.error(f"Error creating activity: {e}")
            raise
    
    def get_by_id(self, activity_id: int) -> Optional[Activity]:
        """Get activity by ID.
        
        Args:
            activity_id: Activity ID
            
        Returns:
            Activity instance or None if not found
        """
        try:
            session = self._get_session()
            activity = session.query(Activity).filter(Activity.id == activity_id).first()
            
            if not self._session:
                session.close()
                
            return activity
            
        except Exception as e:
            logger.error(f"Error getting activity {activity_id}: {e}")
            if not self._session:
                session.close()
            raise
    
    def get_all(self, limit: Optional[int] = None, offset: int = 0, 
                include_archived: bool = False) -> List[Activity]:
        """Get all activities with optional pagination.
        
        Args:
            limit: Maximum number of activities to return
            offset: Number of activities to skip
            include_archived: Whether to include archived activities
            
        Returns:
            List of Activity instances
        """
        try:
            session = self._get_session()
            query = session.query(Activity)
            
            if not include_archived:
                query = query.filter(Activity.is_archived == False)
            
            query = query.order_by(desc(Activity.timestamp))
            
            if offset > 0:
                query = query.offset(offset)
            
            if limit:
                query = query.limit(limit)
            
            activities = query.all()
            
            if not self._session:
                session.close()
                
            return activities
            
        except Exception as e:
            logger.error(f"Error getting activities: {e}")
            if not self._session:
                session.close()
            raise
    
    def get_by_type(self, activity_type: ActivityType, 
                   limit: Optional[int] = None) -> List[Activity]:
        """Get activities by type.
        
        Args:
            activity_type: Type of activities to retrieve
            limit: Maximum number of activities to return
            
        Returns:
            List of Activity instances
        """
        try:
            session = self._get_session()
            query = session.query(Activity).filter(
                and_(
                    Activity.activity_type == activity_type,
                    Activity.is_archived == False
                )
            ).order_by(desc(Activity.timestamp))
            
            if limit:
                query = query.limit(limit)
            
            activities = query.all()
            
            if not self._session:
                session.close()
                
            return activities
            
        except Exception as e:
            logger.error(f"Error getting activities by type {activity_type}: {e}")
            if not self._session:
                session.close()
            raise
    
    def get_by_date_range(self, start_date: datetime, end_date: datetime,
                         activity_types: Optional[List[ActivityType]] = None) -> List[Activity]:
        """Get activities within a date range.
        
        Args:
            start_date: Start of date range
            end_date: End of date range
            activity_types: Optional list of activity types to filter by
            
        Returns:
            List of Activity instances
        """
        try:
            session = self._get_session()
            query = session.query(Activity).filter(
                and_(
                    Activity.timestamp >= start_date,
                    Activity.timestamp <= end_date,
                    Activity.is_archived == False
                )
            )
            
            if activity_types:
                query = query.filter(Activity.activity_type.in_(activity_types))
            
            activities = query.order_by(desc(Activity.timestamp)).all()
            
            if not self._session:
                session.close()
                
            return activities
            
        except Exception as e:
            logger.error(f"Error getting activities by date range: {e}")
            if not self._session:
                session.close()
            raise
    
    def search(self, search_term: str, limit: Optional[int] = None) -> List[Activity]:
        """Search activities by text content.
        
        Args:
            search_term: Term to search for in title, description, and raw_text
            limit: Maximum number of results to return
            
        Returns:
            List of matching Activity instances
        """
        try:
            session = self._get_session()
            search_pattern = f"%{search_term}%"
            
            query = session.query(Activity).filter(
                and_(
                    or_(
                        Activity.title.like(search_pattern),
                        Activity.description.like(search_pattern),
                        Activity.raw_text.like(search_pattern),
                        Activity.tags.like(search_pattern)
                    ),
                    Activity.is_archived == False
                )
            ).order_by(desc(Activity.timestamp))
            
            if limit:
                query = query.limit(limit)
            
            activities = query.all()
            
            if not self._session:
                session.close()
                
            return activities
            
        except Exception as e:
            logger.error(f"Error searching activities: {e}")
            if not self._session:
                session.close()
            raise
    
    def update(self, activity_id: int, update_data: Dict[str, Any]) -> Optional[Activity]:
        """Update an activity.
        
        Args:
            activity_id: ID of activity to update
            update_data: Dictionary of fields to update
            
        Returns:
            Updated Activity instance or None if not found
        """
        try:
            if self._session:
                activity = self._session.query(Activity).filter(
                    Activity.id == activity_id
                ).first()
                
                if activity:
                    for key, value in update_data.items():
                        if hasattr(activity, key):
                            setattr(activity, key, value)
                    
                    activity.updated_at = datetime.utcnow()
                    self._session.flush()
                    self._session.refresh(activity)
                    
                    logger.info(f"Updated activity: {activity_id}")
                    return activity
            else:
                with db_session() as session:
                    activity = session.query(Activity).filter(
                        Activity.id == activity_id
                    ).first()
                    
                    if activity:
                        for key, value in update_data.items():
                            if hasattr(activity, key):
                                setattr(activity, key, value)
                        
                        activity.updated_at = datetime.utcnow()
                        session.flush()
                        session.refresh(activity)
                        
                        # Create a detached copy to return
                        activity_dict = activity.to_dict()
                        updated_activity = Activity.from_dict(activity_dict)
                        
                        logger.info(f"Updated activity: {activity_id}")
                        return updated_activity
            
            logger.warning(f"Activity not found for update: {activity_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error updating activity {activity_id}: {e}")
            raise
    
    def delete(self, activity_id: int) -> bool:
        """Delete an activity.
        
        Args:
            activity_id: ID of activity to delete
            
        Returns:
            True if deleted, False if not found
        """
        try:
            if self._session:
                activity = self._session.query(Activity).filter(
                    Activity.id == activity_id
                ).first()
                
                if activity:
                    self._session.delete(activity)
                    self._session.flush()
                    logger.info(f"Deleted activity: {activity_id}")
                    return True
            else:
                with db_session() as session:
                    activity = session.query(Activity).filter(
                        Activity.id == activity_id
                    ).first()
                    
                    if activity:
                        session.delete(activity)
                        logger.info(f"Deleted activity: {activity_id}")
                        return True
            
            logger.warning(f"Activity not found for deletion: {activity_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error deleting activity {activity_id}: {e}")
            raise
    
    def archive(self, activity_id: int) -> bool:
        """Archive an activity (soft delete).
        
        Args:
            activity_id: ID of activity to archive
            
        Returns:
            True if archived, False if not found
        """
        return self.update(activity_id, {'is_archived': True}) is not None
    
    def unarchive(self, activity_id: int) -> bool:
        """Unarchive an activity.
        
        Args:
            activity_id: ID of activity to unarchive
            
        Returns:
            True if unarchived, False if not found
        """
        return self.update(activity_id, {'is_archived': False}) is not None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get activity statistics.
        
        Returns:
            Dictionary containing various statistics
        """
        try:
            session = self._get_session()
            
            # Total counts
            total_activities = session.query(Activity).filter(
                Activity.is_archived == False
            ).count()
            
            archived_activities = session.query(Activity).filter(
                Activity.is_archived == True
            ).count()
            
            # Count by type
            type_counts = {}
            for activity_type in ActivityType:
                count = session.query(Activity).filter(
                    and_(
                        Activity.activity_type == activity_type,
                        Activity.is_archived == False
                    )
                ).count()
                type_counts[activity_type.value] = count
            
            # Recent activity (last 24 hours)
            yesterday = datetime.utcnow() - timedelta(days=1)
            recent_count = session.query(Activity).filter(
                and_(
                    Activity.timestamp >= yesterday,
                    Activity.is_archived == False
                )
            ).count()
            
            # This week
            week_ago = datetime.utcnow() - timedelta(days=7)
            week_count = session.query(Activity).filter(
                and_(
                    Activity.timestamp >= week_ago,
                    Activity.is_archived == False
                )
            ).count()
            
            stats = {
                'total_activities': total_activities,
                'archived_activities': archived_activities,
                'activity_type_counts': type_counts,
                'last_24_hours': recent_count,
                'last_7_days': week_count,
                'generated_at': datetime.utcnow().isoformat()
            }
            
            if not self._session:
                session.close()
                
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            if not self._session:
                session.close()
            raise
    
    def get_recent_activities(self, hours: int = 24, limit: int = 50) -> List[Activity]:
        """Get recent activities within specified hours.
        
        Args:
            hours: Number of hours to look back
            limit: Maximum number of activities to return
            
        Returns:
            List of recent Activity instances
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        return self.get_by_date_range(
            start_date=cutoff_time,
            end_date=datetime.utcnow()
        )[:limit]


class ActivitySessionRepository:
    """Repository for ActivitySession model operations."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session."""
        self._session = session
    
    def _get_session(self) -> Session:
        """Get database session."""
        if self._session:
            return self._session
        return get_db_manager().get_session()
    
    def create(self, session_data: Dict[str, Any]) -> ActivitySession:
        """Create a new activity session.
        
        Args:
            session_data: Dictionary containing session data
            
        Returns:
            Created ActivitySession instance
        """
        try:
            if 'start_time' not in session_data:
                session_data['start_time'] = datetime.utcnow()
            
            activity_session = ActivitySession(**session_data)
            
            if self._session:
                self._session.add(activity_session)
                self._session.flush()
                self._session.refresh(activity_session)
            else:
                with db_session() as session:
                    session.add(activity_session)
                    session.flush()
                    session.refresh(activity_session)
                    # Get the ID before session closes
                    session_id = activity_session.id
                    activity_session.id = session_id
            
            logger.info(f"Created activity session: {activity_session.id} - {activity_session.title}")
            return activity_session
            
        except Exception as e:
            logger.error(f"Error creating activity session: {e}")
            raise 