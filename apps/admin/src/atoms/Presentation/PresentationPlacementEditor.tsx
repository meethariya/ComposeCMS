import { NodePickerTree } from '@/components/Forms/Fields/NodePicker/NodePicker';
import { NodeDataType } from '@/contexts/nodeContext';
import { usePresentationContext } from '@/contexts/presentationContext';
import {
  CopyPlacementDocument,
  CreatePlacementDocument,
  DeletePlacementDocument,
  PlacementOrder,
  UpdatePlacementDocument,
  type PlacementDataFragment,
} from '@/graphql/mutations/placementMutations.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { GetValidDatasourcesDocument } from '@/graphql/queries/renderings.generated';
import {
  readPresentationPlacementClipboard,
  usePresentationPlacementClipboard,
} from '@/hooks/usePresentationPlacementClipboard';
import { PresentationPlacement } from '@/types/__generated__/graphql';
import { showError, showSuccess } from '@/utils/snackbar';
import { useLazyQuery, useMutation, useQuery } from '@apollo/client/react';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import CloseIcon from '@mui/icons-material/Close';
import ContentCutIcon from '@mui/icons-material/ContentCut';
import ContentPasteIcon from '@mui/icons-material/ContentPaste';
import ControlPointIcon from '@mui/icons-material/ControlPoint';
import CopyAllIcon from '@mui/icons-material/CopyAll';
import DeleteIcon from '@mui/icons-material/Delete';
import DragIndicatorIcon from '@mui/icons-material/DragIndicator';
import MoreHorizIcon from '@mui/icons-material/MoreHoriz';
import UpdateIcon from '@mui/icons-material/Update';
import {
  Chip,
  Divider,
  ListItemIcon,
  ListItemText,
  Menu,
  MenuItem,
  SvgIconTypeMap,
} from '@mui/material';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import IconButton from '@mui/material/IconButton';
import { OverridableComponent } from '@mui/material/OverridableComponent';
import Tooltip from '@mui/material/Tooltip';
import Typography from '@mui/material/Typography';
import { JSX, MouseEvent, Ref, useState } from 'react';
import PresentationPlaceholderEditor from './PresentationPlaceholderEditor';

const RENDERINGS_PATH = `${process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root'}/renderings`;
const ITEMS_PATH = `${process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root'}/items`;

function toPresentationPlacement(placement: PlacementDataFragment): PresentationPlacement {
  return {
    __typename: 'PresentationPlacement',
    id: placement.id,
    rendering: {
      __typename: 'PresentationRendering',
      id: placement.rendering.id,
      componentName: placement.rendering.componentName,
      nodeId: placement.rendering.nodeId,
      datasourceTemplateId: placement.rendering.datasourceTemplateId,
      parametersTemplateId: placement.rendering.parametersTemplateId,
    },
    datasource: placement.datasource
      ? {
          __typename: 'PresentationPlacementDatasource',
          id: placement.datasource.id,
          nodeId: placement.datasource.node.id,
          displayName: placement.datasource.node.displayName,
          path: placement.datasource.node.path,
          groups: [],
        }
      : undefined,
    params: placement.params ?? undefined,
    placeholders: placement.rendering.placeholders.map((placeholder) => ({
      __typename: 'PresentationPlaceholder',
      id: placeholder.id,
      key: `${placeholder.key}##${placement.id}`,
      placements: [],
    })),
  };
}

type Props = {
  placement: PresentationPlacement;
  placeholderKey: string;
  dragHandleRef: Ref<SVGSVGElement>;
  closeChildPlaceholders: boolean;
};

type InsertPlacementProps = {
  placeholderKey: string;
  allowedRenderingIds: Set<string>;
  order: PlacementOrder;
};

type InsertPlacementDialogProps = InsertPlacementProps & {
  open: boolean;
  onClose: () => void;
  canPastePlacement: boolean;
  onClipboardUnavailable: () => void;
};

type UpdatePlacementDialogProps = {
  placement: PresentationPlacement;
  placeholderKey: string;
  open: boolean;
  onClose: () => void;
};

type MenuItemProps = {
  cta: (e: MouseEvent<HTMLElement, globalThis.MouseEvent>) => void | Promise<void>;
  Icon: OverridableComponent<SvgIconTypeMap>;
  label: string;
  disabled?: boolean;
  openSubMenu?: boolean;
};

export default function PresentationPlacementEditor({
  placement,
  placeholderKey,
  dragHandleRef,
  closeChildPlaceholders,
}: Props): JSX.Element {
  const { dispatch, itemId } = usePresentationContext();
  const { handleCopy: copyPlacement, handleCut: cutPlacement } = usePresentationPlacementClipboard(
    placement.id,
    placeholderKey,
    itemId
  );
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [updateDialogOpen, setUpdateDialogOpen] = useState(false);
  const open = Boolean(anchorEl);

  const handleClick = async (event: MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };
  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleCopy = async () => {
    try {
      await copyPlacement();
      handleClose();
    } catch (error) {
      showError(error);
    }
  };

  const handleCut = async () => {
    try {
      await cutPlacement();
      handleClose();
    } catch (error) {
      showError(error);
    }
  };

  const handleDelete = async () => {
    try {
      const result = await deletePlacement({
        variables: {
          id: placement.id,
        },
      });
      handleClose();

      if (result.error) {
        showError(result.error);
        return;
      }

      if (!result.data) {
        showError('Placement didnt get deleted, reload and try again.');
        return;
      }
      dispatch({
        type: 'DELETE',
        placementId: placement.id,
        placeholderKey,
      });
      showSuccess(`${placement.rendering.componentName} removed.`);
    } catch (error) {
      handleClose();
      showError(error);
    }
  };

  const [deletePlacement, { loading: deleteLoading }] = useMutation(DeletePlacementDocument);

  return (
    <Box
      component="article"
      sx={{ p: 1, border: 1, borderStyle: 'groove', borderColor: 'divider', bgcolor: 'Background' }}
    >
      <Box
        className="placementHeader"
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 1,
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <DragIndicatorIcon
            ref={dragHandleRef}
            className="dragHandle"
            sx={{ marginLeft: -0.5, cursor: 'grab', touchAction: 'none' }}
          />
          <Typography variant="subtitle1" sx={{ marginBottom: 0 }}>
            {placement.rendering.componentName}
          </Typography>
        </Box>
        <IconButton
          sx={{
            height: 24,
            width: 24,
            padding: 1,
          }}
          id={`more-button-${placement.id}`}
          aria-label="more"
          aria-controls={open ? `more-menu-${placement.id}` : undefined}
          aria-expanded={open}
          aria-haspopup="true"
          onClick={handleClick}
        >
          <MoreHorizIcon className="moreOptions" />
        </IconButton>
        <Menu
          id={`more-menu-${placement.id}`}
          anchorEl={anchorEl}
          open={open}
          onClose={handleClose}
          slotProps={{
            paper: { sx: { minWidth: 130 } },
            list: {
              dense: true,
              sx: { py: 0.25 },
              'aria-labelledby': `more-button-${placement.id}`,
            },
          }}
        >
          <RenderMenuItem
            cta={() => {
              handleClose();
              setUpdateDialogOpen(true);
            }}
            Icon={UpdateIcon}
            label="Update"
            disabled={deleteLoading}
          />
          <Divider sx={{ my: 0.5 }} />
          <RenderMenuItem
            cta={handleCopy}
            Icon={CopyAllIcon}
            label="Copy"
            disabled={deleteLoading}
          />
          <RenderMenuItem
            cta={handleCut}
            Icon={ContentCutIcon}
            label="Cut"
            disabled={deleteLoading}
          />
          <Divider sx={{ my: 0.5 }} />
          <RenderMenuItem
            cta={handleDelete}
            Icon={DeleteIcon}
            label="Delete"
            disabled={deleteLoading}
          />
        </Menu>
        <UpdatePlacementDialog
          placement={placement}
          placeholderKey={placeholderKey}
          open={updateDialogOpen}
          onClose={() => setUpdateDialogOpen(false)}
        />
      </Box>

      <Box className="placementContent">
        {placement.rendering.datasourceTemplateId && (
          <Typography variant="body2" sx={{ marginBottom: 1 }}>
            Datasource: {placement.datasource?.displayName}
          </Typography>
        )}
      </Box>

      <Box
        className="placementFooter"
        sx={{ display: 'flex', flexDirection: 'column', gap: '1rem', flexWrap: 'nowrap' }}
      >
        {placement.placeholders.map((placeholder) => {
          return (
            <PresentationPlaceholderEditor
              key={`${placeholder.id}-${closeChildPlaceholders}`}
              placeholder={placeholder}
            />
          );
        })}
      </Box>
    </Box>
  );
}

export const InsertPlacement = (props: InsertPlacementProps): JSX.Element => {
  const [open, setOpen] = useState(false);
  const [canPastePlacement, setCanPastePlacement] = useState(false);

  const handleOpen = async () => {
    setOpen(true);

    try {
      const clipboardPlacement = await readPresentationPlacementClipboard();
      setCanPastePlacement(clipboardPlacement !== null);
    } catch (error) {
      setCanPastePlacement(false);
      showError(error);
    }
  };

  return (
    <>
      <Tooltip title="Insert Placement" placement="top" arrow>
        <Box
          component="button"
          type="button"
          aria-label="Insert Placement"
          onClick={handleOpen}
          sx={{
            border: 2,
            borderStyle: 'dashed',
            borderColor: 'divider',
            borderRadius: 1,
            p: 0.5,
            my: -0.25,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            cursor: 'pointer',
            color: 'inherit',
            backgroundColor: 'transparent',
            width: '100%',
            '&:hover': {
              backgroundColor: 'action.hover',
            },
          }}
        >
          <ControlPointIcon fontSize="small" color="action" />
        </Box>
      </Tooltip>
      <InsertPlacementDialog
        {...props}
        open={open}
        onClose={() => setOpen(false)}
        canPastePlacement={canPastePlacement}
        onClipboardUnavailable={() => setCanPastePlacement(false)}
      />
    </>
  );
};

function InsertPlacementDialog({
  placeholderKey,
  allowedRenderingIds,
  order,
  open,
  onClose,
  canPastePlacement,
  onClipboardUnavailable,
}: InsertPlacementDialogProps): JSX.Element {
  const { itemId, dispatch } = usePresentationContext();
  const [allowedDatasourcesId, setAllowedDatasourcesId] = useState<Set<string> | null>(null);
  const [rendering, setRendering] = useState<NodeDataType | null>(null);
  const [datasource, setDatasource] = useState<NodeDataType | null>(null);
  const [createPlacement, { loading }] = useMutation(CreatePlacementDocument);
  const [copyPlacement, { loading: copyLoading }] = useMutation(CopyPlacementDocument);
  const [movePlacement, { loading: moveLoading }] = useMutation(UpdatePlacementDocument);
  const [getValidDatasources, { loading: datasourceLoading }] = useLazyQuery(
    GetValidDatasourcesDocument
  );
  const isSaving = loading || copyLoading || moveLoading;

  const selectRendering = async (node: NodeDataType) => {
    setRendering(node);
    setDatasource(null);
    try {
      const result = await getValidDatasources({
        variables: {
          nodeId: node.id,
        },
      });

      if (result.error) {
        showError(result.error);
        return;
      }
      const validDatasources = result.data?.getValidDatasourceItems;

      if (!validDatasources) {
        setAllowedDatasourcesId(null);
        return;
      }

      setAllowedDatasourcesId(new Set(validDatasources.map((d) => d.nodeId)));
    } catch (error) {
      showError(error);
    }
  };

  const closeDialog = () => {
    if (isSaving) return;

    setRendering(null);
    setDatasource(null);
    setAllowedDatasourcesId(null);
    onClose();
  };

  const handleSave = async () => {
    if (!rendering || isSaving) return;

    try {
      const result = await createPlacement({
        variables: {
          input: {
            itemId,
            placeholderKey,
            order,
            renderingId: rendering.id,
            datasourceId: datasource?.id,
          },
        },
      });

      if (result.error) {
        showError(result.error);
        return;
      }
      if (!result.data?.createPlacement) {
        showError('The placement could not be created.');
        return;
      }
      const presentationPlacement = toPresentationPlacement(result.data.createPlacement);
      dispatch({
        type: 'ADD',
        placeholderKey,
        order,
        placement: presentationPlacement,
      });

      showSuccess('Placement created');
      setRendering(null);
      setDatasource(null);
      onClose();
    } catch (error) {
      showError(error);
    }
  };

  const handlePaste = async () => {
    if (isSaving) return;

    try {
      const clipboardPlacement = await readPresentationPlacementClipboard();
      if (!clipboardPlacement) {
        onClipboardUnavailable();
        showError('The clipboard does not contain a placement to paste.');
        return;
      }

      const isAlreadyAtInsertionPoint =
        clipboardPlacement.operation === 'cut' &&
        clipboardPlacement.itemId === itemId &&
        clipboardPlacement.placeholderKey === placeholderKey &&
        order.position === 'AFTER' &&
        order.anchorPlacement === clipboardPlacement.placementId;

      if (isAlreadyAtInsertionPoint) {
        setRendering(null);
        setDatasource(null);
        setAllowedDatasourcesId(null);
        showSuccess('Placement is already at this position');
        onClose();
        return;
      }

      let placement: PlacementDataFragment | null | undefined;
      if (clipboardPlacement.operation === 'copy') {
        const result = await copyPlacement({
          variables: {
            id: clipboardPlacement.placementId,
            input: {
              itemId,
              placeholderKey,
              order,
            },
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }
        placement = result.data?.copyPlacement;
      } else {
        const result = await movePlacement({
          variables: {
            id: clipboardPlacement.placementId,
            input: {
              itemId,
              placeholderKey,
              order,
            },
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }
        placement = result.data?.updatePlacement;
      }

      if (!placement) {
        showError('The placement could not be pasted.');
        return;
      }

      if (clipboardPlacement.operation === 'cut' && clipboardPlacement.itemId === itemId) {
        dispatch({
          type: 'MOVE',
          sourcePlaceholderKey: clipboardPlacement.placeholderKey,
          placeholderKey,
          placementId: clipboardPlacement.placementId,
          order,
        });
      } else {
        dispatch({
          type: 'ADD',
          placeholderKey,
          order,
          placement: toPresentationPlacement(placement),
        });
      }

      showSuccess('Placement pasted');
      setRendering(null);
      setDatasource(null);
      setAllowedDatasourcesId(null);
      onClose();
    } catch (error) {
      showError(error);
    }
  };

  return (
    <Dialog open={open} onClose={closeDialog} maxWidth="sm" fullWidth>
      <DialogTitle sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        Insert Placement
        <IconButton
          aria-label="Close"
          onClick={closeDialog}
          disabled={isSaving}
          edge="end"
          size="small"
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>
      <DialogContent dividers sx={{ maxHeight: 280, overflowY: 'auto' }}>
        <Box
          sx={{
            display: 'flex',
            gap: 1,
            flexDirection: 'row',
            alignItems: 'flex-start',
            justifyContent: 'space-between',
            marginBottom: 1,
          }}
        >
          <Box sx={{ flex: 1 }}>
            <Typography variant="subtitle2" gutterBottom>
              Rendering
            </Typography>
            <NodePickerTree
              path={RENDERINGS_PATH}
              hasHierarchy
              allowedNodeTypes={new Set<NodeType>(['RENDERING'])}
              allowedNodes={allowedRenderingIds}
              onClick={selectRendering}
            />
          </Box>
          {rendering &&
            (datasourceLoading ? (
              <Typography variant="body2">Loading allowed datasources...</Typography>
            ) : !allowedDatasourcesId ? (
              <Typography variant="body2">This rendering does not need a datasource</Typography>
            ) : (
              <Box sx={{ flex: 1 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Datasource
                </Typography>
                <NodePickerTree
                  path={ITEMS_PATH}
                  hasHierarchy
                  allowedNodeTypes={new Set<NodeType>(['ITEM'])}
                  allowedNodes={allowedDatasourcesId.size ? allowedDatasourcesId : undefined}
                  onClick={setDatasource}
                />
              </Box>
            ))}
        </Box>
        {(rendering || datasource) && <Divider sx={{ my: 1 }} />}
        <Box
          sx={{
            display: 'flex',
            gap: 1,
            flexDirection: 'row',
            alignItems: 'flex-start',
            justifyContent: 'flex-start',
            marginBottom: 1,
          }}
        >
          {rendering && (
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flex: 1 }}>
              <Typography variant="subtitle2" gutterBottom>
                Selected Rendering:
              </Typography>
              <Chip label={rendering.displayName} />
            </Box>
          )}
          {rendering && datasource && (
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flex: 1 }}>
              <Typography variant="subtitle2" gutterBottom>
                Selected Datasource:
              </Typography>
              <Chip label={datasource.displayName} />
            </Box>
          )}
        </Box>
      </DialogContent>
      <DialogActions sx={{ justifyContent: 'flex-end' }}>
        <Button
          onClick={handlePaste}
          disabled={!canPastePlacement || isSaving}
          startIcon={<ContentPasteIcon />}
          sx={{ mr: 'auto' }}
        >
          Paste placement
        </Button>
        <Button onClick={closeDialog} disabled={isSaving}>
          Cancel
        </Button>
        <Button variant="contained" onClick={handleSave} disabled={!rendering || isSaving}>
          {loading ? 'Saving...' : 'Save'}
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function UpdatePlacementDialog({
  placement,
  placeholderKey,
  open,
  onClose,
}: UpdatePlacementDialogProps): JSX.Element {
  const { dispatch } = usePresentationContext();
  const [datasource, setDatasource] = useState<NodeDataType | null>(null);
  const [updatePlacement, { loading }] = useMutation(UpdatePlacementDocument);
  const {
    data,
    loading: datasourceLoading,
    error: datasourceError,
  } = useQuery(GetValidDatasourcesDocument, {
    variables: { nodeId: placement.rendering.nodeId },
    skip: !open,
  });
  const validDatasources = data?.getValidDatasourceItems;
  const allowedDatasourceIds = new Set(validDatasources?.map(({ nodeId }) => nodeId) ?? []);

  const closeDialog = () => {
    if (loading) return;

    setDatasource(null);
    onClose();
  };

  const handleSave = async () => {
    if (!canSave || loading) return;

    try {
      const result = await updatePlacement({
        variables: {
          id: placement.id,
          input: {
            datasourceId: datasource?.id ?? null,
          },
        },
      });

      if (result.error) {
        showError(result.error);
        return;
      }

      const updated = result.data?.updatePlacement;
      if (!updated) {
        showError('The placement could not be updated.');
        return;
      }

      dispatch({
        type: 'UPDATE',
        placeholderKey,
        placementId: placement.id,
        datasource: updated.datasource
          ? {
              __typename: 'PresentationPlacementDatasource',
              id: updated.datasource.id,
              nodeId: updated.datasource.node.id,
              displayName: updated.datasource.node.displayName,
              path: updated.datasource.node.path,
              groups: [],
            }
          : undefined,
      });

      showSuccess('Placement updated');
      setDatasource(null);
      onClose();
    } catch (error) {
      showError(error);
    }
  };

  const canSave =
    !datasourceLoading &&
    !datasourceError &&
    validDatasources !== undefined &&
    (validDatasources === null || (validDatasources.length > 0 && datasource !== null));

  return (
    <Dialog open={open} onClose={closeDialog} maxWidth="sm" fullWidth>
      <DialogTitle sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        Update Placement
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
        <Typography variant="body2" sx={{ mb: 1 }}>
          Rendering: {placement.rendering.componentName}
        </Typography>
        <Typography variant="body2" sx={{ mb: 1 }}>
          Current datasource: {placement.datasource?.displayName ?? 'None'}
        </Typography>
        {datasourceLoading ? (
          <Typography variant="body2">Loading valid datasources...</Typography>
        ) : datasourceError ? (
          <Typography color="error" variant="body2">
            Error loading valid datasources: {datasourceError.message}
          </Typography>
        ) : validDatasources === null ? (
          <Typography variant="body2">This rendering does not use a datasource.</Typography>
        ) : validDatasources?.length === 0 ? (
          <Typography color="error" variant="body2">
            This rendering has no valid datasources.
          </Typography>
        ) : validDatasources ? (
          <>
            <Typography variant="subtitle2" gutterBottom>
              Datasource
            </Typography>
            <NodePickerTree
              path={ITEMS_PATH}
              hasHierarchy
              allowedNodeTypes={new Set<NodeType>(['ITEM'])}
              allowedNodes={allowedDatasourceIds}
              onClick={setDatasource}
            />
            {datasource && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 1 }}>
                <Typography variant="subtitle2">Selected datasource:</Typography>
                <Chip label={datasource.displayName} />
              </Box>
            )}
          </>
        ) : null}
      </DialogContent>
      <DialogActions sx={{ justifyContent: 'flex-end' }}>
        <Button onClick={closeDialog} disabled={loading}>
          Cancel
        </Button>
        <Button variant="contained" onClick={handleSave} disabled={!canSave || loading}>
          {loading ? 'Saving...' : 'Save'}
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function RenderMenuItem({ cta, Icon, label, disabled, openSubMenu }: MenuItemProps): JSX.Element {
  return (
    <MenuItem
      onClick={cta}
      disabled={disabled}
      sx={{ minHeight: 26, py: 0, px: 1, fontSize: '0.75rem' }}
    >
      <ListItemIcon sx={{ minWidth: 22, '& svg': { fontSize: 14 } }}>
        <Icon sx={{ fontSize: 14 }} />
      </ListItemIcon>
      <ListItemText>{label}</ListItemText>
      {openSubMenu && <ChevronRightIcon fontSize="small" />}
    </MenuItem>
  );
}
