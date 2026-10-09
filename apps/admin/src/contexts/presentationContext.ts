'use client';

import PresentationAction from '@/types/PresentationDispatch';
import { ActionDispatch, createContext, useContext } from 'react';

type PresentationContextValue = {
  itemId: string;
  itemNodeId: string;
  dispatch: ActionDispatch<[action: PresentationAction]>;
};

export const PresentationContext = createContext<PresentationContextValue | undefined>(undefined);

export function usePresentationContext() {
  const context = useContext(PresentationContext);

  if (!context) throw new Error('usePresentationContext must be used within PresentationProvider');

  return context;
}
