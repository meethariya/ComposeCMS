type ClipboardData = {
  type: 'composecms-node';
  operation: 'copy' | 'cut';
  nodeId: string;
  parentId?: string;
};

export default ClipboardData;
