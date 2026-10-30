'use client';

import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { NodeContextMenuState } from '@/utils/contentTreeUtils';
import { showInfo } from '@/utils/snackbar';
import { MouseEvent, useCallback, useState } from 'react';
import { useContentTreeClipboard } from './useContentTreeClipboard';
import { useContentTreeMutations } from './useContentTreeMutations';
import { useContentTreeRefetch } from './useContentTreeRefetch';

export function useContentTreeActions() {
  const [contextMenu, setContextMenu] = useState<NodeContextMenuState | null>(null);
  const [canPasteNode, setCanPasteNode] = useState(false);
  const [canPublishNode, setCanPublishNode] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [publishDialogOpen, setPublishDialogOpen] = useState(false);
  const [createNodeType, setCreateNodeType] = useState<NodeType | null>(null);
  const [insertAnchorEl, setInsertAnchorEl] = useState<HTMLElement | null>(null);

  const nodeContext = useNodeContext();
  const refetchNodeQueries = useContentTreeRefetch();
  const handleClose = useCallback(() => setContextMenu(null), []);
  const mutations = useContentTreeMutations(contextMenu, handleClose, refetchNodeQueries);
  const clipboard = useContentTreeClipboard(
    contextMenu,
    handleClose,
    mutations.copyNode,
    mutations.moveNode
  );

  const loadData = useCallback(
    (node: NodeDataType, event: MouseEvent<HTMLButtonElement>) => {
      event.preventDefault();
      event.stopPropagation();
      if (nodeContext.node?.id === node.id) return;
      nodeContext.setNode(node);
    },
    [nodeContext]
  );

  const handleContextMenu = useCallback(
    async (node: NodeDataType, event: MouseEvent<HTMLButtonElement>) => {
      const result = await clipboard.handleContextMenu(node, event);
      setCanPasteNode(result.canPaste);
      setCanPublishNode(result.node.nodeType === 'ITEM' || result.node.nodeType === 'FOLDER');
      setContextMenu({
        node: result.node,
        mouseX: result.mouseX,
        mouseY: result.mouseY,
      });
    },
    [clipboard]
  );

  const handleRefresh = useCallback(async () => {
    if (!contextMenu) return;
    await refetchNodeQueries([contextMenu.node.id]);
    handleClose();
    showInfo('Refreshed');
  }, [contextMenu, handleClose, refetchNodeQueries]);

  const handleRename = useCallback(() => {
    if (contextMenu) setRenameDialogOpen(true);
  }, [contextMenu]);

  const handleDelete = useCallback(() => setDeleteDialogOpen(true), []);

  const handlePublish = useCallback(() => setPublishDialogOpen(true), []);

  const openCreateDialog = useCallback((nodeType: NodeType) => {
    setCreateNodeType(nodeType);
    setInsertAnchorEl(null);
  }, []);

  return {
    contextMenu,
    canPasteNode,
    canPublishNode,
    deleteDialogOpen,
    renameDialogOpen,
    publishDialogOpen,
    createNodeType,
    insertAnchorEl,
    ...mutations,
    loadData,
    handleContextMenu,
    handleClose,
    handleRefresh,
    handleCut: () => clipboard.writeClipboardNode('cut'),
    handleCopy: () => clipboard.writeClipboardNode('copy'),
    handlePaste: clipboard.handlePaste,
    handleRename,
    handleDelete,
    handlePublish,
    openCreateDialog,
    handleCreateNode: mutations.createNode,
    handleCreateItem: mutations.createItem,
    handleCreateMedia: mutations.createMedia,
    setDeleteDialogOpen,
    setRenameDialogOpen,
    setPublishDialogOpen,
    setCreateNodeType,
    setInsertAnchorEl,
    refetchNodeQueries,
  };
}
