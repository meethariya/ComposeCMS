'use client';

import {
  PublishJobContext,
  PublishJobContextValue,
  PublishJobRequestOptions,
  PublishJobSortState,
} from '@/contexts/publishJobContext';
import {
  GetAllPublishJobsDocument,
  GetAllPublishJobsQuery,
} from '@/graphql/queries/publish.generated';
import { PublishJobFilterInput, PublishJobSortField } from '@/types/__generated__/graphql';
import { useApolloClient } from '@apollo/client/react';
import { ReactNode, useCallback, useEffect, useRef, useState } from 'react';

const DEFAULT_SORT: PublishJobSortState = {
  field: 'CREATED_AT',
  descending: true,
};

export function PublishJobProvider({ children }: { children: ReactNode }) {
  const client = useApolloClient();
  const [selectedJobId, setSelectedJobId] = useState<string | undefined>(undefined);
  const [filters, setFilters] = useState<PublishJobFilterInput>({
    searchText: null,
    status: null,
    includeDatasources: null,
  });
  const [sort, setSort] = useState<PublishJobSortState>(DEFAULT_SORT);
  const [page, setPage] = useState(1);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [cursors, setCursors] = useState<Array<string | null | undefined>>([null]);
  const [jobs, setJobs] = useState<GetAllPublishJobsQuery['publishJobs']['results']>([]);
  const [totalJobs, setTotalJobs] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error>();
  const requestSequence = useRef(0);
  const initialRequestStarted = useRef(false);

  const requestJobs = useCallback(
    async (options: PublishJobRequestOptions = {}) => {
      const requestId = ++requestSequence.current;
      const requestFilters = options.filters ?? filters;
      const requestSort = options.sort ?? sort;
      const requestRowsPerPage = options.rowsPerPage ?? rowsPerPage;
      const resetPagination = options.resetPagination ?? false;
      const requestCursors = resetPagination ? [null] : [...cursors];
      let requestedPage = Math.max(1, options.page ?? page);

      if (options.filters) setFilters(requestFilters);
      if (options.sort) setSort(requestSort);
      if (options.rowsPerPage !== undefined) setRowsPerPage(requestRowsPerPage);
      if (resetPagination) setCursors(requestCursors);
      setLoading(true);
      setError(undefined);
      let pageWasFetchedDuringCursorWalk = false;

      const fetchPage = async (endCursor: string | null) => {
        const response = await client.query({
          query: GetAllPublishJobsDocument,
          variables: {
            input: {
              filter: requestFilters,
              sort: requestSort,
              pagination: { rowsPerPage: requestRowsPerPage, endCursor },
            },
          },
          fetchPolicy: 'network-only',
        });
        if (!response.data) throw new Error('The publish jobs query returned no data.');
        return response.data.publishJobs;
      };

      try {
        while (requestCursors[requestedPage - 1] === undefined) {
          const pageToFetch = requestCursors.length;
          const cursorForPage = requestCursors[pageToFetch - 1] ?? null;
          const response = await fetchPage(cursorForPage);
          if (requestId !== requestSequence.current) return false;

          const pageInfo = response.pageInfo;
          requestCursors[pageToFetch] = pageInfo.hasNextPage ? pageInfo.endCursor : null;
          setCursors([...requestCursors]);

          if (!pageInfo.hasNextPage || pageInfo.endCursor === null) {
            requestedPage = pageToFetch;
            setJobs(response.results);
            setTotalJobs(response.totalCount);
            pageWasFetchedDuringCursorWalk = true;
            break;
          }
        }

        if (!pageWasFetchedDuringCursorWalk) {
          const cursor = requestCursors[requestedPage - 1] ?? null;
          const response = await fetchPage(cursor);
          if (requestId !== requestSequence.current) return false;
          setJobs(response.results);
          setTotalJobs(response.totalCount);
          const pageInfo = response.pageInfo;
          requestCursors[requestedPage] = pageInfo.hasNextPage ? pageInfo.endCursor : null;
          setCursors([...requestCursors]);
        }

        setPage(requestedPage);
        return true;
      } catch (requestError) {
        if (requestId === requestSequence.current) {
          setError(
            requestError instanceof Error ? requestError : new Error('Unable to load publish jobs.')
          );
        }
        return false;
      } finally {
        if (requestId === requestSequence.current) setLoading(false);
      }
    },
    [client, cursors, filters, page, rowsPerPage, sort]
  );

  const updateFilters = useCallback(
    async (nextFilter: PublishJobFilterInput) => {
      await requestJobs({ filters: { ...filters, ...nextFilter }, page: 1, resetPagination: true });
    },
    [filters, requestJobs]
  );

  const updateSort = useCallback(
    async (field: PublishJobSortField) => {
      const nextSort = {
        field,
        descending: sort.field === field ? !sort.descending : true,
      };
      await requestJobs({ sort: nextSort, page: 1, resetPagination: true });
    },
    [requestJobs, sort]
  );

  const goToPage = useCallback(
    async (nextPage: number) => {
      await requestJobs({ page: nextPage });
    },
    [requestJobs]
  );

  const updateRowsPerPage = useCallback(
    async (nextRowsPerPage: number) => {
      await requestJobs({ rowsPerPage: nextRowsPerPage, page: 1, resetPagination: true });
    },
    [requestJobs]
  );

  useEffect(() => {
    if (initialRequestStarted.current) return;
    initialRequestStarted.current = true;
    void requestJobs({ page: 1 });
  }, [requestJobs]);

  const pageCount = Math.ceil(totalJobs / rowsPerPage);
  const contextValue: PublishJobContextValue = {
    selectedJobId,
    setSelectedJobId,
    jobs,
    totalJobs,
    loading,
    error,
    filters,
    sort,
    page,
    rowsPerPage,
    pageCount,
    requestJobs,
    updateFilters,
    updateSort,
    goToPage,
    updateRowsPerPage,
    searchText: filters.searchText ?? '',
    status: filters.status ?? 'ALL',
    datasource:
      filters.includeDatasources === true
        ? 'YES'
        : filters.includeDatasources === false
          ? 'NO'
          : 'ALL',
  };

  return <PublishJobContext.Provider value={contextValue}>{children}</PublishJobContext.Provider>;
}
