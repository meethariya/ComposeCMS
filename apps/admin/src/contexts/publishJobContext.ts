'use client';

import { createContext, Dispatch, SetStateAction, useContext } from 'react';

type PublishJobContextValue = {
  selectedJobId?: string;
  setSelectedJobId: Dispatch<SetStateAction<string | undefined>>;
  totalJobs?: number;
  setTotalJobs: Dispatch<SetStateAction<number | undefined>>;
};

export const PublishJobContext = createContext<PublishJobContextValue | undefined>(undefined);

export function usePublishJobContext() {
  const context = useContext(PublishJobContext);

  if (!context) throw new Error('usePublishJobContext must be used within PublishJobProvider');

  return context;
}
