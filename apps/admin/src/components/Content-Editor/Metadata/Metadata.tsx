'use client';

import MetadataRow, { MetadataRowSkeleton } from '@/atoms/MetadataRow/MetadataRow';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetItemMetaDataDocument } from '@/graphql/queries/items.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { useQuery } from '@apollo/client/react';
import { Typography } from '@mui/material';
import styles from './Metadata.module.scss';

const METADATA_MAPPER: Record<NodeType, React.ComponentType> = {
  ITEM: ItemMetadata,
  FOLDER: () => <></>,
  TEMPLATE: () => <></>,
  TEMPLATE_FIELD: () => <></>,
  TEMPLATE_FIELD_GROUP: () => <></>,
};
const NoNodeComponent = () => {
  return <></>;
};
export default function Metadata() {
  const { node, loading, error } = useNodeContext();

  const MetadataComponent = node ? METADATA_MAPPER[node.nodeType] : NoNodeComponent;

  return (
    <section className={styles.metadataSection}>
      {loading ? (
        <>
          <MetadataRowSkeleton />
          <MetadataRowSkeleton />
          <MetadataRowSkeleton />
          <MetadataRowSkeleton />
        </>
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !node ? (
        <div className={styles.plainBg}></div>
      ) : (
        <>
          <Typography variant="h3">Metadata</Typography>
          <MetadataRow label="ID" value={node.id} />
          <MetadataRow label="Path" value={node.path} />
          <MetadataRow label="NodeType" value={node.nodeType} />
          <MetadataComponent />
        </>
      )}
    </section>
  );
}

function ItemMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetItemMetaDataDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'ITEM',
  });

  const item = data?.item;

  if (loading)
    return (
      <>
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
      </>
    );

  if (error) {
    console.warn(`Error fetching Item metadata: ${error.message}`);
    return <></>;
  }
  if (!item) return <></>;
  return (
    <>
      <MetadataRow label="Template" value={item.template.node} />
      <MetadataRow label="Parent" value={item.node.parent} />
      {item.createdAt && <MetadataRow label="Created on" value={new Date(item.createdAt)} />}
      {item.updatedAt && <MetadataRow label="Last updated" value={new Date(item.updatedAt)} />}
    </>
  );
}
