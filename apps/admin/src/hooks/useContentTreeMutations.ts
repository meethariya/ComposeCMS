'use client';

import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import { CreateItemDocument } from '@/graphql/mutations/itemMutations.generated';
import { CreateMediaDocument } from '@/graphql/mutations/mediaMutations.generated';
import {
  CopyNodeDocument,
  CreateNodeDocument,
  MoveNodeDocument,
} from '@/graphql/mutations/nodeMutations.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { useCallback } from 'react';
import { CloudinaryUploadResult } from './useMediaUpload';

type ContextMenu = { node: NodeDataType } | null;
type RefetchNodes = (nodeIds: readonly string[]) => Promise<void>;

export function useContentTreeMutations(
  contextMenu: ContextMenu,
  handleClose: () => void,
  refetchNodeQueries: RefetchNodes
) {
  const nodeContext = useNodeContext();
  const [copyNodeMutation, { loading: copyLoading }] = useMutation(CopyNodeDocument);
  const [moveNodeMutation, { loading: moveLoading }] = useMutation(MoveNodeDocument);
  const [createNodeMutation, { loading: createLoading }] = useMutation(CreateNodeDocument);
  const [createItemMutation, { loading: createItemLoading }] = useMutation(CreateItemDocument);
  const [createMediaMutation, { loading: createMediaLoading }] = useMutation(CreateMediaDocument);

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

  const createNode = useCallback(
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

  const createItem = useCallback(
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

  const createMedia = useCallback(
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
    copyNode,
    moveNode,
    createNode,
    createItem,
    createMedia,
    copyLoading,
    moveLoading,
    createLoading,
    createItemLoading,
    createMediaLoading,
  };
}
