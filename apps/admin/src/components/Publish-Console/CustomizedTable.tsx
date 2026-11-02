'use client';

import { usePublishJobContext } from '@/contexts/publishJobContext';
import { GetAllPublishJobsDocument, PublishStatus } from '@/graphql/queries/publish.generated';
import { getJobDurationAndStatus } from '@/utils/DateUtils';
import { useQuery } from '@apollo/client/react';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import ClearRoundedIcon from '@mui/icons-material/ClearRounded';
import FiberManualRecordRoundedIcon from '@mui/icons-material/FiberManualRecordRounded';
import {
  Box,
  Paper,
  Skeleton,
  styled,
  Table,
  TableBody,
  TableCell,
  tableCellClasses,
  TableContainer,
  TableHead,
  TableRow,
  Theme,
  Typography,
  useTheme,
} from '@mui/material';
import { useEffect } from 'react';

const StyledTableRow = styled(TableRow)(({ theme }) => ({
  '&:last-child td, &:last-child th': {
    borderBottom: 0,
  },
  '&:hover': {
    backgroundColor: theme.palette.action.hover,
  },
}));

const StyledTableCell = styled(TableCell)(({ theme }) => ({
  [`&.${tableCellClasses.head}`]: {
    backgroundColor: theme.palette.background.default,
    color: theme.palette.text.secondary,
    padding: '0.5rem 1rem',
  },
  [`&.${tableCellClasses.body}`]: {
    fontSize: theme.typography.subtitle1.fontSize,
    color: theme.palette.text.primary,
  },
}));

export default function CustomizedTable() {
  const theme = useTheme();
  const { setSelectedJobId, setTotalJobs } = usePublishJobContext();
  const { data, loading, error } = useQuery(GetAllPublishJobsDocument);

  useEffect(() => {
    if (!data || !data.publishJobs) return;
    setTotalJobs(data?.publishJobs.length);
  }, [setTotalJobs, data]);

  if (loading) return <CustomizedTableSkeleton />;

  if (error || !data)
    return <Typography>Error loading published jobs: {JSON.stringify(error?.message)}</Typography>;

  return (
    <TableContainer component={Paper} square>
      <Table sx={{ minWidth: 1200, tableLayout: 'fixed' }} aria-label="Publish Jobs">
        <TableHead>
          <TableRow>
            <StyledTableCell sx={{ width: '22%' }}>Job/Batch ID</StyledTableCell>
            <StyledTableCell sx={{ width: '16%' }}>Item ID</StyledTableCell>
            <StyledTableCell sx={{ width: '12%' }}>Status</StyledTableCell>
            <StyledTableCell sx={{ width: '11%' }}>Datasources</StyledTableCell>
            <StyledTableCell sx={{ width: '14%' }}>Created</StyledTableCell>
            <StyledTableCell sx={{ width: '11%' }}>Elapsed</StyledTableCell>
            <StyledTableCell sx={{ width: '14%' }}>Error</StyledTableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {data.publishJobs.map((job) => {
            const [elapsed, elapsedStatus] = getJobDurationAndStatus(
              job.startedAt,
              job.completedAt
            );
            const createdAt = new Date(job.createdAt);
            return (
              <StyledTableRow
                key={job.id}
                sx={{ cursor: 'pointer' }}
                onClick={() => setSelectedJobId(job.id)}
              >
                <StyledTableCell component="th" scope="row">
                  <Typography
                    variant="subtitle1"
                    color="textPrimary"
                    sx={{
                      mb: '0.25rem',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                    }}
                    title={job.id}
                  >
                    {truncateId(job.id)}
                  </Typography>
                  <Typography
                    variant="subtitle2"
                    color="textSecondary"
                    title={job.batchId ?? ''}
                    sx={{
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    Batch {job.batchId ? truncateId(job.batchId) : '-'}
                  </Typography>
                </StyledTableCell>
                <StyledTableCell
                  title={job.itemId}
                  sx={{
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                    whiteSpace: 'nowrap',
                  }}
                >
                  {truncateId(job.itemId)}
                </StyledTableCell>
                <StyledTableCell>{publishStatusChip(job.status, theme)}</StyledTableCell>
                <StyledTableCell>
                  <Box
                    sx={{
                      display: 'flex',
                      flexDirection: 'row',
                      justifyContent: 'center',
                      alignItems: 'flex-start',
                      gap: '6px',
                    }}
                  >
                    {job.includeDatasources ? (
                      <>
                        <CheckRoundedIcon fontSize="small" sx={{ color: 'text.primary' }} />
                        <Typography variant="subtitle1" color="textPrimary">
                          Yes
                        </Typography>
                      </>
                    ) : (
                      <>
                        <ClearRoundedIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                        <Typography variant="subtitle1" color="textSecondary">
                          No
                        </Typography>
                      </>
                    )}
                  </Box>
                </StyledTableCell>
                <StyledTableCell>
                  <Typography variant="subtitle1" color="textPrimary" sx={{ mb: '0.25rem' }}>
                    {createdAt.toLocaleDateString()}
                  </Typography>
                  <Typography variant="subtitle2" color="textSecondary">
                    {createdAt.toLocaleTimeString()}
                  </Typography>
                </StyledTableCell>
                <StyledTableCell>
                  <Typography variant="subtitle1" color="textPrimary" sx={{ mb: '0.25rem' }}>
                    {elapsed}
                  </Typography>
                  <Typography variant="subtitle2" color="textSecondary">
                    {elapsedStatus}
                  </Typography>
                </StyledTableCell>
                <StyledTableCell>{job.error}</StyledTableCell>
              </StyledTableRow>
            );
          })}
        </TableBody>
      </Table>
    </TableContainer>
  );
}

export function JobLength() {
  const { totalJobs } = usePublishJobContext();
  return totalJobs ? (
    <Typography variant="body2" color="textSecondary">
      {totalJobs}
    </Typography>
  ) : (
    <></>
  );
}

export function getPublishStatusDetails(status: PublishStatus, theme: Theme) {
  let statusConfig: {
    bgColor: string;
    fontColor: string;
    text: string;
  };
  switch (status) {
    case 'QUEUED':
      statusConfig = {
        bgColor: theme.palette.background.default,
        fontColor: theme.palette.text.secondary,
        text: 'Queued',
      };
      break;
    case 'RUNNING':
      statusConfig = {
        bgColor: theme.palette.accent[800],
        fontColor: theme.palette.accent[300],
        text: 'Running',
      };
      break;
    case 'FAILED':
      statusConfig = {
        bgColor: '#3A1F20',
        fontColor: '#F08A84',
        text: 'Failed',
      };
      break;
    case 'COMPLETED':
      statusConfig = {
        bgColor: '#193026',
        fontColor: '#79C99B',
        text: 'Completed',
      };
      break;
  }

  return statusConfig;
}

export function truncateId(value: string) {
  return value.length > 14 ? `${value.slice(0, 8)}…${value.slice(-4)}` : value;
}

function publishStatusChip(status: PublishStatus, theme: Theme) {
  const statusConfig = getPublishStatusDetails(status, theme);

  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'row',
        gap: '6px',
        justifyContent: 'flex-start',
        alignItems: 'center',
        p: '6px 8px',
        borderRadius: '0.25rem',
        backgroundColor: statusConfig.bgColor,
        width: 'fit-content',
      }}
    >
      <FiberManualRecordRoundedIcon sx={{ fontSize: '0.75rem', color: statusConfig.fontColor }} />
      <Typography variant="subtitle1" sx={{ color: statusConfig.fontColor }}>
        {statusConfig.text}
      </Typography>
    </Box>
  );
}

function CustomizedTableSkeleton() {
  const skeletonRows = Array.from(new Array(10));

  return (
    <TableContainer component={Paper} square>
      <Table sx={{ minWidth: 1200, tableLayout: 'fixed' }} aria-label="Publish Jobs Skeleton">
        <TableHead>
          <TableRow>
            <StyledTableCell sx={{ width: '22%' }}>Job/Batch ID</StyledTableCell>
            <StyledTableCell sx={{ width: '16%' }}>Item ID</StyledTableCell>
            <StyledTableCell sx={{ width: '12%' }}>Status</StyledTableCell>
            <StyledTableCell sx={{ width: '11%' }}>Datasources</StyledTableCell>
            <StyledTableCell sx={{ width: '14%' }}>Created</StyledTableCell>
            <StyledTableCell sx={{ width: '11%' }}>Elapsed</StyledTableCell>
            <StyledTableCell sx={{ width: '14%' }}>Error</StyledTableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {skeletonRows.map((_, index) => (
            <StyledTableRow key={`skeleton-row-${index}`}>
              {/* Job / Batch ID */}
              <StyledTableCell component="th" scope="row">
                <Skeleton variant="text" width="85%" height={24} sx={{ mb: '0.25rem' }} />
                <Skeleton variant="text" width="50%" height={18} />
              </StyledTableCell>

              {/* Item ID */}
              <StyledTableCell>
                <Skeleton variant="text" width="70%" height={20} />
              </StyledTableCell>

              {/* Status Chip Placeholder */}
              <StyledTableCell>
                <Skeleton
                  variant="rounded"
                  width={90}
                  height={28}
                  sx={{ borderRadius: '0.25rem' }}
                />
              </StyledTableCell>

              {/* Datasources */}
              <StyledTableCell>
                <Box
                  sx={{
                    display: 'flex',
                    flexDirection: 'row',
                    justifyContent: 'center',
                    alignItems: 'center',
                    gap: '6px',
                  }}
                >
                  <Skeleton variant="circular" width={16} height={16} />
                  <Skeleton variant="text" width={30} height={20} />
                </Box>
              </StyledTableCell>

              {/* Created */}
              <StyledTableCell>
                <Skeleton variant="text" width="80%" height={20} sx={{ mb: '0.25rem' }} />
                <Skeleton variant="text" width="50%" height={16} />
              </StyledTableCell>

              {/* Elapsed */}
              <StyledTableCell>
                <Skeleton variant="text" width="60%" height={20} sx={{ mb: '0.25rem' }} />
                <Skeleton variant="text" width="40%" height={16} />
              </StyledTableCell>

              {/* Error */}
              <StyledTableCell>
                <Skeleton variant="text" width="90%" height={20} />
              </StyledTableCell>
            </StyledTableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
