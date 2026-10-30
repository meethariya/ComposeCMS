import { PublishItemDocument } from '@/graphql/mutations/publishMutations.generated';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import CloseIcon from '@mui/icons-material/Close';
import Button from '@mui/material/Button';
import Checkbox from '@mui/material/Checkbox';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormGroup from '@mui/material/FormGroup';
import FormHelperText from '@mui/material/FormHelperText';
import IconButton from '@mui/material/IconButton';
import { Dispatch, SetStateAction, useState } from 'react';

export default function PublishDialog({
  open,
  setOpen,
  itemId,
  nodeId,
  isFolder,
}: {
  open: boolean;
  setOpen: Dispatch<SetStateAction<boolean>>;
  isFolder: boolean;
  itemId?: string;
  nodeId?: string;
}) {
  const [includeDatasources, setIncludeDatasources] = useState<boolean>(false);
  const [includeChildren, setIncludeChildren] = useState<boolean>(false);

  const [publishItem, { loading, error }] = useMutation(PublishItemDocument);

  const closeDialog = () => {
    setIncludeDatasources(false);
    setIncludeChildren(false);
    setOpen(false);
  };

  const handlePublish = async () => {
    if (!itemId && !nodeId) return;

    try {
      const result = await publishItem({
        variables: {
          input: {
            ...(itemId ? { itemId: itemId } : {}),
            ...(nodeId ? { nodeId: nodeId } : {}),
            includeDatasources,
            includeChildren: isFolder || includeChildren,
          },
        },
      });

      if (error || result.error) {
        showError(error || result.error);
        return;
      }
      if (!result.data || !result.data.publish) {
        showError('Publishing failed.');
        return;
      }

      const job = result.data.publish;
      showSuccess(
        `Publish job created with ID: ${job.id}.` +
          (job.batchId ? ` Operation batched with batchId:${job.batchId}` : '')
      );
      closeDialog();
    } catch (error) {
      showError(error);
    }
  };

  if (!itemId && !nodeId) return <></>;

  return (
    <Dialog open={open} onClose={closeDialog} maxWidth="md">
      <DialogTitle sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        Publish Item
        <IconButton
          aria-label="Close"
          onClick={closeDialog}
          disabled={loading}
          edge="end"
          size="small"
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>
      <DialogContent dividers sx={{ maxHeight: 280, overflowY: 'auto' }}>
        <FormGroup>
          <FormControlLabel
            required
            control={
              <Checkbox
                checked={includeDatasources}
                onChange={(e) => setIncludeDatasources(e.target.checked)}
              />
            }
            label="Publish datasources?"
          />
          <FormControlLabel
            required
            control={
              <Checkbox
                checked={isFolder || includeChildren}
                onChange={(e) => setIncludeChildren(e.target.checked)}
                disabled={isFolder}
              />
            }
            label="Publish children items?"
          />
          {isFolder && (
            <FormHelperText>
              Folders can only be published when publish children is enabled
            </FormHelperText>
          )}
        </FormGroup>
      </DialogContent>
      <DialogActions sx={{ justifyContent: 'flex-end' }}>
        <Button onClick={closeDialog} disabled={loading}>
          Cancel
        </Button>
        <Button variant="contained" onClick={handlePublish} disabled={loading}>
          {loading ? 'Publishing...' : 'Publish'}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
