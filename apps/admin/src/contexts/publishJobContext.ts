'use client';

import { GetAllPublishJobsQuery } from '@/graphql/queries/publish.generated';
import {
  PublishJobFilterInput,
  PublishJobSortField,
  PublishStatus,
} from '@/types/__generated__/graphql';
import { createContext, Dispatch, SetStateAction, useContext } from 'react';

export type PublishJobSortState = {
  field: PublishJobSortField;
  descending: boolean;
};

type PublishJobRequestOptions = {
  filters?: PublishJobFilterInput;
  sort?: PublishJobSortState;
  page?: number;
  rowsPerPage?: number;
  resetPagination?: boolean;
};

type PublishJobContextValue = {
  selectedJobId?: string;
  setSelectedJobId: Dispatch<SetStateAction<string | undefined>>;
  jobs: GetAllPublishJobsQuery['publishJobs']['results'];
  totalJobs: number;
  loading: boolean;
  error?: Error;
  filters: PublishJobFilterInput;
  sort: PublishJobSortState;
  page: number;
  rowsPerPage: number;
  pageCount: number;
  requestJobs: (options?: PublishJobRequestOptions) => Promise<boolean>;
  updateFilters: (filters: PublishJobFilterInput) => Promise<void>;
  updateSort: (field: PublishJobSortField) => Promise<void>;
  goToPage: (page: number) => Promise<void>;
  updateRowsPerPage: (rowsPerPage: number) => Promise<void>;
  searchText: string;
  status: PublishStatus | 'ALL';
  datasource: 'ALL' | 'YES' | 'NO';
};

export const PublishJobContext = createContext<PublishJobContextValue | undefined>(undefined);

export function usePublishJobContext() {
  const context = useContext(PublishJobContext);

  if (!context) throw new Error('usePublishJobContext must be used within PublishJobProvider');

  return context;
}

export type { PublishJobContextValue, PublishJobRequestOptions };
