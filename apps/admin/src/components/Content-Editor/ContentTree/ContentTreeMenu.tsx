'use client';

import { useContentTreeContext } from '@/contexts/contentTreeContext';
import { getAllowedCreateOptions, getNodeTypeConfig } from '@/utils/nodeTypeConfig';
import AddIcon from '@mui/icons-material/Add';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import ContentCopyIcon from '@mui/icons-material/ContentCopy';
import ContentCutIcon from '@mui/icons-material/ContentCut';
import ContentPasteIcon from '@mui/icons-material/ContentPaste';
import DeleteIcon from '@mui/icons-material/Delete';
import DriveFileRenameOutlineIcon from '@mui/icons-material/DriveFileRenameOutline';
import PublishIcon from '@mui/icons-material/Publish';
import RefreshIcon from '@mui/icons-material/Refresh';
import Divider from '@mui/material/Divider';
import ListItemIcon from '@mui/material/ListItemIcon';
import ListItemText from '@mui/material/ListItemText';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import { OverridableComponent } from '@mui/material/OverridableComponent';
import { SvgIconTypeMap } from '@mui/material/SvgIcon';
import { JSX, MouseEvent } from 'react';

type MenuItemProps = {
  cta: (e: MouseEvent<HTMLLIElement, globalThis.MouseEvent>) => void | Promise<void>;
  Icon: OverridableComponent<SvgIconTypeMap>;
  label: string;
  disabled?: boolean;
  openSubMenu?: boolean;
};

export function ContentTreeContextMenu() {
  const {
    contextMenu,
    canPasteNode,
    copyLoading,
    moveLoading,
    createLoading,
    createItemLoading,
    createMediaLoading,
    handleClose,
    setInsertAnchorEl,
    handleRename,
    handleRefresh,
    handleCut,
    handleCopy,
    handlePaste,
    handleDelete,
    handlePublish,
  } = useContentTreeContext();

  const isNodeItem = contextMenu?.node.nodeType === 'ITEM';

  return (
    <Menu
      open={!!contextMenu}
      onClose={handleClose}
      anchorReference="anchorPosition"
      anchorPosition={
        contextMenu ? { top: contextMenu.mouseY, left: contextMenu.mouseX } : undefined
      }
      {...menuProps}
    >
      <RenderMenuItem
        cta={(event) => setInsertAnchorEl(event.currentTarget as HTMLElement)}
        Icon={AddIcon}
        label="Insert"
        openSubMenu
        disabled={
          !contextMenu ||
          !getAllowedCreateOptions(contextMenu.node).length ||
          createLoading ||
          createItemLoading ||
          createMediaLoading
        }
      />
      <RenderMenuItem cta={handleRename} Icon={DriveFileRenameOutlineIcon} label="Rename" />
      <RenderMenuItem cta={handleRefresh} Icon={RefreshIcon} label="Refresh" />
      <Divider />
      <RenderMenuItem cta={handleCut} Icon={ContentCutIcon} label="Cut" disabled={moveLoading} />
      <RenderMenuItem cta={handleCopy} Icon={ContentCopyIcon} label="Copy" disabled={copyLoading} />
      <RenderMenuItem
        cta={handlePaste}
        Icon={ContentPasteIcon}
        label="Paste"
        disabled={copyLoading || moveLoading || !canPasteNode}
      />
      <Divider />
      <RenderMenuItem cta={handleDelete} Icon={DeleteIcon} label="Delete" />
      {isNodeItem && (
        <>
          <Divider />
          <RenderMenuItem cta={handlePublish} Icon={PublishIcon} label="Publish" />
        </>
      )}
    </Menu>
  );
}

export function ContentTreeInsertMenu() {
  const {
    insertAnchorEl: anchorEl,
    contextMenu,
    createLoading,
    createItemLoading,
    createMediaLoading,
    setInsertAnchorEl,
    openCreateDialog,
  } = useContentTreeContext();

  return (
    <Menu
      anchorEl={anchorEl}
      open={Boolean(anchorEl)}
      onClose={() => setInsertAnchorEl(null)}
      anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
      transformOrigin={{ vertical: 'top', horizontal: 'left' }}
      {...menuProps}
    >
      {contextMenu &&
        getAllowedCreateOptions(contextMenu.node).map((nodeType) => {
          const config = getNodeTypeConfig(nodeType);
          return (
            <RenderMenuItem
              key={nodeType}
              cta={() => openCreateDialog(nodeType)}
              Icon={config.Icon}
              label={config.label}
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
