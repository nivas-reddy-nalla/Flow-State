import React, { ReactElement } from 'react';
import { render, RenderOptions } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ActivityLog } from '../types/Activity';

// Custom render function that includes providers
const AllTheProviders = ({ children }: { children: React.ReactNode }) => {
  return <>{children}</>;
};

const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>,
) => render(ui, { wrapper: AllTheProviders, ...options });

// Re-export everything
export * from '@testing-library/react';
export { customRender as render };

// Common test utilities
export const createMockUser = () => userEvent.setup();

export const waitForLoadingToFinish = async () => {
  await new Promise(resolve => setTimeout(resolve, 100));
};

// Mock data generators
export const createMockActivity = (overrides: Partial<ActivityLog> = {}): ActivityLog => ({
  id: 'test-id-1',
  timestamp: new Date().toISOString(),
  title: 'Test Activity',
  description: 'A test activity description',
  applicationName: 'Test App',
  windowTitle: 'Test Window',
  category: 'learning' as const,
  subcategory: 'programming',
  tags: ['test', 'development'],
  confidenceScore: 0.95,
  rawText: 'Some raw text content',
  summary: 'Activity summary',
  keyTopics: ['testing', 'development'],
  created_at: new Date().toISOString(),
  ...overrides,
});

export const createMockActivities = (count = 5) => {
  return Array.from({ length: count }, (_, index) => createMockActivity({
    id: `test-id-${index + 1}`,
    title: `Test Activity ${index + 1}`,
    timestamp: new Date(Date.now() - index * 60000).toISOString(), // 1 minute apart
  }));
};

// Store test utilities
export const mockStoreState = {
  activity: {
    activities: createMockActivities(),
    selectedFilter: 'today' as const,
    isLoading: false,
    error: null,
    selectedActivity: null,
    showActivityDetail: false,
  },
  processing: {
    isProcessing: false,
    currentStep: 0,
    totalSteps: 4,
    statusMessage: '',
    progress: 0,
    steps: [
      { id: 0, label: 'Capturing Screenshot', isComplete: false, isCurrent: false, isError: false },
      { id: 1, label: 'Extracting Text (OCR)', isComplete: false, isCurrent: false, isError: false },
      { id: 2, label: 'AI Analysis', isComplete: false, isCurrent: false, isError: false },
      { id: 3, label: 'Saving Activity', isComplete: false, isCurrent: false, isError: false },
    ],
  },
  ui: {
    isDarkMode: false,
    isSidebarCollapsed: false,
    sidebarWidth: 280,
    isFloatingWidgetVisible: true,
    floatingWidgetPosition: { x: 50, y: 50 },
    isSettingsModalOpen: false,
    isActivityDetailModalOpen: false,
    isExportModalOpen: false,
    globalError: null,
    isAppLoading: false,
    isSearchExpanded: false,
    searchQuery: '',
  },
};

// Custom matchers
export const expectElementToBeVisible = (element: HTMLElement | null) => {
  expect(element).toBeInTheDocument();
  expect(element).toBeVisible();
};

export const expectElementToHaveText = (element: HTMLElement | null, text: string) => {
  expect(element).toBeInTheDocument();
  expect(element).toHaveTextContent(text);
};

// Test helpers for async operations
export const waitForElement = async (selector: string, timeout = 5000) => {
  return new Promise((resolve, reject) => {
    const startTime = Date.now();
    const checkForElement = () => {
      const element = document.querySelector(selector);
      if (element) {
        resolve(element);
      } else if (Date.now() - startTime > timeout) {
        reject(new Error(`Element ${selector} not found within ${timeout}ms`));
      } else {
        setTimeout(checkForElement, 100);
      }
    };
    checkForElement();
  });
};

// Mock Tauri commands for specific tests
export const mockTauriCommands = {
  captureScreen: () => {
    if (global.mockTauriInvoke) {
      global.mockTauriInvoke('capture_screen', { 
        success: true, 
        screenshot_path: '/tmp/screenshot.png' 
      });
    }
  },
  
  processWithLLM: () => {
    if (global.mockTauriInvoke) {
      global.mockTauriInvoke('process_with_llm', {
        success: true,
        activity: createMockActivity(),
      });
    }
  },
  
  saveActivity: () => {
    if (global.mockTauriInvoke) {
      global.mockTauriInvoke('save_activity', {
        success: true,
        id: 'saved-activity-id',
      });
    }
  },
  
  loadActivities: () => {
    if (global.mockTauriInvoke) {
      global.mockTauriInvoke('load_activities', {
        success: true,
        activities: createMockActivities(),
      });
    }
  },
};
