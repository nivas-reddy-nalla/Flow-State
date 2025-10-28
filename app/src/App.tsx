import { useState, useEffect } from 'react';
import './App.css';
import { tauriService } from './services/tauriService';
import { ActivityLog } from './types/Activity';

function App() {
  const [backendStatus, setBackendStatus] = useState<{ running: boolean; model?: string }>({ running: false });
  const [activities, setActivities] = useState<ActivityLog[]>([]);
  const [capturedImage, setCapturedImage] = useState<string | null>(null);
  const [testResults, setTestResults] = useState<string[]>([]);
  // Simple filter state for e2e tests
  const [selectedFilter, setSelectedFilter] = useState<'today' | 'week' | 'month' | 'all'>('today');
  // Manual app name for testing
  const [manualAppName, setManualAppName] = useState<string>('');
  const [showOcrText, setShowOcrText] = useState<boolean>(false);
  const [ollamaAvailable, setOllamaAvailable] = useState<boolean | null>(null);

  const addTestResult = (message: string) => {
    setTestResults(prev => [...prev.slice(-4), `${new Date().toLocaleTimeString()}: ${message}`]);
  };

  useEffect(() => {
    // Subscribe to backend status changes
    const unlisten = tauriService.onBackendStatusChanged((status) => {
      setBackendStatus({ running: status.running, model: status.model ?? undefined });
      addTestResult(`Backend status changed: ${status.running ? 'running' : 'stopped'} (${status.model ?? 'no model'})`);
    });

    // Check and request screen recording permissions on first run
    const permissionsRequested = localStorage.getItem('fs-permissions-requested');
    if (!permissionsRequested) {
      tauriService.requestScreenPermissions().then(result => {
        if (result.success) {
          localStorage.setItem('fs-permissions-requested', 'true');
          addTestResult(`Screen permissions: ${result.data ? 'granted' : 'denied'}`);
        }
      });
    }

    // Initial status check and auto-start backend if needed
    tauriService.checkBackendStatus().then(result => {
      if (result.success && result.data) {
        setBackendStatus(result.data);
        
        // Auto-start backend if not running
        if (!result.data.running) {
          addTestResult('Backend not running, starting automatically...');
          tauriService.startPythonBackend().then(startResult => {
            if (startResult.success) {
              addTestResult('Backend started successfully');
              // Re-check status after starting
              setTimeout(() => {
                tauriService.checkBackendStatus().then(recheckResult => {
                  if (recheckResult.success && recheckResult.data) {
                    setBackendStatus(recheckResult.data);
                  }
                });
              }, 1000);
            } else {
              addTestResult(`Failed to start backend: ${startResult.error}`);
            }
          });
        }
      }
    });

    return () => {
      unlisten.then(fn => fn());
    };
  }, []);

  const handleCaptureScreen = async () => {
    const result = await tauriService.captureScreen();
    if (result.success && result.data) {
      setCapturedImage(result.data);
      addTestResult('Screenshot captured successfully');
    } else {
      addTestResult(`Screenshot failed: ${result.error}`);
    }
  };

  const handleRequestPermissions = async () => {
    const result = await tauriService.requestScreenPermissions();
    if (result.success) {
      addTestResult(`Permissions: ${result.data ? 'granted' : 'denied'}`);
    } else {
      addTestResult(`Permission request failed: ${result.error}`);
    }
  };

  const handleCaptureAndProcess = async () => {
    const result = await tauriService.captureAndProcess();
    if (result.success && result.data) {
      setActivities(prev => [result.data!, ...prev]);
      addTestResult('Captured and processed new activity');
      // Clear screenshot after successful processing
      setCapturedImage(null);
      
      // Check if LLM processing was available (confidence > 0.5 indicates LLM analysis)
      if (result.data.confidenceScore < 0.5) {
        setOllamaAvailable(false);
      } else {
        setOllamaAvailable(true);
      }
    } else {
      addTestResult(`Capture & process failed: ${result.error}`);
      // Check if error is related to Ollama
      if (result.error?.includes('ollama') || result.error?.includes('LLM')) {
        setOllamaAvailable(false);
      }
    }
  };

  const handleCaptureAndProcessWithName = async () => {
    if (!manualAppName.trim()) {
      addTestResult('Please enter an app name first');
      return;
    }
    
    // For now, use the regular capture_and_process
    // In a real implementation, we'd pass the manual app name to the backend
    const result = await tauriService.captureAndProcess();
    if (result.success && result.data) {
      // Override the app name in the result
      const activityWithManualName = {
        ...result.data,
        applicationName: manualAppName,
        title: `Activity in ${manualAppName}`
      };
      setActivities(prev => [activityWithManualName, ...prev]);
      addTestResult(`Processed with manual app name: ${manualAppName}`);
      setCapturedImage(null);
    } else {
      addTestResult(`Capture & process failed: ${result.error}`);
    }
  };

  const handleLoadActivities = async () => {
    const result = await tauriService.loadActivities();
    if (result.success && result.data) {
      setActivities(result.data);
      addTestResult(`Loaded ${result.data.length} activities`);
    } else {
      addTestResult(`Load activities failed: ${result.error}`);
    }
  };

  const handleStartBackend = async () => {
    const result = await tauriService.startPythonBackend();
    if (result.success) {
      addTestResult('Backend start command sent');
    } else {
      addTestResult(`Start backend failed: ${result.error}`);
    }
  };

  const handleStopBackend = async () => {
    const result = await tauriService.stopPythonBackend();
    if (result.success) {
      addTestResult('Backend stop command sent');
    } else {
      addTestResult(`Stop backend failed: ${result.error}`);
    }
  };

  const toggleDarkMode = () => {
    const html = document.documentElement;
    if (html.classList.contains('dark')) {
      html.classList.remove('dark');
    } else {
      html.classList.add('dark');
    }
  };

  return (
    <div className="flex h-screen bg-gray-50 dark:bg-gray-900" data-testid="app-container">
      {/* Sidebar Navigation */}
      <aside className="w-64 border-r border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800" data-testid="sidebar">
        <div className="p-4">
          <h1 className="text-xl font-bold text-gray-900 dark:text-white">
            FlowState
          </h1>
        </div>
        
        <nav className="mt-8 space-y-2 px-4">
          <div className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-4">
            Time Filters
          </div>
          
          <button
            onClick={() => setSelectedFilter('today')}
            data-testid="filter-today"
            className={`w-full flex items-center justify-between px-3 py-2 text-sm rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-left text-gray-700 dark:text-gray-300 ${selectedFilter === 'today' ? 'active' : ''}`}
          >
            <div className="flex items-center">
              <span className="mr-3">📅</span>
              Today
            </div>
            <span className="text-xs bg-gray-200 dark:bg-gray-600 px-2 py-1 rounded">{activities.length}</span>
          </button>
          
          <button
            onClick={() => setSelectedFilter('week')}
            data-testid="filter-week"
            className={`w-full flex items-center justify-between px-3 py-2 text-sm rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-left text-gray-700 dark:text-gray-300 ${selectedFilter === 'week' ? 'active' : ''}`}
          >
            <div className="flex items-center">
              <span className="mr-3">📊</span>
              This Week
            </div>
            <span className="text-xs bg-gray-200 dark:bg-gray-600 px-2 py-1 rounded">0</span>
          </button>
          
          <button
            onClick={() => setSelectedFilter('month')}
            data-testid="filter-month"
            className={`w-full flex items-center justify-between px-3 py-2 text-sm rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-left text-gray-700 dark:text-gray-300 ${selectedFilter === 'month' ? 'active' : ''}`}
          >
            <div className="flex items-center">
              <span className="mr-3">📈</span>
              This Month
            </div>
            <span className="text-xs bg-gray-200 dark:bg-gray-600 px-2 py-1 rounded">0</span>
          </button>
          
          <button
            onClick={() => setSelectedFilter('all')}
            data-testid="filter-all"
            className={`w-full flex items-center justify-between px-3 py-2 text-sm rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-left text-gray-700 dark:text-gray-300 ${selectedFilter === 'all' ? 'active' : ''}`}
          >
            <div className="flex items-center">
              <span className="mr-3">📋</span>
              All Activities
            </div>
            <span className="text-xs bg-gray-200 dark:bg-gray-600 px-2 py-1 rounded">{activities.length}</span>
          </button>
        </nav>
        
        {/* Backend Status */}
        <div className="absolute bottom-4 left-4 right-4">
          <div className="flex items-center text-xs text-gray-500 dark:text-gray-400">
            <div className={`w-2 h-2 rounded-full mr-2 ${backendStatus.running ? 'bg-green-500' : 'bg-gray-400'}`}></div>
            {backendStatus.running ? `Backend: ${backendStatus.model}` : 'Backend Stopped'}
          </div>
        </div>
      </aside>
      
      {/* Main Content Area */}
      <main className="flex-1 overflow-hidden flex flex-col" data-testid="main-content">
        <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
              Tauri Command Testing
            </h2>
            <div className="flex items-center gap-2">
              <button
                data-testid="dark-mode-toggle"
                onClick={toggleDarkMode}
                className="px-3 py-2 bg-gray-700 text-white rounded-lg hover:bg-gray-800 transition-colors"
              >
                Toggle Dark Mode
              </button>
              <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
                Settings
              </button>
            </div>
          </div>
        </header>
        
        {/* Ollama Status Banner */}
        {ollamaAvailable === false && (
          <div className="bg-yellow-50 dark:bg-yellow-900/20 border-b border-yellow-200 dark:border-yellow-800 px-6 py-3">
            <div className="flex items-center gap-2 text-sm text-yellow-800 dark:text-yellow-200">
              <span>⚠️</span>
              <span>Deep analysis unavailable - OCR-only mode active. Activities will be captured with text extraction only.</span>
            </div>
          </div>
        )}
        
        <div className="flex-1 p-6 overflow-auto">
          {/* Test Interface */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Command Buttons */}
            <div className="space-y-4">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Test Commands</h3>
              
              {/* Manual App Name Input */}
              <div className="flex gap-2">
                <input
                  type="text"
                  placeholder="Enter app name manually (e.g., Cursor, Safari)"
                  value={manualAppName}
                  onChange={(e) => setManualAppName(e.target.value)}
                  className="flex-1 px-3 py-2 border rounded-lg dark:bg-gray-700 dark:text-white"
                />
                <button
                  onClick={handleCaptureAndProcessWithName}
                  className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm"
                >
                  🎯 Process
                </button>
              </div>
              
              <div className="grid grid-cols-2 gap-3">
                <button 
                  onClick={handleCaptureScreen}
                  data-testid="capture-button"
                  className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors text-sm"
                >
                  📸 Capture Screen
                </button>
                
                <button 
                  onClick={handleRequestPermissions}
                  className="px-4 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-700 transition-colors text-sm"
                >
                  🔐 Request Permissions
                </button>
                
                <button 
                  onClick={handleCaptureAndProcess}
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm"
                >
                  🎯 Capture & Process
                </button>
                
                <button 
                  onClick={handleLoadActivities}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
                >
                  📋 Load Activities
                </button>
                
                <button 
                  onClick={handleStartBackend}
                  disabled={backendStatus.running}
                  className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors text-sm disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  ▶️ Start Backend
                </button>
                
                <button 
                  onClick={handleStopBackend}
                  disabled={!backendStatus.running}
                  className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors text-sm disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  ⏹️ Stop Backend
                </button>
              </div>
              
              {/* Test Results */}
              <div className="mt-6">
                <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">Recent Results:</h4>
                <div className="bg-gray-100 dark:bg-gray-800 rounded-lg p-3 h-32 overflow-y-auto">
                  {testResults.length === 0 ? (
                    <p className="text-sm text-gray-500 dark:text-gray-400">No tests run yet...</p>
                  ) : (
                    testResults.map((result, index) => (
                      <div key={index} className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                        {result}
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
            
            {/* Results / Timeline Display - Always present for e2e */}
            <div className="space-y-4" data-testid="activity-timeline">
              {/* Screenshot Preview */}
              {capturedImage && (
                <div>
                  <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">Last Screenshot:</h4>
                  <img 
                    src={`data:image/png;base64,${capturedImage}`} 
                    alt="Captured screenshot"
                    className="max-w-full h-32 object-contain border rounded-lg"
                  />
                </div>
              )}
              
              {/* Activities or Empty State */}
              {activities.length > 0 ? (
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                      Activities ({activities.length}):
                    </h4>
                    <button
                      onClick={() => setShowOcrText(!showOcrText)}
                      className="text-xs px-2 py-1 bg-gray-200 dark:bg-gray-700 rounded hover:bg-gray-300 dark:hover:bg-gray-600"
                    >
                      {showOcrText ? 'Hide' : 'Show'} OCR Text
                    </button>
                  </div>
                  <div className="bg-white dark:bg-gray-800 rounded-lg border max-h-64 overflow-y-auto">
                    {activities.map((activity) => (
                      <div key={activity.id} data-testid="activity-card" className="p-3 border-b last:border-b-0">
                        <div className="text-sm font-medium text-gray-900 dark:text-white">
                          {activity.title}
                        </div>
                        <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                          {activity.category} • {activity.subcategory} • {activity.applicationName}
                        </div>
                        <div className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                          Confidence: {(activity.confidenceScore * 100).toFixed(0)}%
                        </div>
                        {showOcrText && activity.rawText && (
                          <div className="mt-2 p-2 bg-gray-100 dark:bg-gray-700 rounded text-xs">
                            <div className="font-semibold mb-1">OCR Text ({activity.rawText.length} chars):</div>
                            <div className="whitespace-pre-wrap break-words max-h-32 overflow-y-auto">
                              {activity.rawText}
                            </div>
                          </div>
                        )}
                        {activity.summary && (
                          <div className="text-xs text-gray-600 dark:text-gray-400 mt-1 italic">
                            Summary: {activity.summary}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div data-testid="empty-state" className="text-sm text-gray-500 dark:text-gray-400">
                  No activities yet.
                </div>
              )}
            </div>
          </div>
        </div>
      </main>
      
      {/* Floating Screenshot + Process Widget */}
      <button 
        onClick={handleCaptureAndProcess}
        className="fixed top-20 right-6 w-16 h-16 bg-blue-600 hover:bg-blue-700 text-white rounded-full shadow-lg flex flex-col items-center justify-center transition-all hover:scale-105"
        data-testid="floating-widget"
        title="Capture screen and run OCR + LLM"
      >
        <span className="text-2xl">📸</span>
        <span className="text-[10px] font-semibold">Auto</span>
      </button>
    </div>
  );
}

export default App;
