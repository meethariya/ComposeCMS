'use client';

import { PresentationContext, PresentationRoute } from '@/types/__generated__/graphql';
import { createContext, useContext } from 'react';

export interface ComposeCMSContextValue {
  route: PresentationRoute;
  context: PresentationContext;
}

const ComposeCMSContext = createContext<ComposeCMSContextValue | null>(null);

export function useComposeCMS(): ComposeCMSContextValue {
  const context = useContext(ComposeCMSContext);

  if (!context) {
    throw new Error('useComposeCMS must be used within a ComposeCMSProvider');
  }

  return context;
}

export { ComposeCMSContext };
