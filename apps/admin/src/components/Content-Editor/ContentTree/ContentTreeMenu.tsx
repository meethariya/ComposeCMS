'use client';

import { NodeDataType } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import ClipboardData from '@/types/ClipboardDataType';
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
import PermMediaIcon from '@mui/icons-material/PermMedia';
import RefreshIcon from '@mui/icons-material/Refresh';
import TextFieldsIcon from '@mui/icons-material/TextFields';
import ViewAgendaIcon from '@mui/icons-material/ViewAgenda';
import Divider from '@mui/material/Divider';
import ListItemIcon from '@mui/material/ListItemIcon';
import ListItemText from '@mui/material/ListItemText';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import { OverridableComponent } from '@mui/material/OverridableComponent';
import { SvgIconTypeMap } from '@mui/material/SvgIcon';
import { JSX, MouseEvent, useMemo } from 'react';

export type NodeContextMenuState = {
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

export const ALLOWED_CREATE_OPTIONS: Record<NodeType, NodeType[]> = {
  FOLDER: ['FOLDER', 'TEMPLATE', 'ITEM', 'MEDIA'],
  ITEM: ['FOLDER', 'ITEM'],
  TEMPLATE: ['TEMPLATE_FIELD_GROUP'],
  TEMPLATE_FIELD_GROUP: ['TEMPLATE_FIELD'],
  TEMPLATE_FIELD: [],
  MEDIA: [],
};

export async function getClipboardNode() {
  try {
    const text = await navigator.clipboard.readText();
    const data = JSON.parse(text) as ClipboardData;
    if (!data || data.type !== 'composecms-node') return null;
    return data;
  } catch {
    return null;
  }
}

type ContentTreeContextMenuProps = {
  contextMenu: NodeContextMenuState | null;
  canPasteNode: boolean;
  copyLoading: boolean;
  moveLoading: boolean;
  createLoading: boolean;
  createItemLoading: boolean;
  createMediaLoading: boolean;
  onClose: () => void;
  onInsert: (element: HTMLElement) => void;
  onRename: () => void;
  onRefresh: () => void | Promise<void>;
  onCut: () => void | Promise<void>;
  onCopy: () => void | Promise<void>;
  onPaste: () => void | Promise<void>;
  onDelete: () => void;
};

export function ContentTreeContextMenu({
  contextMenu,
  canPasteNode,
  copyLoading,
  moveLoading,
  createLoading,
  createItemLoading,
  createMediaLoading,
  onClose,
  onInsert,
  onRename,
  onRefresh,
  onCut,
  onCopy,
  onPaste,
  onDelete,
}: ContentTreeContextMenuProps) {
  return (
    <Menu
      open={!!contextMenu}
      onClose={onClose}
      anchorReference="anchorPosition"
      anchorPosition={
        contextMenu ? { top: contextMenu.mouseY, left: contextMenu.mouseX } : undefined
      }
      {...menuProps}
    >
      <RenderMenuItem
        cta={(event) => onInsert(event.currentTarget as HTMLElement)}
        Icon={AddIcon}
        label="Insert"
        openSubMenu
        disabled={
          !contextMenu ||
          !ALLOWED_CREATE_OPTIONS[contextMenu.node.nodeType].length ||
          createLoading ||
          createItemLoading ||
          createMediaLoading
        }
      />
      <RenderMenuItem cta={onRename} Icon={DriveFileRenameOutlineIcon} label="Rename" />
      <RenderMenuItem cta={onRefresh} Icon={RefreshIcon} label="Refresh" />
      <Divider />
      <RenderMenuItem cta={onCut} Icon={ContentCutIcon} label="Cut" disabled={moveLoading} />
      <RenderMenuItem cta={onCopy} Icon={ContentCopyIcon} label="Copy" disabled={copyLoading} />
      <RenderMenuItem
        cta={onPaste}
        Icon={ContentPasteIcon}
        label="Paste"
        disabled={copyLoading || moveLoading || !canPasteNode}
      />
      <Divider />
      <RenderMenuItem cta={onDelete} Icon={DeleteIcon} label="Delete" />
    </Menu>
  );
}

type ContentTreeInsertMenuProps = {
  anchorEl: HTMLElement | null;
  contextMenu: NodeContextMenuState | null;
  createLoading: boolean;
  createItemLoading: boolean;
  createMediaLoading: boolean;
  onClose: () => void;
  onCreate: (nodeType: NodeType) => void;
};

export function ContentTreeInsertMenu({
  anchorEl,
  contextMenu,
  createLoading,
  createItemLoading,
  createMediaLoading,
  onClose,
  onCreate,
}: ContentTreeInsertMenuProps) {
  const optionsByNodeType: Record<NodeType, MenuItemProps> = useMemo(
    () => ({
      FOLDER: { cta: () => onCreate('FOLDER'), Icon: FolderIcon, label: 'Folder' },
      ITEM: { cta: () => onCreate('ITEM'), Icon: AddBoxIcon, label: 'Item' },
      TEMPLATE: { cta: () => onCreate('TEMPLATE'), Icon: ArticleIcon, label: 'Template' },
      TEMPLATE_FIELD: {
        cta: () => onCreate('TEMPLATE_FIELD'),
        Icon: TextFieldsIcon,
        label: 'Field',
      },
      TEMPLATE_FIELD_GROUP: {
        cta: () => onCreate('TEMPLATE_FIELD_GROUP'),
        Icon: ViewAgendaIcon,
        label: 'Field Group',
      },
      MEDIA: {
        cta: () => onCreate('MEDIA'),
        Icon: PermMediaIcon,
        label: 'Media',
      },
    }),
    [onCreate]
  );

  return (
    <Menu
      anchorEl={anchorEl}
      open={Boolean(anchorEl)}
      onClose={onClose}
      anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
      transformOrigin={{ vertical: 'top', horizontal: 'left' }}
      {...menuProps}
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
              disabled={createLoading || createItemLoading || createMediaLoading}
            />
          );
        })}
    </Menu>
  );
}

const menuProps = {
  slotProps: {
    paper: { sx: { minWidth: 130 } },
    list: { dense: true, sx: { py: 0.25 } },
  },
};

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
