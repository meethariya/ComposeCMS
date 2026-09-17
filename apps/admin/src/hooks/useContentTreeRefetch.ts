'use client';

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
import { useApolloClient } from '@apollo/client/react';
import { useCallback } from 'react';

type NodeDetailRefetcher = (nodeId: string) => Promise<unknown>;

export function useContentTreeRefetch() {
  const client = useApolloClient();

  return useCallback(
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
}
