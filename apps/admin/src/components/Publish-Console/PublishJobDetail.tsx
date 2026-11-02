'use client';

import { usePublishJobContext } from '@/contexts/publishJobContext';
import { GetPublishJobDocument } from '@/graphql/queries/publish.generated';
import { getJobDurationAndStatus } from '@/utils/DateUtils';
import { useQuery } from '@apollo/client/react';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import ContentCopyRoundedIcon from '@mui/icons-material/ContentCopyRounded';
import Box from '@mui/material/Box';
import Divider from '@mui/material/Divider';
import IconButton from '@mui/material/IconButton';
import Paper from '@mui/material/Paper';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Tooltip from '@mui/material/Tooltip';
import Typography from '@mui/material/Typography';
import { alpha, useTheme } from '@mui/material/styles';
import { getPublishStatusDetails, truncateId } from './CustomizedTable';

export default function PublishJobDetail() {
  return (
    <Paper
      elevation={0}
      square={false}
      sx={{
        height: 'inherit',
        backgroundColor: 'transparent',
        border: 1,
        borderColor: 'transparent',
        flex: '0 0 0px',
        opacity: 0,
        transition:
          'flex 0.3s ease-in-out, border-color 0.1s ease-in-out, opacity 0.1s ease-in-out, margin-left 0.1s ease-in-out',
        '&:has(.job-detail)': {
          flex: '0 0 350px',
          borderColor: 'divider',
          backgroundColor: 'background.paper',
          opacity: 1,
          marginLeft: '1.5rem',
        },
        '@media (max-width:1199px)': {
          position: 'fixed',
          top: 0,
          right: 0,
          zIndex: (theme) => theme.zIndex.drawer,
          width: 350,
          maxWidth: '100vw',
          height: '100dvh',
          borderWidth: 0,
          borderLeftWidth: 1,
          opacity: 1,
          transform: 'translateX(100%)',
          boxShadow: 24,
          transition: 'transform 0.3s ease-in-out',
          '&:has(.job-detail)': {
            flex: '0 0 350px',
            transform: 'translateX(0)',
          },
        },
      }}
    >
      <JobDetail />
    </Paper>
  );
}

function JobDetail() {
  const { selectedJobId, setSelectedJobId } = usePublishJobContext();
  const theme = useTheme();
  const { data, loading, error } = useQuery(GetPublishJobDocument, {
    variables: {
      id: selectedJobId ?? 'DEFAULT-UUID',
    },
    skip: !selectedJobId,
  });

  if (!selectedJobId) return <></>;

  if (loading) return <JobDetailSkeleton />;

  if (error)
    return (
      <Typography className="job-detail">
        Error loading Job: {JSON.stringify(error.message)}
      </Typography>
    );

  if (!data || !data.publishJob) return <></>;

  const job = data.publishJob;
  const [elapsed] = getJobDurationAndStatus(job.startedAt, job.completedAt);
  const statusDetails = getPublishStatusDetails(job.status, theme);

  const copy = (value: string) => {
    void navigator.clipboard.writeText(value);
  };

  return (
    <Box className="job-detail" sx={{ width: 350, height: '100%', overflowY: 'auto' }}>
      <Stack
        direction="row"
        sx={{
          height: 64,
          px: 2.5,
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: 1,
          borderColor: 'divider',
        }}
      >
        <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
          Job details
        </Typography>
        <IconButton
          size="small"
          aria-label="Close job details"
          onClick={() => setSelectedJobId(undefined)}
        >
          <CloseRoundedIcon fontSize="small" />
        </IconButton>
      </Stack>

      <Stack spacing={3} sx={{ p: 2.5 }}>
        <Stack spacing={1.25}>
          <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
            <Box
              component="span"
              sx={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 0.75,
                height: 24,
                px: 1,
                borderRadius: 0.5,
                bgcolor: statusDetails.bgColor,
                color: statusDetails.fontColor,
              }}
            >
              <Box
                component="span"
                sx={{
                  width: 5,
                  height: 5,
                  borderRadius: '50%',
                  bgcolor: statusDetails.fontColor,
                }}
              />
              <Typography variant="caption" color="inherit" sx={{ fontWeight: 500 }}>
                {statusDetails.text}
              </Typography>
            </Box>
            <Typography variant="caption" color="text.secondary">
              {elapsed === '-' ? 'Not started' : `${elapsed} elapsed`}
            </Typography>
          </Stack>
          <Typography
            variant="h4"
            sx={{ overflow: 'hidden', textOverflow: 'ellipsis' }}
            title={job.id}
          >
            {truncateId(job.id)}
          </Typography>
        </Stack>

        <Stack spacing={2.25}>
          <IdentityField label="Job ID" value={job.id} copy={copy} />

          <Stack spacing={0.75}>
            <IdentityField label="Item" value={job.itemId} copy={copy} />
            <Typography variant="caption" sx={{ fontSize: 11, overflowWrap: 'anywhere' }}>
              Name: {job.item.node.displayName}
            </Typography>
            <Typography
              variant="caption"
              color="text.secondary"
              sx={{ overflowWrap: 'anywhere', wordBreak: 'break-word' }}
            >
              Path: {job.item.node.path}
            </Typography>
          </Stack>
          <IdentityField
            label="Batch ID"
            value={job.batchId}
            description={job.batchId ? undefined : 'No batch associated with this job.'}
          />
        </Stack>

        <Divider />
        <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
          <Typography variant="subtitle2" color="text.secondary">
            Include datasources
          </Typography>
          <Stack direction="row" spacing={0.75} sx={{ alignItems: 'center' }}>
            {job.includeDatasources && (
              <CheckRoundedIcon sx={{ fontSize: 13, color: 'text.primary' }} />
            )}
            <Typography variant="caption">{String(job.includeDatasources)}</Typography>
          </Stack>
        </Stack>
        <Divider />

        <Stack spacing={1.25}>
          <Stack direction="row" sx={{ justifyContent: 'space-between' }}>
            <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
              Timing
            </Typography>
            <Typography variant="caption" color="text.secondary">
              UTC
            </Typography>
          </Stack>
          <TimestampField label="Created" value={job.createdAt} />
          <TimestampField label="Started" value={job.startedAt} />
          <TimestampField label="Completed" value={job.completedAt} />
          <TimestampField label="Updated" value={job.updatedAt} />
        </Stack>

        {job.error && (
          <Stack spacing={1.25}>
            <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
              <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                Error
              </Typography>
              <Tooltip title="Copy error">
                <IconButton size="small" aria-label="Copy error" onClick={() => copy(job.error!)}>
                  <ContentCopyRoundedIcon sx={{ fontSize: 13 }} />
                </IconButton>
              </Tooltip>
            </Stack>
            <Box
              sx={{
                p: 1.5,
                borderRadius: 0.75,
                bgcolor: (theme) => alpha(theme.palette.error.main, 0.12),
              }}
            >
              <Typography
                variant="caption"
                sx={{ color: 'error.main', lineHeight: 1.6, overflowWrap: 'anywhere' }}
              >
                {job.error}
              </Typography>
            </Box>
          </Stack>
        )}
      </Stack>
    </Box>
  );
}

function IdentityField({
  label,
  value,
  copy,
  description,
}: {
  label: string;
  value: string | null;
  copy?: (value: string) => void;
  description?: string;
}) {
  return (
    <Stack spacing={0.75}>
      <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
        <Typography variant="subtitle2" color="text.secondary">
          {label}
        </Typography>
        {copy && value && (
          <Tooltip title={`Copy ${label}`}>
            <IconButton
              size="small"
              aria-label={`Copy ${label}`}
              sx={{ p: 0 }}
              onClick={() => copy(value)}
            >
              <ContentCopyRoundedIcon sx={{ fontSize: 13 }} />
            </IconButton>
          </Tooltip>
        )}
      </Stack>
      <Typography variant="caption" sx={{ fontSize: 11, overflowWrap: 'anywhere' }}>
        {value ?? '—'}
      </Typography>
      {description && (
        <Typography variant="caption" color="text.secondary">
          {description}
        </Typography>
      )}
    </Stack>
  );
}

function TimestampField({ label, value }: { label: string; value: string | null }) {
  return (
    <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', gap: 2 }}>
      <Typography variant="subtitle2" color="text.secondary">
        {label}
      </Typography>
      <Typography variant="caption" sx={{ whiteSpace: 'nowrap', fontSize: 10 }}>
        {value ? formatUtc(value) : '—'}
      </Typography>
    </Stack>
  );
}

function formatUtc(value: string) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;

  const pad = (part: number) => String(part).padStart(2, '0');
  return [
    `${date.getUTCFullYear()}-${pad(date.getUTCMonth() + 1)}-${pad(date.getUTCDate())}`,
    `${pad(date.getUTCHours())}:${pad(date.getUTCMinutes())}:${pad(date.getUTCSeconds())}`,
  ].join(' ');
}

function JobDetailSkeleton() {
  return (
    <Box className="job-detail" sx={{ width: 350, height: '100%', overflowY: 'auto' }}>
      {/* Top Header Bar */}
      <Stack
        direction="row"
        sx={{
          height: 64,
          px: 2.5,
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: 1,
          borderColor: 'divider',
        }}
      >
        <Skeleton variant="text" width="90px" height={24} />
        <Skeleton variant="circular" width={28} height={28} />
      </Stack>

      {/* Main Content Area */}
      <Stack spacing={3} sx={{ p: 2.5 }}>
        {/* Status Chip & ID Title Header */}
        <Stack spacing={1.25}>
          <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
            <Skeleton variant="rounded" width={80} height={24} sx={{ borderRadius: 0.5 }} />
            <Skeleton variant="text" width="70px" height={16} />
          </Stack>
          <Skeleton variant="text" width="60%" height={36} />
        </Stack>

        {/* Identity Fields (Job ID, Item, Batch ID) */}
        <Stack spacing={2.25}>
          {/* Job ID Section */}
          <Stack spacing={0.75}>
            <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
              <Skeleton variant="text" width="50px" height={18} />
              <Skeleton variant="circular" width={14} height={14} />
            </Stack>
            <Skeleton variant="text" width="90%" height={16} />
          </Stack>

          {/* Item Section */}
          <Stack spacing={0.75}>
            <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
              <Skeleton variant="text" width="35px" height={18} />
              <Skeleton variant="circular" width={14} height={14} />
            </Stack>
            <Skeleton variant="text" width="80%" height={16} />
            <Skeleton variant="text" width="65%" height={14} />
            <Skeleton variant="text" width="100%" height={14} />
          </Stack>

          {/* Batch ID Section */}
          <Stack spacing={0.75}>
            <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
              <Skeleton variant="text" width="55px" height={18} />
            </Stack>
            <Skeleton variant="text" width="85%" height={16} />
          </Stack>
        </Stack>

        <Divider />

        {/* Include Datasources Row */}
        <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
          <Skeleton variant="text" width="120px" height={18} />
          <Skeleton variant="text" width="30px" height={16} />
        </Stack>

        <Divider />

        {/* Timing Section */}
        <Stack spacing={1.25}>
          <Stack direction="row" sx={{ justifyContent: 'space-between' }}>
            <Skeleton variant="text" width="50px" height={18} />
            <Skeleton variant="text" width="30px" height={14} />
          </Stack>
          <TimestampFieldSkeleton />
          <TimestampFieldSkeleton />
          <TimestampFieldSkeleton />
          <TimestampFieldSkeleton />
        </Stack>
      </Stack>
    </Box>
  );
}

function TimestampFieldSkeleton() {
  return (
    <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-between', gap: 2 }}>
      <Skeleton variant="text" width="65px" height={18} />
      <Skeleton variant="text" width="110px" height={14} />
    </Stack>
  );
}
