'use client';

import MediaUploadWidget from '@/atoms/MediaUploadWidget/MediaUploadWidget';
import { NodePickerTree } from '@/components/Forms/Fields/NodePicker/NodePicker';
import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  DeleteNodeDocument,
  UpdateNodeDocument,
} from '@/graphql/mutations/nodeMutations.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { CloudinaryUploadResult } from '@/hooks/useMediaUpload';
import { getNodeTypeLabel } from '@/utils/nodeTypeConfig';
import { showError, showInfo, showSuccess } from '@/utils/snackbar';
import { useContentTreeContext } from './contentTreeContext';
import { getNodeName } from '@/utils/contentTreeUtils';
import { useMutation } from '@apollo/client/react';
import { Box, Button, DialogActions, Divider, TextField, Typography } from '@mui/material';
import Dialog from '@mui/material/Dialog';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import { CldImage } from 'next-cloudinary';
import { useEffect, useState } from 'react';

export function CreateNodeDialog() {
  const {
    createNodeType: nodeType,
    createLoading,
    createItemLoading,
    createMediaLoading,
    setCreateNodeType,
    handleCreateNode,
    handleCreateItem,
    handleCreateMedia,
  } = useContentTreeContext();
  const loading = createLoading || createItemLoading || createMediaLoading;
  const [name, setName] = useState('');
  const [nodeSelected, setNodeSelected] = useState<NodeDataType | null>(null);
  const [mediaUploaded, setMediaUploaded] = useState<CloudinaryUploadResult | undefined>(undefined);

  useEffect(() => {
    setName('');
    setNodeSelected(null);
    setMediaUploaded(undefined);
  }, [nodeType]);

  const handleSubmit = async (event: React.SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedName = name.trim();
    if (!trimmedName || loading || (nodeType === 'ITEM' && !nodeSelected)) return;
    if (!nodeType) return;

    let created = false;
    switch (nodeType) {
      case 'ITEM':
        if (nodeSelected) created = await handleCreateItem(nodeType, trimmedName, nodeSelected.id);
        break;
      case 'MEDIA':
        if (mediaUploaded) created = await handleCreateMedia(nodeType, trimmedName, mediaUploaded);
        break;
      default:
        created = await handleCreateNode(nodeType, trimmedName);
        break;
    }
    if (created) setCreateNodeType(null);
  };

  if (!nodeType) return null;

  return (
    <Dialog open onClose={() => setCreateNodeType(null)} maxWidth={false} {...dialogProps}>
      <form onSubmit={handleSubmit}>
        <DialogTitle>Create {getNodeTypeLabel(nodeType)}</DialogTitle>
        <DialogContent sx={{ p: '1rem !important' }}>
          <TextField
            autoFocus
            fullWidth
            size="small"
            label="Name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            disabled={loading}
            required
              </Typography>
              <NodePickerTree
                path={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/templates'}
                hasHierarchy
                allowedNodeTypes={new Set<NodeType>(['TEMPLATE'])}
                onClick={(node, event) => {
                  event.preventDefault();
                  event.stopPropagation();
                  setNodeSelected(node);
                }}
              />
              <Typography variant="body2" sx={{ mt: 1 }}>
                {nodeSelected ? `Selected: ${nodeSelected.displayName}` : 'No template selected'}
              </Typography>
            </Box>
          )}
          {nodeType === 'MEDIA' && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Media
              </Typography>
              <Box
                sx={{
                  display: 'flex',
                  flexDirection: 'row',
                  gap: '0.5rem',
                  flexWrap: 'nowrap',
                  justifyContent: 'center',
                  alignItems: 'center',
                }}
              >
                <MediaUploadWidget onUploaded={setMediaUploaded} />
                <Divider orientation="vertical" flexItem />
                {mediaUploaded ? (
                  <CldImage
                    alt={mediaUploaded.asset_id}
                    src={mediaUploaded.public_id}
                    height={250}
                    width={250}
                  />
                ) : (
                  <Typography variant="body2" sx={{ mt: 1 }}>
                    No Image Uploaded
                  </Typography>
                )}
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCreateNodeType(null)} disabled={loading}>
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            disabled={
              loading ||
              !name.trim() ||
              (nodeType === 'ITEM' && !nodeSelected) ||
              (nodeType === 'MEDIA' && !mediaUploaded)
            }
          >
            Create
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}

export function ConfirmNodeDeleteDialog() {
  const {
    contextMenu,
    deleteDialogOpen: open,
    setDeleteDialogOpen: setOpen,
    handleClose: closeContextMenu,
    refetchNodeQueries,
  } = useContentTreeContext();
  const node = contextMenu?.node;
  const [deleteNodeMutation, { loading }] = useMutation(DeleteNodeDocument);
  const nodeContext = useNodeContext();

  const handleClose = async (
    event: { preventDefault: () => void; stopPropagation: () => void },
    reason: 'backdropClick' | 'escapeKeyDown' | 'submit' | 'cancel'
  ) => {
    event.preventDefault();
    event.stopPropagation();
    if (loading) return;

    if (reason === 'submit') {
      if (!node) return;
      try {
        const result = await deleteNodeMutation({ variables: { id: node.id } });
        if (result.error) {
          showError(result.error);
          return;
        }
        await refetchNodeQueries([node.parentId ?? '']);
        if (nodeContext.node?.id === node.id) nodeContext.setNode(undefined);

        showInfo('Deleted');
      } catch (error) {
        showError(error);
      }
    }
    closeContextMenu();
    setOpen(false);
  };

  if (!node) return null;

  return (
    <Dialog
      open={open}
      onClose={(event, reason) => handleClose(event as Event, reason)}
      scroll="paper"
      maxWidth={false}
      {...dialogProps}
    >
      <DialogTitle>Confirm delete</DialogTitle>
      <DialogContent dividers>
        <Typography>Are you sure you want to delete {node.displayName} ?</Typography>
      </DialogContent>
      <DialogActions>
        <Button
          variant="outlined"
          onClick={(event) => handleClose(event, 'cancel')}
          disabled={loading}
        >
          Cancel
        </Button>
        <Button
          variant="contained"
          onClick={(event) => handleClose(event, 'submit')}
          disabled={loading}
        >
          Delete
        </Button>
      </DialogActions>
    </Dialog>
  );
}

export function RenameNodeDialog() {
  const {
    contextMenu,
    renameDialogOpen: open,
    setRenameDialogOpen: setOpen,
    handleClose: closeContextMenu,
    refetchNodeQueries,
  } = useContentTreeContext();
  const node = contextMenu?.node;
  const [name, setName] = useState(() => getNodeName(node?.path));
  const [displayName, setDisplayName] = useState(node?.displayName ?? '');
  const [updateNodeMutation, { loading }] = useMutation(UpdateNodeDocument);
  const nodeContext = useNodeContext();

  const handleClose = () => {
    if (loading) return;
    setOpen(false);
    closeContextMenu();
  };

  const handleSubmit = async (event: React.SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!node || !name.trim()) return;

    try {
      const result = await updateNodeMutation({
        variables: {
          id: node.id,
          input: { name: name.trim(), displayName: displayName.trim() || null },
        },
      });
      if (result.error || !result.data?.updateNode) {
        if (result.error) showError(result.error);
        return;
      }
      const updatedNode = result.data.updateNode;
      if (nodeContext.node?.id === updatedNode.id) {
        nodeContext.setNode((currentNode) =>
          currentNode
            ? { ...currentNode, displayName: updatedNode.displayName, path: updatedNode.path }
            : currentNode
        );
      }
      await refetchNodeQueries([updatedNode.id]);
      setOpen(false);
      closeContextMenu();
      showSuccess(`${name.trim()} renamed`);
    } catch (error) {
      showError(error);
    }
  };

  if (!node) return null;

  return (
    <Dialog open={open} onClose={handleClose} maxWidth={false} {...dialogProps}>
      <form onSubmit={handleSubmit}>
        <DialogTitle>Rename node</DialogTitle>
        <DialogContent sx={{ p: '1rem !important' }}>
          <TextField
            autoFocus
            fullWidth
            size="small"
            label="Name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            disabled={loading}
          />
          <TextField
            fullWidth
            size="small"
            label="Display name"
            value={displayName}
            onChange={(event) => setDisplayName(event.target.value)}
            disabled={loading}
            sx={{ mt: 2 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={handleClose} disabled={loading}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={loading || !name.trim()}>
            Rename
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}

const dialogProps = {
  slotProps: {
    paper: { sx: { width: 'min(22rem, calc(100vw - 2rem))' } },
  },
};

function getNodeName(path?: string) {
  if (!path) return '';
  return path.split('/').filter(Boolean).at(-1) ?? '';
}
