import '@testing-library/jest-dom';

// Mock Tauri APIs for testing
const mockTauri = {
  invoke: jest.fn(),
  listen: jest.fn(),
  emit: jest.fn(),
  event: {
    listen: jest.fn(),
    emit: jest.fn(),
  },
  window: {
    getCurrent: jest.fn(() => ({
      setTitle: jest.fn(),
      center: jest.fn(),
      requestUserAttention: jest.fn(),
    })),
    getAll: jest.fn(() => []),
  },
  app: {
    getName: jest.fn(() => Promise.resolve('FlowState')),
    getVersion: jest.fn(() => Promise.resolve('0.1.0')),
  },
  process: {
    relaunch: jest.fn(),
    exit: jest.fn(),
  },
  fs: {
    writeTextFile: jest.fn(),
    readTextFile: jest.fn(),
    createDir: jest.fn(),
    exists: jest.fn(),
  },
  path: {
    join: jest.fn((...paths) => paths.join('/')),
    dirname: jest.fn(),
    basename: jest.fn(),
  },
};

// Mock @tauri-apps/api - only mock modules that exist
jest.mock('@tauri-apps/api', () => mockTauri);
jest.mock('@tauri-apps/api/core', () => mockTauri);

// Mock window.matchMedia for dark mode testing
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: jest.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: jest.fn(), // deprecated
    removeListener: jest.fn(), // deprecated
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn(),
  })),
});

// Mock localStorage
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
};

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock
});

// Mock IntersectionObserver for virtual scrolling
(global as any).IntersectionObserver = class IntersectionObserver {
  root = null;
  rootMargin = '';
  thresholds = [];
  
  constructor() {}
  observe() {
    return null;
  }
  disconnect() {
    return null;
  }
  unobserve() {
    return null;
  }
  takeRecords() {
    return [];
  }
};

// Global test utilities
declare global {
  var mockTauriInvoke: (command: string, args?: any) => void;
}

global.mockTauriInvoke = (command: string, args?: any) => {
  mockTauri.invoke.mockImplementation((cmd) => {
    if (cmd === command) {
      return Promise.resolve(args);
    }
    return Promise.reject(new Error(`Unknown command: ${cmd}`));
  });
};

// Clean up after each test
afterEach(() => {
  jest.clearAllMocks();
  localStorageMock.clear();
});
