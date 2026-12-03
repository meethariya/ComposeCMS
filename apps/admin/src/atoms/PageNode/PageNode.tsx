'use client';

import { NodeDataType } from '@/contexts/nodeContext';
import { GetNodeDocument } from '@/graphql/queries/nodes.generated';
import { useQuery } from '@apollo/client/react';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import Box from '@mui/material/Box';
import IconButton from '@mui/material/IconButton';
import Skeleton from '@mui/material/Skeleton';
import Typography from '@mui/material/Typography';
import { JSX, MouseEvent, useState } from 'react';
import { PageNodeChildren } from './PageNodeChildren';

export type PageClickEvent = (page: NodeDataType, event: MouseEvent<HTMLButtonElement>) => void;
export type PageContextClickEvent = (
  page: NodeDataType,
  event: MouseEvent<HTMLButtonElement>
) => void;

type Props = {
  onClick: PageClickEvent;
  onContextClick?: PageContextClickEvent;
  path?: string;
  node?: NodeDataType;
  defaultExpanded?: boolean;
  depth?: number;
  hasHierarchy?: boolean;
};

export function PageNode(props: Props): JSX.Element {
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

  function toggleExpanded() {
    setExpanded((prev) => {
      const next = !prev;

      if (next) setChildrenLoaded(true);

      return next;
    });
  }

  if (!props.node && !props.path) return <></>;

  if (node?.displayName.toLowerCase() === 'data') return <></>;

  return (
    <li>
      <Box sx={{ paddingLeft: `${depth * 1.25}rem` }}>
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
          <Typography>Error fetching data</Typography>
        ) : (
          <button
            onClick={(e) => props.onClick(node, e)}
            aria-haspopup={!!props.onContextClick ? 'menu' : 'false'}
            onContextMenu={(e) =>
              props.onContextClick ? props.onContextClick(node, e) : undefined
            }
            title={node.path}
          >
            {node.displayName}
          </button>
        )}
      </Box>

      {node && childrenLoaded && (
        <ul hidden={!expanded}>
          <PageNodeChildren
            parentId={node.id}
            depth={depth + 1}
            onClick={props.onClick}
            hasHierarchy={props.hasHierarchy ?? false}
            onContextClick={props.onContextClick}
          />
        </ul>
      )}
    </li>
  );
}
