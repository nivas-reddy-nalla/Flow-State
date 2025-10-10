// Common utility types for FlowState application

// Response wrapper types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  hasNext: boolean;
  hasPrev: boolean;
}

// Error handling types
export interface AppError {
  id: string;
  message: string;
  code?: string;
  level: 'info' | 'warning' | 'error' | 'critical';
  timestamp: string;
  context?: Record<string, any>;
}

export interface ValidationError {
  field: string;
  message: string;
  value?: any;
}

export interface NetworkError extends AppError {
  status?: number;
  url?: string;
  method?: string;
}

// Configuration types
export interface AppConfig {
  app: {
    name: string;
    version: string;
    environment: 'development' | 'production' | 'test';
  };
  ui: {
    theme: 'light' | 'dark' | 'system';
    autoCapture: boolean;
    captureInterval: number; // milliseconds
    maxActivities: number;
    enableAnimations: boolean;
  };
  llm: {
    model: string;
    temperature: number;
    maxTokens: number;
    timeout: number;
    retryAttempts: number;
    retryDelay: number;
  };
  storage: {
    maxStorageSize: number; // MB
    autoCleanup: boolean;
    retentionDays: number;
  };
  shortcuts: {
    capture: string;
    toggleWidget: string;
    openSettings: string;
  };
}

export interface SystemInfo {
  platform: string;
  version: string;
  architecture: string;
  totalMemory: number;
  freeMemory: number;
  cpuUsage: number;
}

// UI State types
export interface Position {
  x: number;
  y: number;
}

export interface Size {
  width: number;
  height: number;
}

export interface Rect extends Position, Size {}

export interface Toast {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message?: string;
  duration?: number;
  action?: {
    label: string;
    onClick: () => void;
  };
}

// Search and filter types
export interface SearchFilters {
  query: string;
  categories: string[];
  dateRange: {
    start: string;
    end: string;
  };
  confidenceThreshold: number;
  hasUrl: boolean | null;
}

export interface SortOptions {
  field: 'timestamp' | 'confidence' | 'category' | 'title';
  direction: 'asc' | 'desc';
}

// Export format types
export interface ExportOptions {
  format: 'csv' | 'json' | 'pdf';
  dateRange: {
    start: string;
    end: string;
  };
  categories: string[];
  includeRawText: boolean;
  groupBy?: 'date' | 'category' | 'application';
}

// Keyboard shortcut types
export interface KeyboardShortcut {
  id: string;
  label: string;
  keys: string[];
  action: () => void;
  global?: boolean;
  enabled: boolean;
}

// Theme types
export interface Theme {
  name: string;
  colors: {
    primary: string;
    secondary: string;
    accent: string;
    background: string;
    surface: string;
    text: {
      primary: string;
      secondary: string;
      muted: string;
    };
    border: string;
    success: string;
    warning: string;
    error: string;
    info: string;
  };
}

// Utility type helpers
export type Optional<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>;
export type RequiredBy<T, K extends keyof T> = Omit<T, K> & Required<Pick<T, K>>;
export type DeepPartial<T> = {
  [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P];
};

// Event types
export interface AppEvent<T = any> {
  type: string;
  payload: T;
  timestamp: string;
  source?: string;
}

// Performance monitoring types
export interface PerformanceMetrics {
  renderTime: number;
  memoryUsage: number;
  cpuUsage: number;
  networkLatency?: number;
  cacheHitRate?: number;
}
