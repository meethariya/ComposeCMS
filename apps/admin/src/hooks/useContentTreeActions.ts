'use client';

import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import { CreateItemDocument } from '@/graphql/mutations/itemMutations.generated';
import { CreateMediaDocument } from '@/graphql/mutations/mediaMutations.generated';
import {
  CopyNodeDocument,
  CreateNodeDocument,
  MoveNodeDocument,
} from '@/graphql/mutations/nodeMutations.generated';
import { GetItemByIdDocument } from '@/graphql/queries/items.generated';
import { GetMediaByNodeIdDocument } from '@/graphql/queries/media.generated';
import {
  GetNodeChildrenDocument,
  GetNodeDocument,
  NodeType,
} from '@/graphql/queries/nodes.generated';
import {
  GetTemplateByNodeIdDocument,
  GetTemplateFieldByNodeIdDocument,
} from '@/graphql/queries/templates.generated';
import ClipboardData from '@/types/ClipboardDataType';
import {
  createClipboardData,
  getClipboardNode,
  NodeContextMenuState,
} from '@/utils/contentTreeUtils';
import { showError, showInfo, showSuccess } from '@/utils/snackbar';
import { useApolloClient, useMutation } from '@apollo/client/react';
import { MouseEvent, useCallback, useState } from 'react';
import { CloudinaryUploadResult } from './useMediaUpload';

type NodeDetailRefetcher = (nodeId: string) => Promise<unknown>;

export function useContentTreeActions() {
  const [contextMenu, setContextMenu] = useState<NodeContextMenuState | null>(null);
  const [canPasteNode, setCanPasteNode] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [createNodeType, setCreateNodeType] = useState<NodeType | null>(null);
  const [insertAnchorEl, setInsertAnchorEl] = useState<HTMLElement | null>(null);

  const nodeContext = useNodeContext();
  const client = useApolloClient();
  const [copyNodeMutation, { loading: copyLoading }] = useMutation(CopyNodeDocument);
  const [moveNodeMutation, { loading: moveLoading }] = useMutation(MoveNodeDocument);
  const [createNodeMutation, { loading: createLoading }] = useMutation(CreateNodeDocument);
  const [createItemMutation, { loading: createItemLoading }] = useMutation(CreateItemDocument);
  const [createMediaMutation, { loading: createMediaLoading }] = useMutation(CreateMediaDocument);

  const refetchNodeQueries = useCallback(
    async (nodeIds: readonly string[]) => {
      const uniqueNodeIds = [...new Set(nodeIds.filter(Boolean))];
      if (!uniqueNodeIds.length) return;

      const nodeDetailRefetchers: Partial<Record<NodeType, NodeDetailRefetcher>> = {
        ITEM: (nodeId) =>
          client.query({
            query: GetItemByIdDocument,
            variables: { nodeId },
            fetchPolicy: 'network-only',
          }),
        TEMPLATE: (nodeId) =>
          client.query({
            query: GetTemplateByNodeIdDocument,
            variables: { nodeId },
            fetchPolicy: 'network-only',
          }),
        TEMPLATE_FIELD: (nodeId) =>
          client.query({
            query: GetTemplateFieldByNodeIdDocument,
            variables: { nodeId },
            fetchPolicy: 'network-only',
          }),
        MEDIA: (nodeId) =>
          client.query({
            query: GetMediaByNodeIdDocument,
            variables: { nodeId },
            fetchPolicy: 'network-only',
          }),
      };

      await Promise.all(
        uniqueNodeIds.map(async (id) => {
          const nodeResult = await client.query({
            query: GetNodeDocument,
            variables: { id },
            fetchPolicy: 'network-only',
          });
          const nodeType = nodeResult.data?.node?.nodeType;
          const refetchDetails = nodeType ? nodeDetailRefetchers[nodeType] : undefined;

          await Promise.all([
            client.query({
              query: GetNodeChildrenDocument,
              variables: { id },
              fetchPolicy: 'network-only',
            }),
            refetchDetails?.(id),
          ]);
        })
      );
    },
    [client]
  );

  const handleClose = useCallback(() => setContextMenu(null), []);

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
      event.preventDefault();
      setCanPasteNode(!!(await getClipboardNode()));
      setContextMenu({ node, mouseX: event.clientX, mouseY: event.clientY });
    },
    []
  );

  const copyNode = useCallback(
    async (nodeId: string, parentId: string) => {
      try {
        const result = await copyNodeMutation({ variables: { nodeId, parentId } });
        if (result.error) {
          showError(result.error);
          return;
        }
        const copiedNode = result.data?.copyNode;
        if (!copiedNode) return;
        await refetchNodeQueries([parentId, copiedNode.id]);
        nodeContext.setNode(copiedNode);
        showSuccess('Copy success');
      } catch (error) {
        showError(error);
      }
    },
    [copyNodeMutation, nodeContext, refetchNodeQueries]
  );

  const moveNode = useCallback(
    async (nodeId: string, parentId: string, sourceParentId?: string) => {
      try {
        const result = await moveNodeMutation({ variables: { nodeId, parentId } });
        if (result.error) {
          showError(result.error);
          return;
        }
        const movedNode = result.data?.moveNode;
        if (!movedNode) return;
        await refetchNodeQueries([sourceParentId ?? '', parentId, movedNode.id]);
        nodeContext.setNode(movedNode);
        showSuccess('Move success');
      } catch (error) {
        showError(error);
      }
    },
    [moveNodeMutation, nodeContext, refetchNodeQueries]
  );

  const handleRefresh = useCallback(async () => {
    if (!contextMenu) return;
    await refetchNodeQueries([contextMenu.node.id]);
    handleClose();
    showInfo('Refreshed');
  }, [contextMenu, handleClose, refetchNodeQueries]);

  const writeClipboardNode = useCallback(
    async (operation: ClipboardData['operation']) => {
      if (!contextMenu) return;
      const data = createClipboardData(
        operation,
        contextMenu.node.id,
        contextMenu.node.parentId ?? undefined
      );
      await navigator.clipboard.writeText(JSON.stringify(data));
      handleClose();
    },
    [contextMenu, handleClose]
  );

  const handlePaste = useCallback(async () => {
    if (!contextMenu) return;
    const clipboardNode = await getClipboardNode();
    if (!clipboardNode) return;

    if (clipboardNode.operation === 'copy') {
      await copyNode(clipboardNode.nodeId, contextMenu.node.id);
    } else if (clipboardNode.operation === 'cut') {
      await moveNode(clipboardNode.nodeId, contextMenu.node.id, clipboardNode.parentId);
    }
    handleClose();
  }, [contextMenu, copyNode, handleClose, moveNode]);

  const handleCreateNode = useCallback(
    async (nodeType: NodeType, name: string) => {
      if (!contextMenu) return false;
      try {
        const result = await createNodeMutation({
          variables: { input: { parentId: contextMenu.node.id, name, nodeType } },
        });
        if (result.error) {
          showError(result.error);
          return false;
        }
        const createdNode = result.data?.createNode;
        await refetchNodeQueries([contextMenu.node.id, createdNode?.id ?? '']);
        handleClose();
        showSuccess(`${name} created`);
        return true;
      } catch (error) {
        showError(error);
        return false;
      }
    },
    [contextMenu, createNodeMutation, handleClose, refetchNodeQueries]
  );

  const handleCreateItem = useCallback(
    async (nodeType: NodeType, name: string, templateId: string) => {
      if (!contextMenu) return false;
      try {
        const result = await createItemMutation({
          variables: {
            input: {
              node: { name, nodeType, parentId: contextMenu.node.id },
              templateId,
            },
          },
        });
        if (result.error) {
          showError(result.error);
          return false;
        }
        await refetchNodeQueries([contextMenu.node.id, result.data?.createItem.node.id ?? '']);
        handleClose();
        showSuccess(`${name} created`);
        return true;
      } catch (error) {
        showError(error);
        return false;
      }
    },
    [contextMenu, createItemMutation, handleClose, refetchNodeQueries]
  );

  const handleCreateMedia = useCallback(
    async (nodeType: NodeType, name: string, mediaUploaded: CloudinaryUploadResult) => {
      if (!contextMenu) return false;

      try {
        const result = await createMediaMutation({
          variables: {
            input: {
              node: { name, nodeType, parentId: contextMenu.node.id },
              assetId: mediaUploaded.asset_id,
              publicId: mediaUploaded.public_id,
              secureUrl: mediaUploaded.secure_url,
              version: mediaUploaded.version,
            },
          },
        });
        if (result.error) {
          showError(result.error);
          return false;
        }
        await refetchNodeQueries([contextMenu.node.id, result.data?.createMedia.node.id ?? '']);
        handleClose();
        showSuccess(`${name} created`);
        return true;
      } catch (error) {
        showError(error);
        return false;
      }
    },
    [contextMenu, createMediaMutation, handleClose, refetchNodeQueries]
  );

  return {
    contextMenu,
    canPasteNode,
    deleteDialogOpen,
    renameDialogOpen,
    createNodeType,
    insertAnchorEl,
    copyLoading,
    moveLoading,
    createLoading,
    createItemLoading,
    createMediaLoading,
    loadData,
    handleContextMenu,
    handleClose,
    handleRefresh,
    handleCut: () => writeClipboardNode('cut'),
    handleCopy: () => writeClipboardNode('copy'),
    handlePaste,
    handleRename: () => {
      if (contextMenu) setRenameDialogOpen(true);
    },
    handleDelete: () => setDeleteDialogOpen(true),
    openCreateDialog: (nodeType: NodeType) => {
      setCreateNodeType(nodeType);
      setInsertAnchorEl(null);
    },
    handleCreateNode,
    handleCreateItem,
    handleCreateMedia,
    setDeleteDialogOpen,
    setRenameDialogOpen,
    setCreateNodeType,
    setInsertAnchorEl,
    refetchNodeQueries,
  };
}
