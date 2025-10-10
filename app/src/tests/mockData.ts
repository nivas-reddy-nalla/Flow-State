import { ActivityLog, ProcessingStep } from '../types/Activity';
import { ProcessingStatus } from '../types/LLM';

// Sample activities for different categories and time periods
export const mockActivities: ActivityLog[] = [
  {
    id: 'activity-1',
    timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString(), // 5 minutes ago
    title: 'Learning React Testing Library',
    description: 'Reading documentation and examples for testing React components with Jest and React Testing Library',
    applicationName: 'Google Chrome',
    windowTitle: 'React Testing Library Documentation - Chrome',
    category: 'learning',
    subcategory: 'programming',
    tags: ['react', 'testing', 'documentation'],
    confidenceScore: 0.92,
    rawText: 'React Testing Library Documentation\n\nInstallation\nnpm install --save-dev @testing-library/react\n\nExample\nimport { render, screen } from "@testing-library/react";\nimport userEvent from "@testing-library/user-event";\nimport { Button } from "./Button";\n\ntest("renders button with text", () => {\n  render(<Button>Click me</Button>);\n  expect(screen.getByRole("button")).toHaveTextContent("Click me");\n});',
    summary: 'User is learning about React Testing Library by reading official documentation and studying code examples for testing React components.',
    keyTopics: ['React Testing Library', 'Jest', 'Component Testing', 'JavaScript Testing'],
    url: 'https://testing-library.com/docs/react-testing-library/intro/',
    created_at: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
  },
  {
    id: 'activity-2',
    timestamp: new Date(Date.now() - 1000 * 60 * 15).toISOString(), // 15 minutes ago
    title: 'Debugging TypeScript Interface Error',
    description: 'Fixing type compatibility issues between component props and interface definitions',
    applicationName: 'Visual Studio Code',
    windowTitle: 'ActivityStore.ts - FlowState - Visual Studio Code',
    category: 'solving',
    subcategory: 'debugging',
    tags: ['typescript', 'debugging', 'interfaces'],
    confidenceScore: 0.88,
    rawText: 'interface ActivityStore {\n  activities: ActivityLog[];\n  selectedFilter: TimeFilter;\n  isLoading: boolean;\n  error: string | null;\n}\n\nType \'string\' is not assignable to type \'TimeFilter\'.\nProperty \'timestamp\' is missing in type \'{ title: string; description: string; }\' but required in type \'ActivityLog\'.',
    summary: 'User is debugging TypeScript compilation errors related to interface definitions and type compatibility in their Zustand store.',
    keyTopics: ['TypeScript', 'Interface Design', 'Type Safety', 'Zustand'],
    created_at: new Date(Date.now() - 1000 * 60 * 15).toISOString(),
  },
  {
    id: 'activity-3',
    timestamp: new Date(Date.now() - 1000 * 60 * 45).toISOString(), // 45 minutes ago
    title: 'Designing FlowState UI Components',
    description: 'Creating wireframes and component specifications for the activity timeline and sidebar',
    applicationName: 'Figma',
    windowTitle: 'FlowState UI Design - Figma',
    category: 'achieving',
    subcategory: 'design',
    tags: ['ui-design', 'figma', 'wireframes'],
    confidenceScore: 0.95,
    rawText: 'FlowState Desktop App\n\nSidebar Components:\n- Time Filter Buttons (Today, Week, Month, All)\n- Activity Counts\n- Search Bar\n- Settings Button\n\nMain Timeline:\n- Activity Cards\n- Date Separators\n- Infinite Scroll\n- Empty State\n\nFloating Widget:\n- Capture Button\n- Drag Handle\n- Status Indicator',
    summary: 'User is designing the user interface for FlowState application, creating wireframes and defining component specifications.',
    keyTopics: ['UI Design', 'Component Architecture', 'User Experience', 'Figma'],
    created_at: new Date(Date.now() - 1000 * 60 * 45).toISOString(),
  },
  {
    id: 'activity-4',
    timestamp: new Date(Date.now() - 1000 * 60 * 60).toISOString(), // 1 hour ago
    title: 'Reading Tauri Documentation',
    description: 'Understanding Tauri framework capabilities and API for building desktop applications',
    applicationName: 'Safari',
    windowTitle: 'Tauri | Build smaller, faster, and more secure desktop applications - Safari',
    category: 'learning',
    subcategory: 'frameworks',
    tags: ['tauri', 'desktop-development', 'rust'],
    confidenceScore: 0.89,
    rawText: 'Tauri Documentation\n\nTauri is a toolkit for building desktop applications using web technologies like HTML, CSS, and JavaScript, with a Rust backend.\n\nKey Features:\n- Small bundle sizes\n- Security-focused\n- Cross-platform\n- Native system integration\n\nAPI Overview:\n- invoke() - Call Rust commands from frontend\n- listen() - Event system\n- window management\n- file system access',
    summary: 'User is studying Tauri framework documentation to understand how to build cross-platform desktop applications.',
    keyTopics: ['Tauri', 'Desktop Development', 'Rust', 'Cross-platform'],
    url: 'https://tauri.app/',
    created_at: new Date(Date.now() - 1000 * 60 * 60).toISOString(),
  },
  {
    id: 'activity-5',
    timestamp: new Date(Date.now() - 1000 * 60 * 90).toISOString(), // 1.5 hours ago
    title: 'Watching YouTube Tutorial on State Management',
    description: 'Learning about Zustand state management patterns and best practices',
    applicationName: 'YouTube',
    windowTitle: 'Zustand State Management Tutorial - React - YouTube',
    category: 'viewing',
    subcategory: 'tutorial',
    tags: ['zustand', 'state-management', 'react', 'tutorial'],
    confidenceScore: 0.94,
    rawText: 'Zustand State Management Tutorial\n\n0:00 Introduction to Zustand\n2:15 Installation and Setup\n5:30 Creating Your First Store\n8:45 Using State in Components\n12:20 Advanced Patterns\n15:10 Best Practices\n\nZustand is a lightweight state management library for React. It provides a simple API for creating stores and managing state without boilerplate.',
    summary: 'User is watching an educational YouTube tutorial about Zustand state management library for React applications.',
    keyTopics: ['Zustand', 'State Management', 'React', 'Tutorial'],
    url: 'https://youtube.com/watch?v=abc123',
    created_at: new Date(Date.now() - 1000 * 60 * 90).toISOString(),
  },
];

// Mock activities for different time periods
export const todayActivities = mockActivities.slice(0, 3);
export const weekActivities = mockActivities;
export const monthActivities = [
  ...mockActivities,
  ...Array.from({ length: 10 }, (_, index) => ({
    ...mockActivities[0],
    id: `week-activity-${index}`,
    timestamp: new Date(Date.now() - 1000 * 60 * 60 * 24 * (index + 2)).toISOString(),
    title: `Week Activity ${index + 1}`,
  })),
];

// Processing steps mock data
export const mockProcessingSteps: ProcessingStep[] = [
  { id: 0, label: 'Capturing Screenshot', isComplete: true, isCurrent: false, isError: false },
  { id: 1, label: 'Extracting Text (OCR)', isComplete: true, isCurrent: false, isError: false },
  { id: 2, label: 'AI Analysis', isComplete: false, isCurrent: true, isError: false },
  { id: 3, label: 'Saving Activity', isComplete: false, isCurrent: false, isError: false },
];

export const mockProcessingStatus: ProcessingStatus = {
  isProcessing: true,
  currentStep: 2,
  totalSteps: 4,
  statusMessage: 'Analyzing content with AI...',
  progress: 50,
};

// Error scenarios
export const mockErrorActivity: ActivityLog = {
  id: 'error-activity',
  timestamp: new Date().toISOString(),
  title: 'Failed Activity Processing',
  description: 'This activity failed to process correctly',
  applicationName: 'Unknown',
  windowTitle: 'Error',
  category: 'other',
  subcategory: 'error',
  tags: ['error'],
  confidenceScore: 0.1,
  rawText: 'Error: Could not extract text from screenshot',
  summary: 'Activity processing encountered an error',
  keyTopics: ['Error'],
  created_at: new Date().toISOString(),
};

// Empty state data
export const emptyActivities: ActivityLog[] = [];

// Large dataset for performance testing
export const largeActivityDataset: ActivityLog[] = Array.from({ length: 1000 }, (_, index) => ({
  ...mockActivities[index % mockActivities.length],
  id: `large-dataset-${index}`,
  timestamp: new Date(Date.now() - index * 60000).toISOString(),
  title: `Large Dataset Activity ${index + 1}`,
}));

// Activity counts mock data
export const mockActivityCounts = {
  today: 5,
  week: 23,
  month: 156,
  all: 892,
};

// Categories distribution
export const mockCategoryData = {
  learning: 45,
  viewing: 23,
  achieving: 18,
  solving: 14,
};

// Export utility functions
export const getActivitiesByCategory = (category: ActivityLog['category']) => {
  return mockActivities.filter(activity => activity.category === category);
};

export const getActivitiesByTimeRange = (hours: number) => {
  const cutoff = new Date(Date.now() - hours * 60 * 60 * 1000);
  return mockActivities.filter(activity => new Date(activity.timestamp) > cutoff);
};

export const createTestActivity = (overrides: Partial<ActivityLog> = {}): ActivityLog => ({
  id: 'test-activity',
  timestamp: new Date().toISOString(),
  title: 'Test Activity',
  description: 'A test activity for unit testing',
  applicationName: 'Test App',
  windowTitle: 'Test Window',
  category: 'learning',
  subcategory: 'testing',
  tags: ['test'],
  confidenceScore: 0.9,
  rawText: 'Test content',
  summary: 'Test summary',
  keyTopics: ['Testing'],
  created_at: new Date().toISOString(),
  ...overrides,
});
