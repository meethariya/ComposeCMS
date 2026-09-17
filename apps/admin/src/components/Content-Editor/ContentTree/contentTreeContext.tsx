'use client';

import { useContentTreeActions } from '@/hooks/useContentTreeActions';
import { createContext, ReactNode, useContext } from 'react';

type ContentTreeContextValue = ReturnType<typeof useContentTreeActions>;

const ContentTreeContext = createContext<ContentTreeContextValue | undefined>(undefined);

export function ContentTreeProvider({ children }: { children: ReactNode }) {
  const value = useContentTreeActions();

  return <ContentTreeContext.Provider value={value}>{children}</ContentTreeContext.Provider>;
}

export function useContentTreeContext() {
  const context = useContext(ContentTreeContext);

  if (!context) throw new Error('useContentTreeContext must be used within ContentTreeProvider');

  return context;
}
