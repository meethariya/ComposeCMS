'use client';

import { NodeContext, NodeDataType } from '@/contexts/nodeContext';
import { ErrorLike } from '@apollo/client';
import { useState } from 'react';

interface Props {
  children: React.ReactNode;
}

export default function NodeProvider({ children }: Props) {
  const [node, setNode] = useState<NodeDataType | undefined>(undefined);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<ErrorLike | undefined>(undefined);

  return (
    <NodeContext.Provider
      value={{
        node,
        setNode,
        loading,
        setLoading,
        error,
        setError,
      }}
    >
      {children}
    </NodeContext.Provider>
  );
}
