'use client';

import CircularProgress from '@mui/material/CircularProgress';

import MetadataRow from '@/atoms/MetadataRow/MetadataRow';
import { useItemContext } from '@/contexts/itemContext';
import { Typography } from '@mui/material';
import styles from './Metadata.module.scss';

export default function Metadata() {
  const { item, loading, error } = useItemContext();

  return (
    <section className={styles.metadataSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !item ? (
        <div className={styles.plainBg}></div>
      ) : (
        <>
          <Typography variant="h3">Metadata</Typography>
          <MetadataRow label="ID" value={item.id} />
          <MetadataRow label="Path" value={item.path} />
          <MetadataRow label="Template" value={item.template} />
          <MetadataRow label="Parent" value={item.parent} />
          <MetadataRow
            label="Created on"
            value={item.createdAt ? new Date(item.createdAt) : undefined}
          />
          <MetadataRow
            label="Last updated"
            value={item.updatedAt ? new Date(item.updatedAt) : undefined}
          />
        </>
      )}
    </section>
  );
}
