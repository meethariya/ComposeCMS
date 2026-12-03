'use client';

import { usePageEditorContext } from '@/contexts/pageEditorContext';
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
import { useEffect } from 'react';
export function Ribbon() {
  const theme = useTheme();
  const { data } = useQuery(GetAllSitesDocument);
  const { site, setSite, currentPage, editingHost, setEditingHost } = usePageEditorContext();

  useEffect(() => {
    if (!data || !data.sites || data.sites.length <= 0) return;

    queueMicrotask(() => {
      setSite(data.sites[0]);
    });
  }, [data, setSite]);

  function setSiteFromOptions(id: string) {
    if (!data || !data.sites || data.sites.length <= 0) return;

    const selectedSite = data.sites.find((s) => s.id === id);
    if (!selectedSite) return;

    setSite(selectedSite);
  }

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
                value={site.id}
                label="Sites"
                size="small"
                onChange={(e) => setSiteFromOptions(e.target.value)}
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
            id="editing-host"
            name="editing-host"
            label="Editing host"
            variant="outlined"
            className="editingHost"
            value={editingHost}
            onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
              setEditingHost(event.target.value);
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
