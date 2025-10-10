import { create } from 'zustand';

interface UIStore {
  // Theme & Appearance
  isDarkMode: boolean;
  
  // Layout State
  isSidebarCollapsed: boolean;
  sidebarWidth: number;
  
  // Widget State
  isFloatingWidgetVisible: boolean;
  floatingWidgetPosition: { x: number; y: number };
  
  // Modal States
  isSettingsModalOpen: boolean;
  isActivityDetailModalOpen: boolean;
  isExportModalOpen: boolean;
  
  // Loading & Error States
  globalError: string | null;
  isAppLoading: boolean;
  
  // Search & Filter UI
  isSearchExpanded: boolean;
  searchQuery: string;
  
  // Actions - Theme
  toggleDarkMode: () => void;
  setDarkMode: (isDark: boolean) => void;
  
  // Actions - Layout
  toggleSidebar: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  setSidebarWidth: (width: number) => void;
  
  // Actions - Widget
  toggleFloatingWidget: () => void;
  setFloatingWidgetVisible: (visible: boolean) => void;
  setFloatingWidgetPosition: (position: { x: number; y: number }) => void;
  
  // Actions - Modals
  openSettingsModal: () => void;
  closeSettingsModal: () => void;
  openActivityDetailModal: () => void;
  closeActivityDetailModal: () => void;
  openExportModal: () => void;
  closeExportModal: () => void;
  closeAllModals: () => void;
  
  // Actions - Global State
  setGlobalError: (error: string | null) => void;
  clearGlobalError: () => void;
  setAppLoading: (loading: boolean) => void;
  
  // Actions - Search
  setSearchExpanded: (expanded: boolean) => void;
  setSearchQuery: (query: string) => void;
  clearSearch: () => void;
}

const useUIStore = create<UIStore>((set) => ({
  // Initial state - Theme & Appearance
  isDarkMode: false,
  
  // Initial state - Layout
  isSidebarCollapsed: false,
  sidebarWidth: 280,
  
  // Initial state - Widget
  isFloatingWidgetVisible: true,
  floatingWidgetPosition: { x: 50, y: 50 },
  
  // Initial state - Modals
  isSettingsModalOpen: false,
  isActivityDetailModalOpen: false,
  isExportModalOpen: false,
  
  // Initial state - Loading & Error
  globalError: null,
  isAppLoading: false,
  
  // Initial state - Search
  isSearchExpanded: false,
  searchQuery: '',
  
  // Actions - Theme
  toggleDarkMode: () => set(state => ({ isDarkMode: !state.isDarkMode })),
  setDarkMode: (isDark) => set({ isDarkMode: isDark }),
  
  // Actions - Layout
  toggleSidebar: () => set(state => ({ isSidebarCollapsed: !state.isSidebarCollapsed })),
  setSidebarCollapsed: (collapsed) => set({ isSidebarCollapsed: collapsed }),
  setSidebarWidth: (width) => set({ sidebarWidth: Math.max(200, Math.min(400, width)) }),
  
  // Actions - Widget
  toggleFloatingWidget: () => set(state => ({ isFloatingWidgetVisible: !state.isFloatingWidgetVisible })),
  setFloatingWidgetVisible: (visible) => set({ isFloatingWidgetVisible: visible }),
  setFloatingWidgetPosition: (position) => set({ floatingWidgetPosition: position }),
  
  // Actions - Modals
  openSettingsModal: () => set({ isSettingsModalOpen: true }),
  closeSettingsModal: () => set({ isSettingsModalOpen: false }),
  openActivityDetailModal: () => set({ isActivityDetailModalOpen: true }),
  closeActivityDetailModal: () => set({ isActivityDetailModalOpen: false }),
  openExportModal: () => set({ isExportModalOpen: true }),
  closeExportModal: () => set({ isExportModalOpen: false }),
  closeAllModals: () => set({
    isSettingsModalOpen: false,
    isActivityDetailModalOpen: false,
    isExportModalOpen: false,
  }),
  
  // Actions - Global State
  setGlobalError: (error) => set({ globalError: error }),
  clearGlobalError: () => set({ globalError: null }),
  setAppLoading: (loading) => set({ isAppLoading: loading }),
  
  // Actions - Search
  setSearchExpanded: (expanded) => set({ isSearchExpanded: expanded }),
  setSearchQuery: (query) => set({ searchQuery: query }),
  clearSearch: () => set({ searchQuery: '', isSearchExpanded: false }),
}));

// Helper hook for theme persistence
export const useThemeInitialization = () => {
  const { setDarkMode } = useUIStore();
  
  // Initialize theme from localStorage or system preference
  const initializeTheme = () => {
    const stored = localStorage.getItem('flowstate-theme');
    if (stored) {
      setDarkMode(stored === 'dark');
    } else {
      // Check system preference
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      setDarkMode(prefersDark);
    }
  };
  
  return { initializeTheme };
};

// Helper hook for widget position persistence
export const useWidgetPersistence = () => {
  const { setFloatingWidgetPosition } = useUIStore();
  
  const saveWidgetPosition = (position: { x: number; y: number }) => {
    localStorage.setItem('flowstate-widget-position', JSON.stringify(position));
    setFloatingWidgetPosition(position);
  };
  
  const loadWidgetPosition = () => {
    const stored = localStorage.getItem('flowstate-widget-position');
    if (stored) {
      try {
        const position = JSON.parse(stored);
        setFloatingWidgetPosition(position);
      } catch (error) {
        console.warn('Failed to parse stored widget position:', error);
      }
    }
  };
  
  return { saveWidgetPosition, loadWidgetPosition };
};

export default useUIStore;
