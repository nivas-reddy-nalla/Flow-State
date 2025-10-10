// Activity type definitions for FlowState

export type ActivityCategory = 'learning' | 'viewing' | 'achieving' | 'solving' | 'other';

export type TimeFilter = 'today' | 'week' | 'month' | 'all';

export interface ActivityLog {
  id: string;
  timestamp: string; // ISO string format
  title: string;
  description: string;
  applicationName: string;
  windowTitle: string;
  category: ActivityCategory;
  subcategory: string;
  tags: string[];
  confidenceScore: number;
  rawText: string;
  summary: string;
  keyTopics: string[];
  url?: string;
  created_at: string; // ISO string format
  updated_at?: string; // ISO string format
}

export interface ActivityCounts {
  today: number;
  week: number;
  month: number;
  all: number;
}

export interface ProcessingStep {
  id: number;
  label: string;
  isComplete: boolean;
  isCurrent: boolean;
  isError: boolean;
}

// App State interface for global application state
export interface AppState {
  // Activity state
  activities: ActivityLog[];
  selectedActivity: ActivityLog | null;
  selectedFilter: TimeFilter;
  
  // Processing state
  isProcessing: boolean;
  currentStep: number;
  processingError: string | null;
  
  // UI state
  isDarkMode: boolean;
  isSidebarCollapsed: boolean;
  isFloatingWidgetVisible: boolean;
  floatingWidgetPosition: { x: number; y: number };
  
  // Modal states
  isSettingsModalOpen: boolean;
  isActivityDetailModalOpen: boolean;
  isExportModalOpen: boolean;
  
  // Search and filter state
  searchQuery: string;
  isSearchExpanded: boolean;
  
  // Global error and loading states
  globalError: string | null;
  isAppLoading: boolean;
  
  // System state
  isOnline: boolean;
  lastSyncTime: string | null;
}

// Activity statistics for dashboard/analytics
export interface ActivityStats {
  totalActivities: number;
  averageConfidence: number;
  categoryCounts: Record<ActivityCategory, number>;
  topApplications: Array<{
    name: string;
    count: number;
    percentage: number;
  }>;
  dailyActivity: Array<{
    date: string;
    count: number;
  }>;
  productivityScore: number;
}

// Activity creation/update interfaces
export interface CreateActivityRequest {
  applicationName: string;
  windowTitle: string;
  rawText: string;
  url?: string;
  timestamp?: string;
}

export interface UpdateActivityRequest {
  id: string;
  title?: string;
  description?: string;
  category?: ActivityCategory;
  subcategory?: string;
  tags?: string[];
}

// Export for backward compatibility
export type { ActivityCategory as Category }; 