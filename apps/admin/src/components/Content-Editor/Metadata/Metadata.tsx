'use client';

import MetadataRow, { MetadataRowSkeleton } from '@/atoms/MetadataRow/MetadataRow';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetItemMetaDataDocument } from '@/graphql/queries/items.generated';
import { GetMediaMetaDataDocument } from '@/graphql/queries/media.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import {
  GetTemplateFieldMetaDataDocument,
  GetTemplateMetaDataDocument,
} from '@/graphql/queries/templates.generated';
import { showWarning } from '@/utils/snackbar';
import { useQuery } from '@apollo/client/react';
import { Typography } from '@mui/material';
import styles from './Metadata.module.scss';

const NoNodeComponent = () => {
  return <></>;
};

const METADATA_MAPPER: Record<NodeType, React.ComponentType> = {
  ITEM: ItemMetadata,
  FOLDER: NoNodeComponent,
  TEMPLATE: TemplateMetadata,
  TEMPLATE_FIELD: TemplateFieldMetadata,
  TEMPLATE_FIELD_GROUP: NoNodeComponent,
  MEDIA: MediaMetadata,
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
    showWarning(error);
    return <Typography>{`Error fetching Item metadata: ${error.message}`}</Typography>;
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

function TemplateMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateMetaDataDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'TEMPLATE',
  });

  const template = data?.template;

  if (loading)
    return (
      <>
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
      </>
    );

  if (error) {
    showWarning(error);
    return <Typography>{`Error fetching Template metadata: ${error.message}`}</Typography>;
  }

  if (!template) return <></>;

  return (
    <>
      <MetadataRow label="Parent" value={template.node.parent} />
      <MetadataRow label="Created on" value={new Date(template.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(template.updatedAt)} />
    </>
  );
}

function TemplateFieldMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateFieldMetaDataDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'TEMPLATE_FIELD',
  });

  const templateField = data?.templateField;

  if (loading)
    return (
      <>
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
      </>
    );

  if (error) {
    showWarning(error);
    return <Typography>{`Error fetching Template Field metadata: ${error.message}`}</Typography>;
  }

  if (!templateField) return <></>;

  return (
    <>
      <MetadataRow label="Parent group" value={templateField.node.parent} />
      <MetadataRow label="Template" value={templateField.node.parent?.parent} />
      <MetadataRow label="Created on" value={new Date(templateField.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(templateField.updatedAt)} />
    </>
  );
}

function MediaMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetMediaMetaDataDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'MEDIA',
  });

  const media = data?.media;

  if (loading)
    return (
      <>
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
      </>
    );

  if (error) {
    showWarning(error);
    return <Typography>{`Error fetching Media metadata: ${error.message}`}</Typography>;
  }

  if (!media) return <></>;

  return (
    <>
      <MetadataRow label="Parent" value={media.node.parent} />
      <MetadataRow label="Created on" value={new Date(media.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(media.updatedAt)} />
    </>
  );
}
