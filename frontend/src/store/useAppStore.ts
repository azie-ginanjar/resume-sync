import { create } from 'zustand';
import { ATSDocumentPayload } from '../api/client';

export type AppView = 'UPLOAD' | 'PROCESSING' | 'REVIEW';

interface AppState {
  currentView: AppView;
  taskId: string | null;
  documentPayload: ATSDocumentPayload | null;
  creditBalance: number;
  
  // Actions
  setCurrentView: (view: AppView) => void;
  setTaskId: (id: string | null) => void;
  setDocumentPayload: (payload: ATSDocumentPayload | null) => void;
  setCreditBalance: (balance: number) => void;
  resetApp: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  currentView: 'UPLOAD',
  taskId: null,
  documentPayload: null,
  creditBalance: 1, // Mock balance for MVP

  setCurrentView: (view) => set({ currentView: view }),
  setTaskId: (id) => set({ taskId: id }),
  setDocumentPayload: (payload) => set({ documentPayload: payload }),
  setCreditBalance: (balance) => set({ creditBalance: balance }),
  
  resetApp: () => set({
    currentView: 'UPLOAD',
    taskId: null,
    documentPayload: null,
  }),
}));
