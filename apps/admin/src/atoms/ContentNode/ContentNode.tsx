'use client';

import { useItemContext } from '@/contexts/itemContext';
import {
  GetContentChildrenNodesDocument,
  GetContentNodeDocument,
  GetContentNodeQuery,
  GetItemByIdDocument,
} from '@/graphql/queries/items.generated';
import { useLazyQuery, useQuery } from '@apollo/client/react';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import KeyboardArrowDownIcon from '@mui/icons-material/KeyboardArrowDown';
import Pending from '@mui/icons-material/Pending';
import Skeleton from '@mui/material/Skeleton';
import Typography from '@mui/material/Typography';
import { Dispatch, SetStateAction, useEffect, useState } from 'react';
import styles from './ContentNode.module.scss';

type Props = {
  path: string;
  node?: GetContentNodeQuery['item'];
  defaultExpanded?: boolean;
  depth?: number;
};

export default function ContentNode(props: Props) {
  const [expanded, setExpanded] = useState(props.defaultExpanded ?? false);
  const [childLoading, setChildLoading] = useState(false);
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

  const [loadItemQuery, { data: itemQueryData, loading: itemLoading, error: itemError }] =
    useLazyQuery(GetItemByIdDocument);

  useEffect(() => {
    setContextItem(itemQueryData?.item);
  }, [itemQueryData, setContextItem]);

  useEffect(() => {
    setContextLoading(itemLoading);
  }, [setContextLoading, itemLoading]);

  useEffect(() => {
    setContextError(itemError);
  }, [setContextError, itemError]);

  function loadItem() {
    if (!item) return;

    loadItemQuery({
      variables: {
        id: item.id,
      },
    });
  }

  return (
    <li className={styles.nodeWrapper}>
      <div className={styles.nodeItem} style={{ paddingLeft: `${depth * 1.25}rem` }}>
        {loading ? (
          <Pending />
        ) : expanded ? (
          childLoading ? (
            <Pending />
          ) : (
            <KeyboardArrowDownIcon
              onClick={() => setExpanded(!expanded)}
              className={styles.nodePointer}
              role="button"
            />
          )
        ) : (
          <ChevronRightIcon
            onClick={() => setExpanded(!expanded)}
            className={styles.nodePointer}
            role="button"
          />
        )}

        {loading ? (
          <Skeleton variant="text" sx={{ width: '100%' }} />
        ) : !item || error ? (
          <Typography className={styles.nodeName}> Error fetching data</Typography>
        ) : (
          <button className={styles.nodeButton} onClick={loadItem}>
            {item.displayName}
          </button>
        )}
      </div>

      {item && expanded && (
        <ContentNodeChildren parentId={item.id} setLoader={setChildLoading} depth={depth + 1} />
      )}
    </li>
  );
}

function ContentNodeChildren({
  parentId,
  setLoader,
  depth,
}: {
  parentId: string;
  setLoader: Dispatch<SetStateAction<boolean>>;
  depth: number;
}) {
  const { data, loading, error } = useQuery(GetContentChildrenNodesDocument, {
    variables: { id: parentId },
  });

  useEffect(() => {
    setLoader(loading);
  }, [setLoader, loading]);

  const children = data?.item?.children;

  if (!loading && (!children || error)) return <Typography>Error fetching data</Typography>;

  return (
    <ul className={styles.childrenList}>
      {data?.item?.children.map((child) => (
        <ContentNode key={child.id} node={child} path={child.path} depth={depth} />
      ))}
    </ul>
  );
}
