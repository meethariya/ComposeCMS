'use client';

import { Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import { useNodeContext } from '@/contexts/nodeContext';
import { getNodeTypeConfig } from '@/utils/nodeTypeConfig';
import styles from './Editor.module.scss';

const NoNodeComponent = () => {
  return <div className={styles.plainBg}></div>;
};

export default function Editor() {
  const { node, loading, error } = useNodeContext();

  const EditorComponent = node ? getNodeTypeConfig(node.nodeType).Editor : NoNodeComponent;

  return (
    <section className={styles.editorSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !node ? (
        <NoNodeComponent />
      ) : (
        <EditorComponent key={node.id} />
      )}
    </section>
  );
}
