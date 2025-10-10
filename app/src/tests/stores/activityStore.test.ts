import { act, renderHook } from '../utils';
import useActivityStore from '../../stores/activityStore';
import { createTestActivity, mockActivities } from '../mockData';

describe('useActivityStore', () => {
  beforeEach(() => {
    // Reset store state before each test
    const { result } = renderHook(() => useActivityStore());
    act(() => {
      result.current.setActivities([]);
      result.current.setSelectedFilter('today');
      result.current.setLoading(false);
      result.current.setError(null);
      result.current.setSelectedActivity(null);
      result.current.setShowActivityDetail(false);
    });
  });

  describe('initial state', () => {
    it('should have correct default values', () => {
      const { result } = renderHook(() => useActivityStore());
      
      expect(result.current.activities).toEqual([]);
      expect(result.current.selectedFilter).toBe('today');
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBe(null);
      expect(result.current.selectedActivity).toBe(null);
      expect(result.current.showActivityDetail).toBe(false);
    });
  });

  describe('actions', () => {
    it('should set activities correctly', () => {
      const { result } = renderHook(() => useActivityStore());
      const testActivities = mockActivities.slice(0, 3);

      act(() => {
        result.current.setActivities(testActivities);
      });

      expect(result.current.activities).toEqual(testActivities);
      expect(result.current.activities).toHaveLength(3);
    });

    it('should add activity to the beginning of the list', () => {
      const { result } = renderHook(() => useActivityStore());
      const existingActivities = mockActivities.slice(0, 2);
      const newActivity = createTestActivity({ id: 'new-activity' });

      act(() => {
        result.current.setActivities(existingActivities);
      });

      act(() => {
        result.current.addActivity(newActivity);
      });

      expect(result.current.activities).toHaveLength(3);
      expect(result.current.activities[0]).toEqual(newActivity);
    });

    it('should set selected filter', () => {
      const { result } = renderHook(() => useActivityStore());

      act(() => {
        result.current.setSelectedFilter('week');
      });

      expect(result.current.selectedFilter).toBe('week');
    });

    it('should set loading state', () => {
      const { result } = renderHook(() => useActivityStore());

      act(() => {
        result.current.setLoading(true);
      });

      expect(result.current.isLoading).toBe(true);
    });

    it('should set error message', () => {
      const { result } = renderHook(() => useActivityStore());
      const errorMessage = 'Test error message';

      act(() => {
        result.current.setError(errorMessage);
      });

      expect(result.current.error).toBe(errorMessage);
    });

    it('should clear error', () => {
      const { result } = renderHook(() => useActivityStore());

      act(() => {
        result.current.setError('Some error');
      });

      act(() => {
        result.current.clearError();
      });

      expect(result.current.error).toBe(null);
    });

    it('should set selected activity', () => {
      const { result } = renderHook(() => useActivityStore());
      const activity = createTestActivity();

      act(() => {
        result.current.setSelectedActivity(activity);
      });

      expect(result.current.selectedActivity).toEqual(activity);
    });

    it('should set show activity detail', () => {
      const { result } = renderHook(() => useActivityStore());

      act(() => {
        result.current.setShowActivityDetail(true);
      });

      expect(result.current.showActivityDetail).toBe(true);
    });
  });

  describe('computed values', () => {
    it('should filter activities by today', () => {
      const { result } = renderHook(() => useActivityStore());
      const today = new Date();
      const yesterday = new Date(today.getTime() - 24 * 60 * 60 * 1000);
      
      const activities = [
        createTestActivity({ id: '1', timestamp: today.toISOString() }),
        createTestActivity({ id: '2', timestamp: yesterday.toISOString() }),
      ];

      act(() => {
        result.current.setActivities(activities);
        result.current.setSelectedFilter('today');
      });

      expect(result.current.filteredActivities).toHaveLength(1);
      expect(result.current.filteredActivities[0].id).toBe('1');
    });

    it('should filter activities by week', () => {
      const { result } = renderHook(() => useActivityStore());
      const now = new Date();
      const weekAgo = new Date(now.getTime() - 8 * 24 * 60 * 60 * 1000); // 8 days ago
      
      const activities = [
        createTestActivity({ id: '1', timestamp: now.toISOString() }),
        createTestActivity({ id: '2', timestamp: weekAgo.toISOString() }),
      ];

      act(() => {
        result.current.setActivities(activities);
        result.current.setSelectedFilter('week');
      });

      expect(result.current.filteredActivities).toHaveLength(1);
      expect(result.current.filteredActivities[0].id).toBe('1');
    });

    it('should calculate activity counts correctly', () => {
      const { result } = renderHook(() => useActivityStore());
      const now = new Date();
      const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const yesterday = new Date(today.getTime() - 24 * 60 * 60 * 1000);
      
      const activities = [
        createTestActivity({ id: '1', timestamp: today.toISOString() }),
        createTestActivity({ id: '2', timestamp: today.toISOString() }),
        createTestActivity({ id: '3', timestamp: yesterday.toISOString() }),
      ];

      act(() => {
        result.current.setActivities(activities);
      });

      const counts = result.current.activityCounts;
      expect(counts.today).toBe(2);
      expect(counts.all).toBe(3);
    });
  });
});
