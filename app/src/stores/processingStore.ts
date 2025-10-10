import { create } from 'zustand';
import { ProcessingStatus, ProcessingStep } from '../types/LLM';

interface ProcessingStore {
  // State
  isProcessing: boolean;
  currentStep: number;
  totalSteps: number;
  statusMessage: string;
  progress: number;
  steps: ProcessingStep[];
  
  // Actions
  setProcessing: (processing: boolean) => void;
  setCurrentStep: (step: number) => void;
  setStatusMessage: (message: string) => void;
  setProgress: (progress: number) => void;
  setSteps: (steps: ProcessingStep[]) => void;
  updateStep: (stepId: number, updates: Partial<ProcessingStep>) => void;
  resetProcessing: () => void;
  
  // Computed
  processingStatus: ProcessingStatus;
}

const defaultSteps: ProcessingStep[] = [
  { id: 0, label: 'Capturing Screenshot', isComplete: false, isCurrent: false, isError: false },
  { id: 1, label: 'Extracting Text (OCR)', isComplete: false, isCurrent: false, isError: false },
  { id: 2, label: 'AI Analysis', isComplete: false, isCurrent: false, isError: false },
  { id: 3, label: 'Saving Activity', isComplete: false, isCurrent: false, isError: false },
];

const useProcessingStore = create<ProcessingStore>((set, get) => ({
  // Initial state
  isProcessing: false,
  currentStep: 0,
  totalSteps: defaultSteps.length,
  statusMessage: '',
  progress: 0,
  steps: defaultSteps,
  
  // Actions
  setProcessing: (processing) => set({ isProcessing: processing }),
  
  setCurrentStep: (step) => set(state => ({ 
    currentStep: step,
    progress: Math.round((step / state.totalSteps) * 100)
  })),
  
  setStatusMessage: (message) => set({ statusMessage: message }),
  
  setProgress: (progress) => set({ progress }),
  
  setSteps: (steps) => set({ steps, totalSteps: steps.length }),
  
  updateStep: (stepId, updates) => set(state => ({
    steps: state.steps.map(step => 
      step.id === stepId ? { ...step, ...updates } : step
    )
  })),
  
  resetProcessing: () => set({
    isProcessing: false,
    currentStep: 0,
    statusMessage: '',
    progress: 0,
    steps: defaultSteps.map(step => ({
      ...step,
      isComplete: false,
      isCurrent: false,
      isError: false
    }))
  }),
  
  // Computed
  get processingStatus() {
    const state = get();
    return {
      isProcessing: state.isProcessing,
      currentStep: state.currentStep,
      totalSteps: state.totalSteps,
      statusMessage: state.statusMessage,
      progress: state.progress
    };
  }
}));

export default useProcessingStore; 