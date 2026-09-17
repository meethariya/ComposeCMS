'use client';

import { NodeDataType } from '@/contexts/nodeContext';
import ClipboardData from '@/types/ClipboardDataType';
import { createClipboardData, getClipboardNode } from '@/utils/contentTreeUtils';
import { useCallback } from 'react';

type CopyOrMove = (nodeId: string, parentId: string, sourceParentId?: string) => Promise<void>;

export function useContentTreeClipboard(
  contextMenu: { node: NodeDataType } | null,
  handleClose: () => void,
  copyNode: CopyOrMove,
  moveNode: CopyOrMove
) {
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

  const handleContextMenu = useCallback(
    async (node: NodeDataType, event: React.MouseEvent<HTMLButtonElement>) => {
      event.preventDefault();
      event.stopPropagation();
      const canPaste = !!(await getClipboardNode());
      return { node, canPaste, mouseX: event.clientX, mouseY: event.clientY };
    },
    []
  );

  const handlePaste = useCallback(async () => {
    if (!contextMenu) return;
    const clipboardNode = await getClipboardNode();
    if (!clipboardNode) return;

    if (clipboardNode.operation === 'copy') {
      await copyNode(clipboardNode.nodeId, contextMenu.node.id);
    } else {
      await moveNode(clipboardNode.nodeId, contextMenu.node.id, clipboardNode.parentId);
    }
    handleClose();
  }, [contextMenu, copyNode, handleClose, moveNode]);

  return { handleContextMenu, writeClipboardNode, handlePaste };
}
