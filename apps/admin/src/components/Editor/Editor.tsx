'use client';

import CircularProgress from '@mui/material/CircularProgress';

import { useItemContext } from '@/contexts/itemContext';
import { Typography } from '@mui/material';
import styles from './Editor.module.scss';

export default function Editor() {
  const { item, loading, error } = useItemContext();

  return (
    <section className={styles.editorSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !item ? (
        <div className={styles.plainBg}></div>
      ) : (
        <code>{JSON.stringify(item, undefined, 4)}</code>
      )}
    </section>
  );
}
