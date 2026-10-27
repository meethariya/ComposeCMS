'use client';

import { Page } from '@/types/__generated__/graphql';
import type { ReactNode } from 'react';
import { ComposeCMSContext } from './ComposeCMSContext';

export interface ComposeCMSProviderProps {
  page: Page;
  children: ReactNode;
}

export function ComposeCMSProvider({ page, children }: ComposeCMSProviderProps) {
  return (
    <ComposeCMSContext.Provider
      value={{
        context: page.context,
        route: page.route,
      }}
    >
      {children}
    </ComposeCMSContext.Provider>
  );
}
