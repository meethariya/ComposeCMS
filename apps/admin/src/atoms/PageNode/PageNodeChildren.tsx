'use client';

import { GetNodeChildrenDocument } from '@/graphql/queries/nodes.generated';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Skeleton from '@mui/material/Skeleton';
import Typography from '@mui/material/Typography';
import { memo } from 'react';
import { PageClickEvent, PageContextClickEvent, PageNode } from './PageNode';

export const PageNodeChildren = memo(function ContentNodeChildren({
  parentId,
  depth,
  onClick,
  onContextClick,
  hasHierarchy,
}: {
  parentId: string;
  depth: number;
  onClick: PageClickEvent;
  onContextClick?: PageContextClickEvent;
  hasHierarchy: boolean;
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
        <PageNode
          key={child.id}
          node={child}
          path={child.path}
          depth={depth}
          onClick={onClick}
          onContextClick={onContextClick}
          hasHierarchy={hasHierarchy}
        />
      ))}
    </>
  );
});
