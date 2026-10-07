'use client';
import { NodeDataType } from '@/contexts/nodeContext';
import {
  GetNodeChildrenDocument,
  GetNodeDocument,
  NodeType,
} from '@/graphql/queries/nodes.generated';
import { useQuery } from '@apollo/client/react';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import { Box, IconButton } from '@mui/material';
import Skeleton from '@mui/material/Skeleton';
import Typography from '@mui/material/Typography';
import { memo, MouseEvent, useState } from 'react';
import styles from './ContentNode.module.scss';

export type NodeClickEvent = (node: NodeDataType, event: MouseEvent<HTMLButtonElement>) => void;
export type NodeContextClickEvent = (
  node: NodeDataType,
  event: MouseEvent<HTMLButtonElement>
) => void;

type Props = {
  onClick: NodeClickEvent;
  onContextClick?: NodeContextClickEvent;
  path?: string;
  node?: NodeDataType;
  defaultExpanded?: boolean;
  depth?: number;
  hasHierarchy?: boolean;
  allowedNodeTypes?: Set<NodeType>;
  allowedNodes?: Set<string>;
};

export default function ContentNode(props: Props) {
  const hasHierarchy = props.hasHierarchy ?? false;
  const [expanded, setExpanded] = useState(props.defaultExpanded ?? false);
  const [childrenLoaded, setChildrenLoaded] = useState(props.defaultExpanded ?? false);

  const depth = props.depth ?? 0;

  const shouldFetchNode = !props.node;
  const { data, loading, error } = useQuery(GetNodeDocument, {
    variables: {
      path:
        props.path && props.path.trim().length
          ? props.path
          : (process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root'),
    },
    skip: !shouldFetchNode,
  });
  const node = props.node ?? data?.node;
  const { allowed: allowedNode, message } = isNodeAllowed(
    props.allowedNodeTypes,
    props.allowedNodes,
    node
  );

  function toggleExpanded() {
    setExpanded((prev) => {
      const next = !prev;

      if (next) setChildrenLoaded(true);

      return next;
    });
  }

  return (
    <li className={styles.nodeWrapper}>
      <Box className={styles.nodeItem} sx={{ paddingLeft: `${depth * 1.25}rem` }}>
        {hasHierarchy && node && node.hasChildren && (
          <IconButton
            onClick={toggleExpanded}
            aria-label={expanded ? 'close' : 'open'}
            sx={{
              height: 12,
              width: 12,
              padding: 0,
            }}
          >
            <ChevronRightIcon
              sx={{
                transition: 'transform 150ms ease-in-out',
                ...(expanded ? { transform: 'rotate(90deg)' } : {}),
              }}
            />
          </IconButton>
        )}
        {loading ? (
          <Skeleton variant="text" sx={{ width: '100%' }} />
        ) : !node || error ? (
          <Typography className={styles.nodeName}>Error fetching data</Typography>
        ) : (
          <button
            className={`${styles.nodeButton}`}
            onClick={(e) => props.onClick(node, e)}
            aria-haspopup={!!props.onContextClick ? 'menu' : 'false'}
            onContextMenu={(e) =>
              props.onContextClick ? props.onContextClick(node, e) : undefined
            }
            disabled={!allowedNode}
            title={
              !allowedNode ? (message ?? `Node type: ${node.nodeType} is not allowed`) : node.path
            }
          >
            {node.displayName}
          </button>
        )}
      </Box>

      {node && childrenLoaded && (
        <ul className={styles.childrenList} hidden={!expanded}>
          <ContentNodeChildren
            parentId={node.id}
            depth={depth + 1}
            onClick={props.onClick}
            hasHierarchy={props.hasHierarchy ?? false}
            allowedNodeTypes={props.allowedNodeTypes}
            allowedNodes={props.allowedNodes}
            onContextClick={props.onContextClick}
          />
        </ul>
      )}
    </li>
  );
}

export const ContentNodeChildren = memo(function ContentNodeChildren({
  parentId,
  depth,
  onClick,
  onContextClick,
  hasHierarchy,
  allowedNodeTypes,
  allowedNodes,
}: {
  parentId: string;
  depth: number;
  onClick: NodeClickEvent;
  onContextClick?: NodeContextClickEvent;
  hasHierarchy: boolean;
  allowedNodeTypes?: Set<NodeType>;
  allowedNodes?: Set<string>;
}) {
  const { data, loading, error } = useQuery(GetNodeChildrenDocument, {
    variables: { id: parentId },
  });

  const children = data?.node?.children;

  if (loading)
    return (
      <Box sx={{ width: '100%', paddingLeft: `${depth * 1.25}rem`, marginTop: '0.5rem' }}>
        <Skeleton variant="text" />
      </Box>
    );

  if (!loading && (!children || error)) return <Typography>Error fetching data</Typography>;

  return (
    <>
      {data?.node?.children.map((child) => (
        <ContentNode
          key={child.id}
          node={child}
          path={child.path}
          depth={depth}
          onClick={onClick}
          onContextClick={onContextClick}
          hasHierarchy={hasHierarchy}
          allowedNodeTypes={allowedNodeTypes}
          allowedNodes={allowedNodes}
        />
      ))}
    </>
  );
});

function isNodeAllowed(
  allowedNodeTypes?: Set<NodeType>,
  allowedNodes?: Set<string>,
  node?: NodeDataType | null
): { allowed: boolean; message?: string } {
  if (!node) return { allowed: false, message: 'Node is undefined' };

  if (allowedNodes && allowedNodes.size && !allowedNodes.has(node.id))
    return { allowed: false, message: `Node ${node.id} is not allowed` };

  if (!allowedNodeTypes || !allowedNodeTypes.size) return { allowed: true };

  const isAllowed = allowedNodeTypes.has(node.nodeType);
  if (!isAllowed) {
    return { allowed: false, message: `Node type ${node.nodeType} is not allowed` };
  }

  return { allowed: true };
}
