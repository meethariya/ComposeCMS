'use client';

import { useContentTreeActions } from '@/hooks/useContentTreeActions';
import { createContext, useContext } from 'react';

export type ContentTreeContextValue = ReturnType<typeof useContentTreeActions>;

export const ContentTreeContext = createContext<ContentTreeContextValue | undefined>(undefined);

export function useContentTreeContext() {
  const context = useContext(ContentTreeContext);

  if (!context) throw new Error('useContentTreeContext must be used within ContentTreeProvider');

  return context;
}
