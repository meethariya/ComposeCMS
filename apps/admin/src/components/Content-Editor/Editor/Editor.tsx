'use client';

import { Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import ItemEditor from '@/atoms/ItemEditor/ItemEditor';
import { useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import styles from './Editor.module.scss';

const EDITOR_MAPPER: Record<NodeType, React.ReactNode> = {
  ITEM: <ItemEditor />,
  FOLDER: <></>,
  TEMPLATE: <></>,
  TEMPLATE_FIELD: <></>,
  TEMPLATE_FIELD_GROUP: <></>,
};

export default function Editor() {
  const { node, loading, error } = useNodeContext();

  return (
    <section className={styles.editorSection}>
      {loading ? (
        <CircularProgress aria-label="Loading…" className={styles.loader} />
      ) : error ? (
        <Typography className={styles.plainBg}>Error fetching item data</Typography>
      ) : !node ? (
        <div className={styles.plainBg}></div>
      ) : (
        EDITOR_MAPPER[node.nodeType]
      )}
    </section>
  );
}
