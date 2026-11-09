'use client';

import { usePublishJobContext } from '@/contexts/publishJobContext';
import { PublishStatus } from '@/graphql/queries/publish.generated';
import { PublishJobSortField } from '@/types/__generated__/graphql';
import { getJobDurationAndStatus } from '@/utils/DateUtils';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import ChevronLeftRoundedIcon from '@mui/icons-material/ChevronLeftRounded';
import ChevronRightRoundedIcon from '@mui/icons-material/ChevronRightRounded';
import ClearRoundedIcon from '@mui/icons-material/ClearRounded';
import FiberManualRecordRoundedIcon from '@mui/icons-material/FiberManualRecordRounded';
import {
  Box,
  Button,
  IconButton,
  MenuItem,
  Paper,
  Select,
  Skeleton,
  styled,
  Table,
  TableBody,
  TableCell,
  tableCellClasses,
  TableContainer,
  TableHead,
  TableRow,
  TableSortLabel,
  Theme,
  Typography,
  useTheme,
} from '@mui/material';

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
  const {
    setSelectedJobId,
    jobs,
    totalJobs,
    loading,
    error,
    sort,
    updateSort,
    page,
    pageCount,
    rowsPerPage,
    goToPage,
    updateRowsPerPage,
  } = usePublishJobContext();

  if (loading && jobs.length === 0) return <CustomizedTableSkeleton />;

  if (error && jobs.length === 0)
    return <Typography>Error loading published jobs: {JSON.stringify(error.message)}</Typography>;

  const sortLabel = (label: string, field: PublishJobSortField) => (
    <TableSortLabel
      active={sort.field === field}
      direction={sort.descending ? 'desc' : 'asc'}
      onClick={() => void updateSort(field)}
    >
      {label}
    </TableSortLabel>
  );

  const startIndex = totalJobs === 0 ? 0 : (page - 1) * rowsPerPage + 1;
  const endIndex = Math.min(page * rowsPerPage, totalJobs);

  return (
    <>
      {error && (
        <Typography color="error" role="alert" sx={{ px: 2, py: 1 }}>
          Unable to refresh publish jobs: {error.message}
        </Typography>
      )}
      <TableContainer component={Paper} square>
        <Table sx={{ minWidth: 1200, tableLayout: 'fixed' }} aria-label="Publish Jobs">
          <TableHead>
            <TableRow>
              <StyledTableCell sx={{ width: '22%' }}>Job/Batch ID</StyledTableCell>
              <StyledTableCell sx={{ width: '16%' }}>Item ID</StyledTableCell>
              <StyledTableCell sx={{ width: '12%' }}>
                {sortLabel('Status', 'STATUS')}
              </StyledTableCell>
              <StyledTableCell sx={{ width: '11%' }}>
                {sortLabel('Datasources', 'DATASOURCE')}
              </StyledTableCell>
              <StyledTableCell sx={{ width: '14%' }}>
                {sortLabel('Created', 'CREATED_AT')}
              </StyledTableCell>
              <StyledTableCell sx={{ width: '11%' }}>Elapsed</StyledTableCell>
              <StyledTableCell sx={{ width: '14%' }}>Error</StyledTableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {jobs.map((job) => {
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
                    sx={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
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
            {jobs.length === 0 && (
              <TableRow>
                <StyledTableCell colSpan={7} align="center">
                  No publish jobs found.
                </StyledTableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          minHeight: 64,
          px: 2,
          gap: 2,
          borderTop: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, flexWrap: 'wrap' }}>
          <Typography variant="body2" color="text.secondary">
            {startIndex}–{endIndex} of {totalJobs} jobs
          </Typography>
          <Typography color="text.disabled" aria-hidden="true">
            |
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Rows per page
          </Typography>
          <Select
            size="small"
            value={rowsPerPage}
            aria-label="Rows per page"
            onChange={(event) => void updateRowsPerPage(Number(event.target.value))}
            sx={{ minWidth: 72 }}
          >
            {[10, 20, 50].map((count) => (
              <MenuItem key={count} value={count}>
                {count}
              </MenuItem>
            ))}
          </Select>
        </Box>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.25 }}>
          <IconButton
            aria-label="Previous page"
            disabled={loading || page <= 1}
            onClick={() => void goToPage(page - 1)}
            size="small"
          >
            <ChevronLeftRoundedIcon fontSize="small" />
          </IconButton>
          {getVisiblePages(page, pageCount).map((pageNumber, index) =>
            pageNumber === 'ellipsis' ? (
              <Typography key={`ellipsis-${index}`} color="text.disabled" sx={{ px: 0.75 }}>
                …
              </Typography>
            ) : (
              <Button
                key={pageNumber}
                variant={pageNumber === page ? 'contained' : 'text'}
                color={pageNumber === page ? 'primary' : 'inherit'}
                aria-current={pageNumber === page ? 'page' : undefined}
                aria-label={`Page ${pageNumber}`}
                disabled={loading}
                onClick={() => void goToPage(pageNumber)}
                sx={{ minWidth: 30, width: 30, height: 30, p: 0, borderRadius: 1 }}
              >
                {pageNumber}
              </Button>
            )
          )}
          <IconButton
            aria-label="Next page"
            disabled={loading || pageCount === 0 || page >= pageCount}
            onClick={() => void goToPage(page + 1)}
            size="small"
          >
            <ChevronRightRoundedIcon fontSize="small" />
          </IconButton>
        </Box>
      </Box>
    </>
  );
}

function getVisiblePages(page: number, pageCount: number): Array<number | 'ellipsis'> {
  if (pageCount <= 5) return Array.from({ length: pageCount }, (_, index) => index + 1);
  if (page <= 3) return [1, 2, 3, 'ellipsis', pageCount];
  if (page >= pageCount - 2) return [1, 'ellipsis', pageCount - 2, pageCount - 1, pageCount];
  return [1, 'ellipsis', page - 1, page, page + 1, 'ellipsis', pageCount];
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
              <StyledTableCell component="th" scope="row">
                <Skeleton variant="text" width="85%" height={24} sx={{ mb: '0.25rem' }} />
                <Skeleton variant="text" width="50%" height={18} />
              </StyledTableCell>
              <StyledTableCell>
                <Skeleton variant="text" width="70%" height={20} />
              </StyledTableCell>
              <StyledTableCell>
                <Skeleton
                  variant="rounded"
                  width={90}
                  height={28}
                  sx={{ borderRadius: '0.25rem' }}
                />
              </StyledTableCell>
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
              <StyledTableCell>
                <Skeleton variant="text" width="80%" height={20} sx={{ mb: '0.25rem' }} />
                <Skeleton variant="text" width="50%" height={16} />
              </StyledTableCell>
              <StyledTableCell>
                <Skeleton variant="text" width="60%" height={20} sx={{ mb: '0.25rem' }} />
                <Skeleton variant="text" width="40%" height={16} />
              </StyledTableCell>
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
