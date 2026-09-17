'use client';

import MetadataRow, { MetadataRowSkeleton } from '@/atoms/MetadataRow/MetadataRow';
import { NoNodeMetadata } from '@/components/Content-Editor/Metadata/MetadataComponents';
import { useNodeContext } from '@/contexts/nodeContext';
import { getNodeTypeConfig } from '@/utils/nodeTypeConfig';
import { Typography } from '@mui/material';
import styles from './Metadata.module.scss';

export default function Metadata() {
  const { node, loading, error } = useNodeContext();

  const MetadataComponent = node ? getNodeTypeConfig(node.nodeType).Metadata : NoNodeMetadata;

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
