'use client';

import { usePublishJobContext } from '@/contexts/publishJobContext';
import { PublishStatus } from '@/graphql/queries/publish.generated';
import SearchIcon from '@mui/icons-material/Search';
import { Box, FormControl, InputLabel, MenuItem, Select } from '@mui/material';
import { SubmitEvent, useState } from 'react';

export default function FilteringForm() {
  const { searchText, status, datasource, updateFilters } = usePublishJobContext();
  const [searchDraft, setSearchDraft] = useState(searchText);

  const handleSearch = (event: SubmitEvent<HTMLFormElement>) => {
    console.log('searchDraft', searchDraft);
    event.preventDefault();
    void updateFilters({ searchText: searchDraft.trim() || null });
  };

  return (
    <Box
      component="form"
      onSubmit={handleSearch}
      sx={{
        p: '1rem',
        display: 'flex',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'flex-start',
        gap: '0.5rem',
        borderBottom: '1px solid',
        borderColor: 'divider',
      }}
    >
      <Box
        sx={{
          border: '1px',
          borderStyle: 'solid',
          borderColor: 'divider',
          borderRadius: '8px',
          display: 'flex',
          gap: '0.5rem',
          justifyContent: 'flex-start',
          alignItems: 'center',
          p: '10px',
          '&:hover': { borderColor: 'text.primary' },
          '&:has(input:focus)': { borderColor: 'primary.main' },
        }}
      >
        <SearchIcon fontSize="small" sx={{ color: 'text.secondary' }} />
        <Box
          component="input"
          name="search"
          type="search"
          placeholder="Search job, item, or batch ID…"
          value={searchDraft}
          onChange={(event) => setSearchDraft(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter') {
              event.preventDefault();
              event.currentTarget.form?.requestSubmit();
            }
          }}
          sx={{
            width: '280px',
            border: 0,
            background: 'none',
            outline: 0,
            color: 'text.primary',
          }}
        />
      </Box>
      <FormControl size="small">
        <InputLabel id="publish-job-status-label">Status</InputLabel>
        <Select
          labelId="publish-job-status-label"
          id="publish-job-status"
          value={status}
          label="Status"
          onChange={(event) => {
            const value = event.target.value as PublishStatus | 'ALL';
            void updateFilters({ status: value === 'ALL' ? null : value });
          }}
          sx={{ width: '135px' }}
        >
          <MenuItem value="ALL">All</MenuItem>
          <MenuItem value="COMPLETED">Completed</MenuItem>
          <MenuItem value="FAILED">Failed</MenuItem>
          <MenuItem value="QUEUED">Queued</MenuItem>
          <MenuItem value="RUNNING">Running</MenuItem>
        </Select>
      </FormControl>
      <FormControl size="small">
        <InputLabel id="publish-job-datasources-label">Datasources</InputLabel>
        <Select
          labelId="publish-job-datasources-label"
          id="publish-job-datasources"
          value={datasource}
          label="Datasources"
          onChange={(event) => {
            const value = event.target.value as 'ALL' | 'YES' | 'NO';
            void updateFilters({
              includeDatasources: value === 'ALL' ? null : value === 'YES',
            });
          }}
          sx={{ width: '135px' }}
        >
          <MenuItem value="ALL">All</MenuItem>
          <MenuItem value="YES">Yes</MenuItem>
          <MenuItem value="NO">No</MenuItem>
        </Select>
      </FormControl>
    </Box>
  );
}
