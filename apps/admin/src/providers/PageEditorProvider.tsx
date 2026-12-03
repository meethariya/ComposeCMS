'use client';

import { PageEditorContext, SiteDataType } from '@/contexts/pageEditorContext';
import { useState } from 'react';

interface Props {
  children: React.ReactNode;
}

export default function PageEditorProvider({ children }: Props) {
  const [site, setSite] = useState<SiteDataType | undefined>(undefined);
  const [currentPage, setCurrentPage] = useState<string | undefined>('/');
  const [editingHost, setEditingHost] = useState('http://localhost:3000');

  return (
    <PageEditorContext.Provider
      value={{
        site,
        setSite,
        currentPage,
        setCurrentPage,
        editingHost,
        setEditingHost,
      }}
    >
      {children}
    </PageEditorContext.Provider>
  );
}
