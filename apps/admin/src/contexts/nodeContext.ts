'use client';

import { NodePropertiesFragment } from '@/graphql/queries/nodes.generated';
import { ErrorLike } from '@apollo/client';
import { createContext, Dispatch, SetStateAction, useContext } from 'react';

export type NodeDataType = Omit<NodePropertiesFragment, '__typename'>;

type NodeContextValue = {
  node: NodeDataType | undefined;
  setNode: Dispatch<SetStateAction<NodeDataType | undefined>>;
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
