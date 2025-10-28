import { invoke } from '@tauri-apps/api/core';
import { listen } from '@tauri-apps/api/event';
import { ActivityLog } from '../types/Activity';
import { LLMRequest, LLMResponse, TauriResponse } from '../types/LLM';

export class TauriService {
  private maxRetries = 2;
  private retryDelay = 1000; // ms
  
  /**
   * Execute a Tauri command with retry logic
   */
  private async executeWithRetry<T>(
    fn: () => Promise<T>,
    retries: number = this.maxRetries
  ): Promise<T> {
    try {
      return await fn();
    } catch (error) {
      if (retries > 0) {
        await new Promise(resolve => setTimeout(resolve, this.retryDelay));
        return this.executeWithRetry(fn, retries - 1);
      }
      throw error;
    }
  }
  // Screenshot capture
  async captureScreen(): Promise<TauriResponse<string>> {
    try {
      const result = await invoke<string>('capture_screen');
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }
  
  // Python LLM communication
  async processWithLLM(request: LLMRequest): Promise<TauriResponse<LLMResponse>> {
    try {
      const result = await invoke<LLMResponse>('process_with_llm', { request });
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }
  
  // System permissions
  async requestScreenPermissions(): Promise<TauriResponse<boolean>> {
    try {
      const result = await invoke<boolean>('request_screen_permissions');
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }
  
  // Activity storage
  async saveActivity(activity: ActivityLog): Promise<TauriResponse<string>> {
    try {
      const result = await invoke<string>('save_activity', { activity });
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }
  
  async loadActivities(filter?: string): Promise<TauriResponse<ActivityLog[]>> {
    try {
      const result = await invoke<ActivityLog[]>('load_activities', { filter });
      const activities = result;
      return { success: true, data: activities };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }

  // Complete screenshot processing pipeline
  async captureAndProcess(): Promise<TauriResponse<ActivityLog>> {
    try {
      const result = await this.executeWithRetry(() => 
        invoke<ActivityLog>('capture_and_process')
      );
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }

  // Backend status
  async checkBackendStatus(): Promise<TauriResponse<{ running: boolean; model?: string }>> {
    try {
      const result = await this.executeWithRetry(() => 
        invoke<{ running: boolean; model?: string }>('check_backend_status'),
        1  // Only 1 retry for status checks
      );
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }

  async startPythonBackend(): Promise<TauriResponse<boolean>> {
    try {
      const result = await this.executeWithRetry(() => 
        invoke<boolean>('start_python_backend')
      );
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }

  async stopPythonBackend(): Promise<TauriResponse<boolean>> {
    try {
      const result = await invoke<boolean>('stop_python_backend');
      return { success: true, data: result };
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }

  // Event subscription
  onBackendStatusChanged(handler: (payload: { running: boolean; model?: string | null }) => void) {
    return listen('backend_status_changed', (event) => {
      // @ts-ignore - event.payload is unknown
      handler(event.payload);
    });
  }
}

export const tauriService = new TauriService(); 