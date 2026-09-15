'use client';

import { Typography } from '@mui/material';
import CircularProgress from '@mui/material/CircularProgress';

import ItemEditor from '@/atoms/ItemEditor/ItemEditor';
import MediaUploadWidget from '@/atoms/MediaUploadWidget/MediaUploadWidget';
import NodeEditor from '@/atoms/NodeEditor/NodeEditor';
import TemplateEditor from '@/atoms/TemplateEditor/TemplateEditor';
import TemplateFieldEditor from '@/atoms/TemplateFieldEditor/TemplateFieldEditor';
import { useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { CldImage } from 'next-cloudinary';
import styles from './Editor.module.scss';

const EDITOR_MAPPER: Record<NodeType, React.ComponentType> = {
  ITEM: ItemEditor,
  FOLDER: NodeEditor,
  TEMPLATE: TemplateEditor,
  TEMPLATE_FIELD: TemplateFieldEditor,
  TEMPLATE_FIELD_GROUP: NodeEditor,
};

const NoNodeComponent = () => {
  return <div className={styles.plainBg}></div>;
};

export default function Editor() {
  const { node, loading, error } = useNodeContext();

  const EditorComponent = node ? EDITOR_MAPPER[node.nodeType] : NoNodeComponent;

  return (
    <section className={styles.editorSection}>
      <MediaUploadWidget
        onUploaded={(result) => {
          if (!result) return;

          console.log(result);
        }}
      />
      <CldImage
        src="composecms/images/aok02ynl9qayyrlxwyo9"
        alt="img"
        width={500}
        height={500}
        loading="eager"
      />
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
