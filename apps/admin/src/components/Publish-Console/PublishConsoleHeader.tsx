'use client';

import { GetAllPublishJobsDocument } from '@/graphql/queries/publish.generated';
import { useQuery } from '@apollo/client/react';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import { Box, Button, Typography } from '@mui/material';
import { useState } from 'react';

export default function PublishConsoleHeader() {
  const { data, refetch } = useQuery(GetAllPublishJobsDocument);
  const [refreshing, setRefreshing] = useState(false);
  const [refreshError, setRefreshError] = useState<string>();
  const [updatedAt, setUpdatedAt] = useState<Date | undefined>(undefined);

  const refreshJobs = async () => {
    setRefreshing(true);
    setRefreshError(undefined);
    try {
      await refetch();
      if (data && data.publishJobs) setUpdatedAt(new Date());
    } catch (error) {
      setRefreshError(error instanceof Error ? error.message : 'Unable to refresh publish jobs.');
    } finally {
      setRefreshing(false);
    }
  };

  return (
    <Box
      sx={{
        mb: '1.5rem',
        display: 'flex',
        alignItems: 'flex-end',
        justifyContent: 'space-between',
        gap: 2,
      }}
    >
      <Box sx={{ minWidth: 0 }}>
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
          }}
        >
          <Typography variant="h1" sx={{ mb: '0.5rem' }}>
            Publish Jobs
          </Typography>
          {data && (
            <Typography variant="body2" color="text.secondary" sx={{ mb: '0.5rem' }}>
              {data.publishJobs.length}
            </Typography>
          )}
        </Box>
        <Typography variant="body2" color="text.secondary">
          Inspect publishing activity, track execution, and investigate errors.
        </Typography>
        {refreshError && (
          <Typography variant="caption" color="error.main">
            {refreshError}
          </Typography>
        )}
      </Box>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flexShrink: 0 }}>
        {updatedAt && (
          <Typography variant="body2" color="textSecondary" sx={{ whiteSpace: 'nowrap' }}>
            Updated at {formatUtcTime(updatedAt)} UTC
          </Typography>
        )}
        <Button
          variant="outlined"
          startIcon={
            <RefreshRoundedIcon
              sx={{
                animation: refreshing ? 'spin 1s linear infinite' : undefined,
                '@keyframes spin': {
                  to: { transform: 'rotate(360deg)' },
                },
              }}
            />
          }
          disabled={refreshing}
          onClick={() => void refreshJobs()}
        >
          Refresh
        </Button>
      </Box>
    </Box>
  );
}

function formatUtcTime(date: Date) {
  const pad = (value: number) => String(value).padStart(2, '0');
  return `${pad(date.getUTCHours())}:${pad(date.getUTCMinutes())}:${pad(date.getUTCSeconds())}`;
}
