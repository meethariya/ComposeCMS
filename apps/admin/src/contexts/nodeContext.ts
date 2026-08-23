'use client';

import { NodePropertiesFragment } from '@/graphql/queries/nodes.generated';
import { ErrorLike } from '@apollo/client';
import { createContext, Dispatch, SetStateAction, useContext } from 'react';

type NodeContextValue = {
  node: NodePropertiesFragment | undefined;
  setNode: Dispatch<SetStateAction<NodePropertiesFragment | undefined>>;
  loading: boolean;
  setLoading: Dispatch<SetStateAction<boolean>>;
  error: ErrorLike | undefined;
  setError: Dispatch<SetStateAction<ErrorLike | undefined>>;
};

export const NodeContext = createContext<NodeContextValue | undefined>(undefined);

export function useNodeContext() {
  const context = useContext(NodeContext);

  if (!context) throw new Error('useNodeContext must be used within NodeProvider');

  return context;
}
