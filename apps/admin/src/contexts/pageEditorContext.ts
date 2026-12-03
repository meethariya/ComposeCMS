'use client';

import { GetAllSitesQuery } from '@/graphql/queries/site.generated';
import { createContext, Dispatch, SetStateAction, useContext } from 'react';

export type SiteDataType = Omit<GetAllSitesQuery['sites'][number], '__typename'>;

type PageEditorContextValue = {
  site: SiteDataType | undefined;
  setSite: Dispatch<SetStateAction<SiteDataType | undefined>>;
  editingHost: string;
  setEditingHost: Dispatch<SetStateAction<string>>;
  currentPage: string | undefined;
  setCurrentPage: Dispatch<SetStateAction<string | undefined>>;
};

export const PageEditorContext = createContext<PageEditorContextValue | undefined>(undefined);

export function usePageEditorContext() {
  const context = useContext(PageEditorContext);

  if (!context) throw new Error('usePageEditorContext must be used within PageEditorProvider');

  return context;
}
