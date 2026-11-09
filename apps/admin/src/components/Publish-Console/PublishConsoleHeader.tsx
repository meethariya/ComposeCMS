'use client';

import { usePublishJobContext } from '@/contexts/publishJobContext';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import { Box, Button, Typography } from '@mui/material';
import { useState } from 'react';

export default function PublishConsoleHeader() {
  const { totalJobs, loading, requestJobs } = usePublishJobContext();
  const [updatedAt, setUpdatedAt] = useState<Date | undefined>(undefined);

  const refreshJobs = async () => {
    if (await requestJobs()) setUpdatedAt(new Date());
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
          <Typography variant="body2" color="text.secondary" sx={{ mb: '0.5rem' }}>
            {totalJobs}
          </Typography>
        </Box>
        <Typography variant="body2" color="text.secondary">
          Inspect publishing activity, track execution, and investigate errors.
        </Typography>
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
                animation: loading ? 'spin 1s linear infinite' : undefined,
                '@keyframes spin': {
                  to: { transform: 'rotate(360deg)' },
                },
              }}
            />
          }
          disabled={loading}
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
