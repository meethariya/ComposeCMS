'use client';

import { PublishJobContext } from '@/contexts/publishJobContext';
import { ReactNode, useState } from 'react';

export function PublishJobProvider({ children }: { children: ReactNode }) {
  const [selectedJobId, setSelectedJobId] = useState<string | undefined>(undefined);
  const [totalJobs, setTotalJobs] = useState<number | undefined>(undefined);

  return (
    <PublishJobContext.Provider
      value={{
        selectedJobId,
        setSelectedJobId,
        totalJobs,
        setTotalJobs,
      }}
    >
      {children}
    </PublishJobContext.Provider>
  );
}
