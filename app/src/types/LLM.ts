// LLM type definitions for FlowState

import { ActivityLog } from './Activity';

export interface ProcessingStatus {
  isProcessing: boolean;
  currentStep: number;
  totalSteps: number;
  statusMessage: string;
  progress: number;
}

export interface ProcessingStep {
  id: number;
  label: string;
  isComplete: boolean;
  isCurrent: boolean;
  isError: boolean;
}

export interface LLMRequest {
  applicationName: string;
  windowTitle: string;
  rawText: string;
  url?: string;
  timestamp: string;
}

export interface LLMResponse {
  success: boolean;
  activity?: ActivityLog;
  error?: string;
  processingTime?: number;
}

export interface LLMConfig {
  model: string;
  temperature: number;
  maxTokens: number;
  timeout: number;
}

// Processing states
export type ProcessingState = 'idle' | 'capturing' | 'ocr' | 'analyzing' | 'saving' | 'complete' | 'error';

// Tauri response wrapper
export interface TauriResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}

// Error types
export interface ProcessingError {
  step: string;
  message: string;
  code?: string;
  timestamp: string;
} 