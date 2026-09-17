import { NodeDataType } from '@/contexts/nodeContext';
import ClipboardData from '@/types/ClipboardDataType';

export type NodeContextMenuState = {
  node: NodeDataType;
  mouseX: number;
  mouseY: number;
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

export function getNodeName(path?: string): string {
  if (!path) return '';
  return path.split('/').filter(Boolean).at(-1) ?? '';
}

export function createClipboardData(
  operation: ClipboardData['operation'],
  nodeId: string,
  parentId?: string
): ClipboardData {
  return {
    type: 'composecms-node',
    operation,
    nodeId,
    ...(parentId ? { parentId } : {}),
  };
}
