'use client';

import { useItemContext } from '@/contexts/itemContext';
import {
  GetContentChildrenNodesDocument,
  GetContentNodeDocument,
  GetContentNodeQuery,
  GetItemByIdDocument,
} from '@/graphql/queries/items.generated';
import { ErrorLike } from '@apollo/client';
import { useLazyQuery, useQuery } from '@apollo/client/react';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import { Box, IconButton } from '@mui/material';
import Skeleton from '@mui/material/Skeleton';
import Typography from '@mui/material/Typography';
import { memo, useEffect, useState } from 'react';
import styles from './ContentNode.module.scss';

type Props = {
  path: string;
  node?: GetContentNodeQuery['item'];
  defaultExpanded?: boolean;
  depth?: number;
};

export default function ContentNode(props: Props) {
  const [expanded, setExpanded] = useState(props.defaultExpanded ?? false);
  const [childrenLoaded, setChildrenLoaded] = useState(props.defaultExpanded ?? false);

  const depth = props.depth ?? 0;

  const contextValue = useItemContext();
  const setContextItem = contextValue.setItem;
  const setContextLoading = contextValue.setLoading;
  const setContextError = contextValue.setError;

  const shouldFetchNode = !props.node;
  const { data, loading, error } = useQuery(GetContentNodeDocument, {
    variables: { path: props.path },
    skip: !shouldFetchNode,
  });
  const item = props.node ?? data?.item;

  const [
    loadItemQuery,
    { data: contextItemData, loading: contextItemLoading, error: contextItemError },
  ] = useLazyQuery(GetItemByIdDocument);

  function toggleExpanded() {
    setExpanded((prev) => {
      const next = !prev;

      if (next) {
        setChildrenLoaded(true);
      }

      return next;
    });
  }

  async function loadItem() {
    if (!item) return;

    if (
      (contextItemData && contextItemData.item) ||
      (contextItemError && contextItemError.message)
    ) {
      setContextItem(contextItemData?.item);
      setContextLoading(contextItemLoading);
      setContextError(contextItemError);
      return;
    }

    setContextLoading(true);
    setContextError(undefined);

    try {
      const result = await loadItemQuery({
        variables: {
          id: item.id,
        },
      });

      if (result.error) setContextError(result.error);
      else setContextItem(result.data?.item);
    } catch (error) {
      setContextError(error as ErrorLike);
    } finally {
      setContextLoading(false);
    }
  }

  return (
    <li className={styles.nodeWrapper}>
      <Box className={styles.nodeItem} sx={{ paddingLeft: `${depth * 1.25}rem` }}>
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
        {loading ? (
          <Skeleton variant="text" sx={{ width: '100%' }} />
        ) : !item || error ? (
          <Typography className={styles.nodeName}> Error fetching data</Typography>
        ) : (
          <button className={styles.nodeButton} onClick={loadItem}>
            {item.displayName}
          </button>
        )}
      </Box>

      {item && childrenLoaded && (
        <div hidden={!expanded}>
          <ContentNodeChildren parentId={item.id} depth={depth + 1} />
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
  console.log('CHILDREN RENDER', parentId);

  useEffect(() => {
    console.log('CHILDREN MOUNT', parentId);

    return () => {
      console.log('CHILDREN UNMOUNT', parentId);
    };
  }, [parentId]);

  const { data, loading, error } = useQuery(GetContentChildrenNodesDocument, {
    variables: { id: parentId },
  });

  const children = data?.item?.children;

  if (loading)
    return (
      <Box sx={{ width: '100%', paddingLeft: `${depth * 1.25}rem`, marginTop: '0.5rem' }}>
        <Skeleton variant="text" />
      </Box>
    );

  if (!loading && (!children || error)) return <Typography>Error fetching data</Typography>;

  return (
    <ul className={styles.childrenList}>
      {data?.item?.children.map((child) => (
        <ContentNode key={child.id} node={child} path={child.path} depth={depth} />
      ))}
    </ul>
  );
});
