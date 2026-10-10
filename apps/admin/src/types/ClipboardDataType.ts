type ClipboardData =
  | {
      type: 'composecms-node';
      operation: 'copy' | 'cut';
      nodeId: string;
      parentId?: string;
    }
  | {
      type: 'composecms-placement';
      operation: 'copy' | 'cut';
      placementId: string;
      placeholderKey: string;
      itemId: string;
    };

export default ClipboardData;
