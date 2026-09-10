'use client';

import ContentNode from '@/atoms/ContentNode/ContentNode';
import { NodePickerTree } from '@/components/Forms/Fields/NodePicker/NodePicker';
import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import { CreateItemDocument } from '@/graphql/mutations/itemMutations.generated';
import {
  CopyNodeDocument,
  CreateNodeDocument,
  DeleteNodeDocument,
  MoveNodeDocument,
  UpdateNodeDocument,
} from '@/graphql/mutations/nodeMutations.generated';
import {
  GetNodeChildrenDocument,
  GetNodeDocument,
  NodeType,
} from '@/graphql/queries/nodes.generated';
import ClipboardData from '@/types/ClipboardDataType';
import { ErrorLike } from '@apollo/client';
import { useApolloClient, useMutation } from '@apollo/client/react';
import AddIcon from '@mui/icons-material/Add';
import AddBoxIcon from '@mui/icons-material/AddBox';
import ArticleIcon from '@mui/icons-material/Article';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import ContentCopyIcon from '@mui/icons-material/ContentCopy';
import ContentCutIcon from '@mui/icons-material/ContentCut';
import ContentPasteIcon from '@mui/icons-material/ContentPaste';
import DeleteIcon from '@mui/icons-material/Delete';
import DriveFileRenameOutlineIcon from '@mui/icons-material/DriveFileRenameOutline';
import FolderIcon from '@mui/icons-material/Folder';
import RefreshIcon from '@mui/icons-material/Refresh';
import TextFieldsIcon from '@mui/icons-material/TextFields';
import ViewAgendaIcon from '@mui/icons-material/ViewAgenda';
import { Box, Button, DialogActions, ListItemText, TextField, Typography } from '@mui/material';
import Dialog from '@mui/material/Dialog';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import Divider from '@mui/material/Divider';
import ListItemIcon from '@mui/material/ListItemIcon';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import { OverridableComponent } from '@mui/material/OverridableComponent';
import { SvgIconTypeMap } from '@mui/material/SvgIcon';
import { Dispatch, JSX, MouseEvent, SetStateAction, useCallback, useMemo, useState } from 'react';
import styles from './ContentTree.module.scss';

type NodeContextMenuState = {
  node: NodeDataType;
  mouseX: number;
  mouseY: number;
};

type MenuItemProps = {
  cta: (e: MouseEvent<HTMLLIElement, globalThis.MouseEvent>) => void | Promise<void>;
  Icon: OverridableComponent<SvgIconTypeMap>;
  label: string;
  disabled?: boolean;
  openSubMenu?: boolean;
};

const ALLOWED_CREATE_OPTIONS: Record<NodeType, NodeType[]> = {
  FOLDER: ['FOLDER', 'TEMPLATE', 'ITEM'],
  ITEM: ['FOLDER', 'ITEM'],
  TEMPLATE: ['TEMPLATE_FIELD_GROUP'],
  TEMPLATE_FIELD_GROUP: ['TEMPLATE_FIELD'],
  TEMPLATE_FIELD: [],
};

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

export default function ContentTree() {
  const [contextMenu, setContextMenu] = useState<NodeContextMenuState | null>(null);
  const [canPasteNode, setCanPasteNode] = useState(false);
  const [deleteDialogOpen, setDeletedialogOpen] = useState(false);
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [createNodeType, setCreateNodeType] = useState<NodeType | null>(null);
  const [insertAnchorEl, setInsertAnchorEl] = useState<HTMLElement | null>(null);

  const nodeContext = useNodeContext();

  const client = useApolloClient();

  const [copyNodeMutation, { loading: copyLoading }] = useMutation(CopyNodeDocument);
  const [moveNodeMutation, { loading: moveLoading }] = useMutation(MoveNodeDocument);
  const [createNodeMutation, { loading: createLoading }] = useMutation(CreateNodeDocument);
  const [createItemMutation, { loading: createItemLoading }] = useMutation(CreateItemDocument);

  function loadData(node: NodeDataType, event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault();
    event.stopPropagation();

    if (nodeContext.node && nodeContext.node.id === node.id) return;

    nodeContext.setNode(node);
  }

  const refetchNodeQueries = useCallback(
    async (nodeIds: readonly string[]) => {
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
    },
    [client]
  );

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

  const handleCreateNode = useCallback(
    async (nodeType: NodeType, name: string) => {
      if (!contextMenu) return false;

      const result = await createNodeMutation({
        variables: {
          input: {
            parentId: contextMenu.node.id,
            name,
            nodeType,
          },
        },
      });

      if (result.error) {
        console.warn(result.error);
        return false;
      }

      await refetchNodeQueries([contextMenu.node.id]);
      handleClose();
      return true;
    },
    [contextMenu, createNodeMutation, refetchNodeQueries]
  );

  const handleCreateItem = useCallback(
    async (nodeType: NodeType, name: string, templateId: string) => {
      if (!contextMenu) return false;

      const result = await createItemMutation({
        variables: {
          input: {
            node: {
              name,
              nodeType,
              parentId: contextMenu.node.id,
            },
            templateId: templateId,
          },
        },
      });
      if (result.error) {
        console.warn(result.error);
        return false;
      }

      await refetchNodeQueries([contextMenu.node.id]);
      handleClose();
      return true;
    },
    [contextMenu, createItemMutation, refetchNodeQueries]
  );

  const openCreateDialog = useCallback((nodeType: NodeType) => {
    setCreateNodeType(nodeType);
    setInsertAnchorEl(null);
  }, []);

  const optionsByNodeType: Record<NodeType, MenuItemProps> = useMemo(() => {
    return {
      FOLDER: {
        cta: () => openCreateDialog('FOLDER'),
        Icon: FolderIcon,
        label: 'Folder',
      },
      ITEM: {
        cta: () => openCreateDialog('ITEM'),
        Icon: AddBoxIcon,
        label: 'Item',
      },
      TEMPLATE: {
        cta: () => openCreateDialog('TEMPLATE'),
        Icon: ArticleIcon,
        label: 'Template',
      },
      TEMPLATE_FIELD: {
        cta: () => openCreateDialog('TEMPLATE_FIELD'),
        Icon: TextFieldsIcon,
        label: 'Field',
      },
      TEMPLATE_FIELD_GROUP: {
        cta: () => openCreateDialog('TEMPLATE_FIELD_GROUP'),
        Icon: ViewAgendaIcon,
        label: 'Field Group',
      },
    };
  }, [openCreateDialog]);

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
        <RenderMenuItem
          cta={(e) => setInsertAnchorEl(e.currentTarget as HTMLElement)}
          Icon={AddIcon}
          label="Insert"
          openSubMenu
          disabled={
            !contextMenu ||
            !ALLOWED_CREATE_OPTIONS[contextMenu.node.nodeType].length ||
            createLoading ||
            createItemLoading
          }
        />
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
      <Menu
        anchorEl={insertAnchorEl}
        open={Boolean(insertAnchorEl)}
        onClose={() => setInsertAnchorEl(null)}
        anchorOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'left',
        }}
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
        {contextMenu &&
          ALLOWED_CREATE_OPTIONS[contextMenu.node.nodeType].map((nodeType) => {
            const option = optionsByNodeType[nodeType];
            return (
              <RenderMenuItem
                key={nodeType}
                cta={option.cta}
                Icon={option.Icon}
                label={option.label}
                openSubMenu={option.openSubMenu}
                disabled={createLoading || createItemLoading}
              />
            );
          })}
      </Menu>
      <CreateNodeDialog
        key={createNodeType ?? 'create-node-dialog'}
        nodeType={createNodeType}
        open={createNodeType !== null}
        loading={createLoading || createItemLoading}
        onClose={() => setCreateNodeType(null)}
        onSubmit={async (name, templateId) => {
          if (!createNodeType) return;

          const created =
            createNodeType === 'ITEM'
              ? templateId
                ? await handleCreateItem(createNodeType, name, templateId)
                : false
              : await handleCreateNode(createNodeType, name);

          if (created) setCreateNodeType(null);
        }}
      />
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

function CreateNodeDialog(props: {
  open: boolean;
  loading: boolean;
  nodeType: NodeType | null;
  onClose: () => void;
  onSubmit: (name: string, templateId?: string) => Promise<void>;
}) {
  const [name, setName] = useState('');
  const [nodeSelected, setNodeSelected] = useState<NodeDataType | null>(null);

  const handleSubmit = async (event: React.SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();

    const trimmedName = name.trim();
    if (!trimmedName || props.loading || (props.nodeType === 'ITEM' && !nodeSelected)) return;

    await props.onSubmit(trimmedName, nodeSelected ? nodeSelected.id : undefined);
  };

  if (!props.nodeType) return null;

  return (
    <Dialog
      open={props.open}
      onClose={props.onClose}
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
        <DialogTitle>Create {getNodeTypeLabel(props.nodeType)}</DialogTitle>
        <DialogContent sx={{ p: '1rem !important' }}>
          <TextField
            autoFocus
            fullWidth
            size="small"
            label="Name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            disabled={props.loading}
            required
          />
          {props.nodeType === 'ITEM' && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Template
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
        </DialogContent>
        <DialogActions>
          <Button onClick={props.onClose} disabled={props.loading}>
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            disabled={props.loading || !name.trim() || (props.nodeType === 'ITEM' && !nodeSelected)}
          >
            Create
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}

function getNodeTypeLabel(nodeType: NodeType) {
  return nodeType
    .toLowerCase()
    .split('_')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

function RenderMenuItem({ cta, Icon, label, disabled, openSubMenu }: MenuItemProps): JSX.Element {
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
      <ListItemText>{label}</ListItemText>
      {openSubMenu && <ChevronRightIcon fontSize="small" />}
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
