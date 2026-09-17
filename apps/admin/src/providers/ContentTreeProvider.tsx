'use client';

import { ContentTreeContext, useContentTreeContext } from '@/contexts/contentTreeContext';
import { useContentTreeActions } from '@/hooks/useContentTreeActions';
import { ReactNode } from 'react';

export function ContentTreeProvider({ children }: { children: ReactNode }) {
  const value = useContentTreeActions();

  return <ContentTreeContext.Provider value={value}>{children}</ContentTreeContext.Provider>;
}

export { useContentTreeContext };
