'use client';

import { GetAllSitesDocument } from '@/graphql/queries/site.generated';
import { useQuery } from '@apollo/client/react';
import PublishIcon from '@mui/icons-material/Publish';
import { Button, TextField, Typography } from '@mui/material';
import Box from '@mui/material/Box';
import Container from '@mui/material/Container';
import FormControl from '@mui/material/FormControl';
import InputLabel from '@mui/material/InputLabel';
import MenuItem from '@mui/material/MenuItem';
import Select from '@mui/material/Select';
import Skeleton from '@mui/material/Skeleton';
import { useTheme } from '@mui/material/styles';
import { useEffect, useState } from 'react';
export function Ribbon() {
  const theme = useTheme();
  const { data } = useQuery(GetAllSitesDocument);
  const [site, setSite] = useState<string | undefined>(undefined);
  const [currentPage, setCurrentPage] = useState('/');
  const [websiteUrl, setWebsiteUrl] = useState('');

  useEffect(() => {
    if (!data || !data.sites || data.sites.length <= 0) return;

    queueMicrotask(() => {
      setSite(data.sites[0].id);
    });
  }, [data]);

  return (
    <Box
      sx={{
        backgroundColor: theme.palette.background.paper,
        borderTop: '1px solid',
        borderBottom: '1px solid',
        borderColor: theme.palette.divider,
        padding: '0.5rem 0',
      }}
    >
      <Container
        sx={{
          display: 'flex',
          flexDirection: 'row',
          flexWrap: 'wrap',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <Box
          sx={{
            display: 'flex',
            flexDirection: 'row',
            flexWrap: 'wrap',
            justifyContent: 'flex-start',
            gap: '1.5rem',
            alignItems: 'center',
          }}
          className="input-action-group"
        >
          {site ? (
            <FormControl sx={{ m: 1, minWidth: 240 }} size="small" className="site-select">
              <InputLabel id="sites-label">Sites</InputLabel>
              <Select
                labelId="sites-label"
                id="sites-select"
                value={site}
                label="Sites"
                size="small"
                onChange={(e) => setSite(e.target.value)}
                sx={{ marginBottom: 0 }}
                MenuProps={{
                  sx: {
                    maxHeight: 300,
                  },
                }}
              >
                {(data?.sites ?? []).map((s) => (
                  <MenuItem value={s.id} key={s.id}>
                    {s.node.displayName}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          ) : (
            <Box sx={{ m: 1, minWidth: 240, display: 'inline-flex', alignItems: 'center' }}>
              <Skeleton variant="rounded" width="100%" height={40} aria-label="Loading sites" />
            </Box>
          )}
          <Box
            className="page-path"
            sx={{
              display: 'flex',
              flexDirection: 'column',
              flexWrap: 'wrap',
              justifyContent: 'flex-start',
              gap: 0,
              alignItems: 'flex-start',
            }}
          >
            <Typography variant="caption" color="textSecondary">
              CURRENT PAGE
            </Typography>
            <Typography variant="subtitle1" color="textPrimary">
              {currentPage}
            </Typography>
          </Box>
          <TextField
            id="website-url"
            name="website-url"
            label="Website URL"
            variant="outlined"
            className="websiteUrl"
            value={websiteUrl}
            onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
              setWebsiteUrl(event.target.value);
            }}
          />
        </Box>
        <Box className="cta-group">
          <Button variant="contained" type="button" startIcon={<PublishIcon />}>
            Publish
          </Button>
        </Box>
      </Container>
    </Box>
  );
}
