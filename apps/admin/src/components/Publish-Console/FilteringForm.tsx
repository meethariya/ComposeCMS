'use client';

import { PublishStatus } from '@/graphql/queries/publish.generated';
import SearchIcon from '@mui/icons-material/Search';
import { Box, FormControl, InputLabel, MenuItem, Select } from '@mui/material';
import { useState } from 'react';

export default function FilteringForm() {
  const [search, setSearch] = useState<string>('');
  const [status, setStatus] = useState<PublishStatus | 'ALL'>('ALL');
  const [datasource, setDatasource] = useState<'ALL' | 'YES' | 'NO'>('ALL');
  return (
    <Box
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
          '&:hover': {
            borderColor: 'text.primary',
          },
          '&:has(input:focus)': {
            borderColor: 'AccentColor',
          },
        }}
        component="label"
      >
        <SearchIcon fontSize="small" sx={{ color: 'text.secondary' }} />
        <Box
          component="input"
          name="search"
          type="search"
          placeholder="Search job, item, or batch ID…"
          value={search}
          onChange={(e) => setSearch(e.target.value.trim())}
          sx={{
            width: '280px',
            border: 0,
            background: 'none',
            outline: 0,
          }}
        />
      </Box>
      <FormControl>
        <InputLabel id="statusLabel">Status</InputLabel>
        <Select
          labelId="statusLabel"
          id="status"
          value={status}
          label="Status"
          onChange={(e) => setStatus(e.target.value)}
          size="small"
          sx={{ width: '135px' }}
        >
          <MenuItem value="ALL">All</MenuItem>
          <MenuItem value="COMPLETED">Completed</MenuItem>
          <MenuItem value="FAILED">Failed</MenuItem>
          <MenuItem value="QUEUED">Queued</MenuItem>
          <MenuItem value="RUNNING">Running</MenuItem>
        </Select>
      </FormControl>
      <FormControl>
        <InputLabel id="DatasourcesLabel">Datasources</InputLabel>
        <Select
          labelId="DatasourcesLabel"
          id="Datasource"
          value={datasource}
          label="Datasources"
          onChange={(e) => setDatasource(e.target.value)}
          size="small"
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
