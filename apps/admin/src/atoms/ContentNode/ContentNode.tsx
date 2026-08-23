'use client';

import { useNodeContext } from '@/contexts/nodeContext';
import {
  GetNodeChildrenDocument,
  GetNodeDocument,
  NodePropertiesFragment,
} from '@/graphql/queries/nodes.generated';
import { useQuery } from '@apollo/client/react';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import { Box, IconButton } from '@mui/material';
import Skeleton from '@mui/material/Skeleton';
import Typography from '@mui/material/Typography';
import { memo, useState } from 'react';
import styles from './ContentNode.module.scss';

type Props = {
  path?: string;
  node?: NodePropertiesFragment;
  defaultExpanded?: boolean;
  depth?: number;
};

export default function ContentNode(props: Props) {
  const [expanded, setExpanded] = useState(props.defaultExpanded ?? false);
  const [childrenLoaded, setChildrenLoaded] = useState(props.defaultExpanded ?? false);

  const nodeContext = useNodeContext();

  const depth = props.depth ?? 0;

  const shouldFetchNode = !props.node;
  const { data, loading, error } = useQuery(GetNodeDocument, {
    variables: { path: props.path ?? '/root' },
    skip: !shouldFetchNode,
  });
  const node = props.node ?? data?.node;

  function toggleExpanded() {
    setExpanded((prev) => {
      const next = !prev;

      if (next) {
        setChildrenLoaded(true);
      }

      return next;
    });
  }

  function loadData() {
    if (!node) return;

    if (nodeContext.node && nodeContext.node.id === node.id) return;

    nodeContext.setNode(node);
  }

  return (
    <li className={styles.nodeWrapper}>
      <Box className={styles.nodeItem} sx={{ paddingLeft: `${depth * 1.25}rem` }}>
        {node && node.hasChildren && (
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
          <button className={styles.nodeButton} onClick={loadData}>
            {node.displayName}
          </button>
        )}
      </Box>

      {node && childrenLoaded && (
        <div hidden={!expanded}>
          <ContentNodeChildren parentId={node.id} depth={depth + 1} />
        </div>
      )}
    </li>
  );
}

const ContentNodeChildren = memo(function ContentNodeChildren({
  parentId,
  depth,
}: {
  parentId: string;
  depth: number;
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
    <ul className={styles.childrenList}>
      {data?.node?.children.map((child) => (
        <ContentNode key={child.id} node={child} path={child.path} depth={depth} />
      ))}
    </ul>
  );
});
