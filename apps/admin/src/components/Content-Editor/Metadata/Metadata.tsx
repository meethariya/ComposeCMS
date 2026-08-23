'use client';

import CircularProgress from '@mui/material/CircularProgress';

import MetadataRow from '@/atoms/MetadataRow/MetadataRow';
import { useNodeContext } from '@/contexts/nodeContext';
import { Typography } from '@mui/material';
import styles from './Metadata.module.scss';

export default function Metadata() {
  const { node, loading, error } = useNodeContext();

  return (
    <section className={styles.metadataSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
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
          {/* <MetadataRow label="Template" value={node.template} />
          <MetadataRow label="Parent" value={node.parent} />
          <MetadataRow
            label="Created on"
            value={node.createdAt ? new Date(node.createdAt) : undefined}
          />
          <MetadataRow
            label="Last updated"
            value={node.updatedAt ? new Date(node.updatedAt) : undefined}
          /> */}
        </>
      )}
    </section>
  );
}
