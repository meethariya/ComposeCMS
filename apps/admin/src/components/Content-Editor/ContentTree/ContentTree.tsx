'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  CopyNodeDocument,
  DeleteNodeDocument,
  MoveNodeDocument,
  UpdateNodeDocument,
} from '@/graphql/mutations/nodeMutations.generated';
import { GetNodeChildrenDocument, GetNodeDocument } from '@/graphql/queries/nodes.generated';
import ClipboardData from '@/types/ClipboardDataType';
import { ErrorLike } from '@apollo/client';
import { useApolloClient, useMutation } from '@apollo/client/react';
import AddIcon from '@mui/icons-material/Add';
import ContentCopyIcon from '@mui/icons-material/ContentCopy';
import ContentCutIcon from '@mui/icons-material/ContentCut';
import ContentPasteIcon from '@mui/icons-material/ContentPaste';
import DeleteIcon from '@mui/icons-material/Delete';
import DriveFileRenameOutlineIcon from '@mui/icons-material/DriveFileRenameOutline';
import RefreshIcon from '@mui/icons-material/Refresh';
import { Button, DialogActions, TextField, Typography } from '@mui/material';
import Dialog from '@mui/material/Dialog';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import Divider from '@mui/material/Divider';
import ListItemIcon from '@mui/material/ListItemIcon';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import { OverridableComponent } from '@mui/material/OverridableComponent';
import { SvgIconTypeMap } from '@mui/material/SvgIcon';
import { Dispatch, JSX, MouseEvent, SetStateAction, useState } from 'react';
import styles from './ContentTree.module.scss';

async function getClipboardNode() {
  try {
    const text = await navigator.clipboard.readText();
    const data = JSON.parse(text) as ClipboardData;

    if (!data || data.type !== 'composecms-node') return null;

    return data;
  } catch {
    return null;
  }
}

type NodeContextMenuState = {
  node: NodeDataType;
  mouseX: number;
  mouseY: number;
};

type MenuItemProps = {
  cta: () => void;
  Icon: OverridableComponent<SvgIconTypeMap>;
  label: string;
  disabled?: boolean;
};

export default function ContentTree() {
  const [contextMenu, setContextMenu] = useState<NodeContextMenuState | null>(null);
  const [canPasteNode, setCanPasteNode] = useState(false);
  const [deleteDialogOpen, setDeletedialogOpen] = useState(false);
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);

  const nodeContext = useNodeContext();

  const client = useApolloClient();

  const [copyNodeMutation, { loading: copyLoading }] = useMutation(CopyNodeDocument);
  const [moveNodeMutation, { loading: moveLoading }] = useMutation(MoveNodeDocument);

  function loadData(node: NodeDataType, event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault();
    event.stopPropagation();

    if (nodeContext.node && nodeContext.node.id === node.id) return;

    nodeContext.setNode(node);
  }

  async function refetchNodeQueries(nodeIds: readonly string[]) {
    const uniqueNodeIds = [...new Set(nodeIds.filter(Boolean))];

    if (!uniqueNodeIds.length) return;

    await Promise.all(
      uniqueNodeIds.flatMap((id) => [
        client.query({
          query: GetNodeDocument,
          variables: { id },
          fetchPolicy: 'network-only',
        }),
        client.query({
          query: GetNodeChildrenDocument,
          variables: { id },
          fetchPolicy: 'network-only',
        }),
      ])
    );
  }

  async function copyNode(nodeId: string, parentId: string) {
    try {
      const result = await copyNodeMutation({
        variables: {
          nodeId,
          parentId,
        },
      });

      if (result.error) {
        console.warn(result.error);
        return;
      }

      const copiedNode = result.data?.copyNode;

      if (!copiedNode) return;

      await refetchNodeQueries([parentId]);
      nodeContext.setNode(copiedNode);
    } catch (error) {
      console.warn(error as ErrorLike);
    }
  }

  async function moveNode(nodeId: string, parentId: string, sourceParentId?: string) {
    try {
      const result = await moveNodeMutation({
        variables: {
          nodeId,
          parentId,
        },
      });

      if (result.error) {
        console.warn(result.error);
        return;
      }

      const movedNode = result.data?.moveNode;

      if (!movedNode) return;

      await refetchNodeQueries([sourceParentId ?? '', parentId]);
      nodeContext.setNode(movedNode);
    } catch (error) {
      console.warn(error as ErrorLike);
    }
  }

  const handleClose = () => {
    setContextMenu(null);
  };

  const handleContextMenu = async (node: NodeDataType, event: MouseEvent<HTMLButtonElement>) => {
    event.preventDefault();

    setCanPasteNode(!!(await getClipboardNode()));

    setContextMenu({
      node,
      mouseX: event.clientX,
      mouseY: event.clientY,
    });
  };

  const handleCreate = () => {};
  const handleRename = () => {
    if (contextMenu) setRenameDialogOpen(true);
  };

  const handleRefresh = async () => {
    const node = contextMenu?.node;

    if (!node) return;

    await refetchNodeQueries([node.id]);

    handleClose();
  };

  const handleCopy = async () => {
    if (!contextMenu) return;

    const data: ClipboardData = {
      type: 'composecms-node',
      operation: 'copy',
      nodeId: contextMenu.node.id,
      ...(contextMenu.node.parentId ? { parentId: contextMenu.node.parentId } : {}),
    };
    await navigator.clipboard.writeText(JSON.stringify(data));

    handleClose();
  };

  const handlePaste = async () => {
    if (!contextMenu) return;

    const clipboardNode = await getClipboardNode();

    if (!clipboardNode) return;

    const operation = clipboardNode.operation;

    switch (operation) {
      case 'copy':
        await copyNode(clipboardNode.nodeId, contextMenu.node.id);
        break;
      case 'cut':
        await moveNode(clipboardNode.nodeId, contextMenu.node.id, clipboardNode.parentId);
        break;
      default:
        break;
    }

    handleClose();
  };

  const handleCut = async () => {
    if (!contextMenu) return;

    const data: ClipboardData = {
      type: 'composecms-node',
      operation: 'cut',
      nodeId: contextMenu.node.id,
      ...(contextMenu.node.parentId ? { parentId: contextMenu.node.parentId } : {}),
    };
    await navigator.clipboard.writeText(JSON.stringify(data));

    handleClose();
  };

  const handleDelete = () => {
    setDeletedialogOpen(true);
  };

  return (
    <aside className={styles.tree}>
      <ul className={styles.rootList}>
        <ContentNode
          defaultExpanded
          hasHierarchy
          onClick={loadData}
          onContextClick={handleContextMenu}
        />
      </ul>
      <Menu
        open={!!contextMenu}
        onClose={handleClose}
        anchorReference="anchorPosition"
        anchorPosition={
          contextMenu
            ? {
                top: contextMenu.mouseY,
                left: contextMenu.mouseX,
              }
            : undefined
        }
        slotProps={{
          paper: {
            sx: {
              minWidth: 130,
            },
          },
          list: {
            dense: true,
            sx: {
              py: 0.25,
            },
          },
        }}
      >
        <RenderMenuItem cta={handleCreate} Icon={AddIcon} label="Create" />
        <RenderMenuItem cta={handleRename} Icon={DriveFileRenameOutlineIcon} label="Rename" />
        <RenderMenuItem cta={handleRefresh} Icon={RefreshIcon} label="Refresh" />
        <Divider />

        <RenderMenuItem cta={handleCut} Icon={ContentCutIcon} label="Cut" disabled={moveLoading} />
        <RenderMenuItem
          cta={handleCopy}
          Icon={ContentCopyIcon}
          label="Copy"
          disabled={copyLoading}
        />
        <RenderMenuItem
          cta={handlePaste}
          Icon={ContentPasteIcon}
          label="Paste"
          disabled={copyLoading || moveLoading || !canPasteNode}
        />

        <Divider />

        <RenderMenuItem cta={handleDelete} Icon={DeleteIcon} label="Delete" />
      </Menu>
      <ConfirmNodeDeleteDialog
        node={contextMenu?.node}
        open={deleteDialogOpen}
        setOpen={setDeletedialogOpen}
        closeContextMenu={handleClose}
        refetchNodeQueries={refetchNodeQueries}
      />
      <RenameNodeDialog
        key={contextMenu?.node.id ?? 'rename-node-dialog'}
        node={contextMenu?.node}
        open={renameDialogOpen}
        setOpen={setRenameDialogOpen}
        closeContextMenu={handleClose}
        refetchNodeQueries={refetchNodeQueries}
      />
    </aside>
  );
}

function RenderMenuItem({ cta, Icon, label, disabled }: MenuItemProps): JSX.Element {
  return (
    <MenuItem
      onClick={cta}
      disabled={disabled}
      sx={{
        minHeight: 26,
        py: 0,
        px: 1,
        fontSize: '0.75rem',
      }}
    >
      <ListItemIcon
        sx={{
          minWidth: 22,
          '& svg': {
            fontSize: 14,
          },
        }}
      >
        <Icon sx={{ fontSize: 14 }} />
      </ListItemIcon>
      {label}
    </MenuItem>
  );
}

function ConfirmNodeDeleteDialog(props: {
  open: boolean;
  setOpen: Dispatch<SetStateAction<boolean>>;

  node?: NodeDataType;
  closeContextMenu: () => void;
  refetchNodeQueries: (nodeIds: readonly string[]) => Promise<void>;
}) {
  const [deleteNodeMutation, { loading }] = useMutation(DeleteNodeDocument);
  const nodeContext = useNodeContext();

  const handleClose = async (
    e: { preventDefault: () => void; stopPropagation: () => void },
    reason: 'backdropClick' | 'escapeKeyDown' | 'submit' | 'cancel'
  ) => {
    e.preventDefault();
    e.stopPropagation();

    if (loading) return;

    if (reason === 'submit') {
      if (!props.node) return;

      const result = await deleteNodeMutation({
        variables: {
          id: props.node.id,
        },
      });

      if (result.error) {
        console.warn(result.error);
        return;
      }
      await props.refetchNodeQueries([props.node.parentId ?? '']);

      if (nodeContext.node && nodeContext.node.id === props.node.id) nodeContext.setNode(undefined);
    }

    props.closeContextMenu();
    props.setOpen(false);
  };

  if (!props.node) return null;

  return (
    <Dialog
      open={props.open}
      onClose={(e, reason) => handleClose(e as Event, reason)}
      scroll="paper"
      maxWidth={false}
      slotProps={{
        paper: {
          sx: {
            width: 'min(22rem, calc(100vw - 2rem))',
          },
        },
      }}
    >
      <DialogTitle>Confirm delete</DialogTitle>
      <DialogContent
        dividers
        sx={{
          position: 'relative',
          display: 'flex',
          flexDirection: 'row',
          flexWrap: 'nowrap',
          gap: '0.25rem',
        }}
      >
        <Typography>Are you sure you want to delete {props.node.displayName} ?</Typography>
      </DialogContent>
      <DialogActions>
        <Button variant="outlined" onClick={(e) => handleClose(e, 'cancel')} disabled={loading}>
          Cancel
        </Button>
        <Button variant="contained" onClick={(e) => handleClose(e, 'submit')} disabled={loading}>
          Delete
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function RenameNodeDialog(props: {
  open: boolean;
  setOpen: Dispatch<SetStateAction<boolean>>;
  node?: NodeDataType;
  closeContextMenu: () => void;
  refetchNodeQueries: (nodeIds: readonly string[]) => Promise<void>;
}) {
  const [name, setName] = useState(() => getNodeName(props.node?.path));
  const [displayName, setDisplayName] = useState(props.node?.displayName ?? '');
  const [updateNodeMutation, { loading }] = useMutation(UpdateNodeDocument);
  const nodeContext = useNodeContext();

  const handleClose = () => {
    if (loading) return;

    props.setOpen(false);
    props.closeContextMenu();
  };

  const handleSubmit = async (event: React.SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!props.node || !name.trim()) return;

    const result = await updateNodeMutation({
      variables: {
        id: props.node.id,
        input: {
          name: name.trim(),
          displayName: displayName.trim() || null,
        },
      },
    });

    if (result.error || !result.data?.updateNode) {
      if (result.error) console.warn(result.error);
      return;
    }

    const updatedNode = result.data.updateNode;

    if (nodeContext.node?.id === updatedNode.id) {
      nodeContext.setNode((currentNode) =>
        currentNode
          ? {
              ...currentNode,
              displayName: updatedNode.displayName,
              path: updatedNode.path,
            }
          : currentNode
      );
    }

    await props.refetchNodeQueries([updatedNode.id]);
    props.setOpen(false);
    props.closeContextMenu();
  };

  if (!props.node) return null;

  return (
    <Dialog
      open={props.open}
      onClose={handleClose}
      maxWidth={false}
      slotProps={{
        paper: {
          sx: {
            width: 'min(22rem, calc(100vw - 2rem))',
          },
        },
      }}
    >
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

function getNodeName(path?: string) {
  if (!path) return '';

  return path.split('/').filter(Boolean).at(-1) ?? '';
}
