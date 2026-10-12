'use client';

import type { ReactNode } from 'react';
import { Presentation } from '../types/__generated__/graphql';
import { ComposeCMSContext } from './ComposeCMSContext';

export interface ComposeCMSProviderProps {
  page: Presentation;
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
