import { create } from 'zustand';
import { ActivityLog, TimeFilter, ActivityCounts } from '../types/Activity';

interface ActivityStore {
  // State
  activities: ActivityLog[];
  selectedFilter: TimeFilter;
  isLoading: boolean;
  error: string | null;
  selectedActivity: ActivityLog | null;
  showActivityDetail: boolean;
  
  // Derived state (kept in store to avoid getter descriptor issues)
  filteredActivities: ActivityLog[];
  activityCounts: ActivityCounts;
  
  // Actions
  setActivities: (activities: ActivityLog[]) => void;
  addActivity: (activity: ActivityLog) => void;
  setSelectedFilter: (filter: TimeFilter) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setSelectedActivity: (activity: ActivityLog | null) => void;
  setShowActivityDetail: (show: boolean) => void;
  clearError: () => void;
}

const useActivityStore = create<ActivityStore>((set, get) => ({
  // Initial state
  activities: [],
  selectedFilter: 'today',
  isLoading: false,
  error: null,
  selectedActivity: null,
  showActivityDetail: false,

  // Derived initial state
  filteredActivities: [],
  activityCounts: { today: 0, week: 0, month: 0, all: 0 },
  
  // Actions
  setActivities: (activities) => {
    set({ activities });
    const { selectedFilter } = get();
    set({
      filteredActivities: filterActivitiesByTimeRange(activities, selectedFilter),
      activityCounts: calculateActivityCounts(activities),
    });
  },
  
  addActivity: (activity) => {
    const current = get().activities;
    const updated = [activity, ...current];
    set({ activities: updated });
    const { selectedFilter } = get();
    set({
      filteredActivities: filterActivitiesByTimeRange(updated, selectedFilter),
      activityCounts: calculateActivityCounts(updated),
    });
  },
  
  setSelectedFilter: (filter) => {
    set({ selectedFilter: filter });
    const { activities } = get();
    set({ filteredActivities: filterActivitiesByTimeRange(activities, filter) });
  },
  
  setLoading: (loading) => set({ isLoading: loading }),
  
  setError: (error) => set({ error }),
  
  setSelectedActivity: (activity) => set({ selectedActivity: activity }),
  
  setShowActivityDetail: (show) => set({ showActivityDetail: show }),
  
  clearError: () => set({ error: null }),
}));

// Helper functions
function filterActivitiesByTimeRange(activities: ActivityLog[], filter: TimeFilter): ActivityLog[] {
  const now = new Date();
  const startOfTodayLocal = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const startOfTomorrowLocal = new Date(startOfTodayLocal.getTime() + 24 * 60 * 60 * 1000);

  switch (filter) {
    case 'today': {
      return activities.filter(activity => {
        const activityDate = new Date(activity.timestamp);
        return activityDate >= startOfTodayLocal && activityDate < startOfTomorrowLocal;
      });
    }
    case 'week': {
      const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
      return activities.filter(activity => new Date(activity.timestamp) >= weekAgo);
    }
    case 'month': {
      const monthAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000);
      return activities.filter(activity => new Date(activity.timestamp) >= monthAgo);
    }
    case 'all':
    default:
      return activities;
  }
}

function calculateActivityCounts(activities: ActivityLog[]): ActivityCounts {
  const now = new Date();
  const startOfTodayLocal = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const startOfTomorrowLocal = new Date(startOfTodayLocal.getTime() + 24 * 60 * 60 * 1000);
  const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
  const monthAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000);
  
  return {
    today: activities.filter(activity => {
      const activityDate = new Date(activity.timestamp);
      return activityDate >= startOfTodayLocal && activityDate < startOfTomorrowLocal;
    }).length,
    week: activities.filter(activity => new Date(activity.timestamp) >= weekAgo).length,
    month: activities.filter(activity => new Date(activity.timestamp) >= monthAgo).length,
    all: activities.length,
  };
}

export default useActivityStore; 