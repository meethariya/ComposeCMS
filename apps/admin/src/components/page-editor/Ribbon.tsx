'use client';

import { usePageEditorContext } from '@/contexts/pageEditorContext';
import { GetAllSitesDocument } from '@/graphql/queries/site.generated';
import { requestEditorToken } from '@/utils/token';
import { useQuery } from '@apollo/client/react';
import PublishIcon from '@mui/icons-material/Publish';
import { Button, Popover, TextField, Typography } from '@mui/material';
import Box from '@mui/material/Box';
import Container from '@mui/material/Container';
import FormControl from '@mui/material/FormControl';
import InputLabel from '@mui/material/InputLabel';
import MenuItem from '@mui/material/MenuItem';
import Select from '@mui/material/Select';
import Skeleton from '@mui/material/Skeleton';
import { useTheme } from '@mui/material/styles';
import { useEffect, useState } from 'react';

type EditingHostButtonProps = {
  editingHost: string;
  setEditingHost: (value: string) => void;
};

function EditingHostButton({ editingHost, setEditingHost }: EditingHostButtonProps) {
  const [anchorEl, setAnchorEl] = useState<HTMLButtonElement | null>(null);
  const [draftHost, setDraftHost] = useState(editingHost);

  function openEditor(event: React.MouseEvent<HTMLButtonElement>) {
    setDraftHost(editingHost);
    setAnchorEl(event.currentTarget);
  }

  function closeEditor() {
    setAnchorEl(null);
  }

  function saveEditingHost() {
    setEditingHost(draftHost);
    closeEditor();
  }

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start' }}>
      <Typography variant="caption" color="textSecondary">
        EDITING HOST
      </Typography>
      <Button
        className="editingHost"
        variant="text"
        onClick={openEditor}
        aria-haspopup="dialog"
        aria-expanded={Boolean(anchorEl)}
        sx={{
          p: 0,
        }}
      >
        {editingHost || 'Editing host'}
      </Button>
      <Popover
        open={Boolean(anchorEl)}
        anchorEl={anchorEl}
        onClose={closeEditor}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'left' }}
        transformOrigin={{ vertical: 'top', horizontal: 'left' }}
        slotProps={{ paper: { sx: { p: 2, width: 280 } } }}
      >
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
          <TextField
            id="editing-host"
            name="editing-host"
            label="Editing host"
            variant="outlined"
            size="small"
            value={draftHost}
            onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
              setDraftHost(event.target.value);
            }}
          />
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 1 }}>
            <Button type="button" onClick={closeEditor}>
              Cancel
            </Button>
            <Button type="button" variant="contained" onClick={saveEditingHost}>
              Save
            </Button>
          </Box>
        </Box>
      </Popover>
    </Box>
  );
}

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

  useEffect(() => {
    const controller = new AbortController();
    let isCurrent = true;

    async function handleEditPage() {
      try {
        const parsedHost = new URL(editingHost.trim());

        if (!['http:', 'https:'].includes(parsedHost.protocol)) {
          throw new Error('Editing host must use HTTP or HTTPS.');
        }

        if (
          parsedHost.username ||
          parsedHost.password ||
          parsedHost.pathname !== '/' ||
          parsedHost.search ||
          parsedHost.hash
        ) {
          throw new Error('Invalid editing host. Enter only the website origin.');
        }

        const host = parsedHost.origin;

        const token = await requestEditorToken(host, controller.signal);

        const response = await fetch(`${host}/api/editor/enable`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          credentials: 'include',
          cache: 'no-store',
          body: JSON.stringify({ token }),
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`Editor activation failed (${response.status}).`);
        }

        if (!isCurrent) return;

        // TODO: Update the iframe URL/state here.
        console.log(`Editor enabled for ${host}`);
      } catch (error) {
        if (controller.signal.aborted) return;

        console.error('Unable to start editor:', error);
      }
    }

    if (editingHost.trim()) {
      void handleEditPage();
    }

    return () => {
      isCurrent = false;
      controller.abort();
    };
  }, [editingHost]);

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
          <EditingHostButton editingHost={editingHost} setEditingHost={setEditingHost} />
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
