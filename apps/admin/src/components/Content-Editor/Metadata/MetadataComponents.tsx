'use client';

import MetadataRow, { MetadataRowSkeleton } from '@/atoms/MetadataRow/MetadataRow';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetItemMetaDataDocument } from '@/graphql/queries/items.generated';
import { GetLayoutMetaDataDocument } from '@/graphql/queries/layout.generated';
import { GetMediaMetaDataDocument } from '@/graphql/queries/media.generated';
import { GetPlaceholderMetaDataDocument } from '@/graphql/queries/placeholder.generated';
import { GetRenderingMetaDataDocument } from '@/graphql/queries/renderings.generated';
import { GetSiteMetaDataDocument } from '@/graphql/queries/site.generated';
import {
  GetTemplateFieldMetaDataDocument,
  GetTemplateMetaDataDocument,
} from '@/graphql/queries/templates.generated';
import { showWarning } from '@/utils/snackbar';
import { useQuery } from '@apollo/client/react';
import { Typography } from '@mui/material';

export function NoNodeMetadata() {
  return <></>;
}

export function ItemMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetItemMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'ITEM',
  });
  const item = data?.item;

  if (loading)
    return (
      <>
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
        <MetadataRowSkeleton />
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
      <MetadataRow label="Layout" value={item.layout?.node} />
      {item.createdAt && <MetadataRow label="Created on" value={new Date(item.createdAt)} />}
      {item.updatedAt && <MetadataRow label="Last updated" value={new Date(item.updatedAt)} />}
      <MetadataRow
        label="Published at"
        value={item.publishedAt ? new Date(item.publishedAt) : 'Unpublished'}
      />
    </>
  );
}

export function TemplateMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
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

export function TemplateFieldMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateFieldMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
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

export function MediaMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetMediaMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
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

export function RenderingMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetRenderingMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'RENDERING',
  });
  const rendering = data?.rendering;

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
    return <Typography>{`Error fetching Rendering metadata: ${error.message}`}</Typography>;
  }
  if (!rendering) return <></>;

  return (
    <>
      <MetadataRow label="Parent" value={rendering.node.parent} />
      <MetadataRow label="Created on" value={new Date(rendering.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(rendering.updatedAt)} />
    </>
  );
}

export function LayoutMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetLayoutMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'LAYOUT',
  });
  const layout = data?.layout;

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
    return <Typography>{`Error fetching Layout metadata: ${error.message}`}</Typography>;
  }
  if (!layout) return <></>;

  return (
    <>
      <MetadataRow label="Parent" value={layout.node.parent} />
      <MetadataRow label="Created on" value={new Date(layout.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(layout.updatedAt)} />
    </>
  );
}

export function PlaceholderMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetPlaceholderMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'PLACEHOLDER',
  });
  const placeholder = data?.placeholder;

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
    return <Typography>{`Error fetching Placeholder metadata: ${error.message}`}</Typography>;
  }
  if (!placeholder) return <></>;

  return (
    <>
      <MetadataRow label="Parent" value={placeholder.node.parent} />
      <MetadataRow label="Created on" value={new Date(placeholder.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(placeholder.updatedAt)} />
    </>
  );
}

export function SiteMetadata() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetSiteMetaDataDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'SITE',
  });
  const site = data?.site;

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
    return <Typography>{`Error fetching Layout metadata: ${error.message}`}</Typography>;
  }
  if (!site) return <></>;

  return (
    <>
      <MetadataRow label="Parent" value={site.node.parent} />
      <MetadataRow label="Created on" value={new Date(site.createdAt)} />
      <MetadataRow label="Last updated" value={new Date(site.updatedAt)} />
    </>
  );
}
