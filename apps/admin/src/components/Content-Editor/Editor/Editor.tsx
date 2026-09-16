'use client';

import { Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import ItemEditor from '@/atoms/ItemEditor/ItemEditor';
import MediaEditor from '@/atoms/MediaEditor/MediaEditor';
import NodeEditor from '@/atoms/NodeEditor/NodeEditor';
import TemplateEditor from '@/atoms/TemplateEditor/TemplateEditor';
import TemplateFieldEditor from '@/atoms/TemplateFieldEditor/TemplateFieldEditor';
import { useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import styles from './Editor.module.scss';

const EDITOR_MAPPER: Record<NodeType, React.ComponentType> = {
  ITEM: ItemEditor,
  FOLDER: NodeEditor,
  TEMPLATE: TemplateEditor,
  TEMPLATE_FIELD: TemplateFieldEditor,
  TEMPLATE_FIELD_GROUP: NodeEditor,
  MEDIA: MediaEditor,
};

const NoNodeComponent = () => {
  return <div className={styles.plainBg}></div>;
};

export default function Editor() {
  const { node, loading, error } = useNodeContext();

  const EditorComponent = node ? EDITOR_MAPPER[node.nodeType] : NoNodeComponent;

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
