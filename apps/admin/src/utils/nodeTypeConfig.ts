'use client';

import ItemEditor from '@/atoms/ItemEditor/ItemEditor';
import MediaEditor from '@/atoms/MediaEditor/MediaEditor';
import NodeEditor from '@/atoms/NodeEditor/NodeEditor';
import RenderingEditor from '@/atoms/RenderingEditor.tsx/RenderingEditor';
import TemplateEditor from '@/atoms/TemplateEditor/TemplateEditor';
import TemplateFieldEditor from '@/atoms/TemplateFieldEditor/TemplateFieldEditor';
import {
  ItemMetadata,
  MediaMetadata,
  NoNodeMetadata,
  RenderingMetadata,
  TemplateFieldMetadata,
  TemplateMetadata,
} from '@/components/Content-Editor/Metadata/MetadataComponents';
import { NodeType } from '@/graphql/queries/nodes.generated';
import AddBoxIcon from '@mui/icons-material/AddBox';
import AppsIcon from '@mui/icons-material/Apps';
import ArticleIcon from '@mui/icons-material/Article';
import FolderIcon from '@mui/icons-material/Folder';
import PermMediaIcon from '@mui/icons-material/PermMedia';
import TextFieldsIcon from '@mui/icons-material/TextFields';
import ViewAgendaIcon from '@mui/icons-material/ViewAgenda';
import { OverridableComponent } from '@mui/material/OverridableComponent';
import { SvgIconTypeMap } from '@mui/material/SvgIcon';
import type { ComponentType } from 'react';

type NodeIcon = OverridableComponent<SvgIconTypeMap>;

type NodeTypeConfig = {
  label: string;
  Icon: NodeIcon;
  children: NodeType[];
  Editor: ComponentType;
  Metadata: ComponentType;
};

export const NODE_TYPE_CONFIG: Record<NodeType, NodeTypeConfig> = {
  FOLDER: {
    label: 'Folder',
    Icon: FolderIcon,
    children: ['FOLDER', 'TEMPLATE', 'ITEM', 'MEDIA', 'RENDERING'],
    Editor: NodeEditor,
    Metadata: NoNodeMetadata,
  },
  ITEM: {
    label: 'Item',
    Icon: AddBoxIcon,
    children: ['FOLDER', 'ITEM'],
    Editor: ItemEditor,
    Metadata: ItemMetadata,
  },
  TEMPLATE: {
    label: 'Template',
    Icon: ArticleIcon,
    children: ['TEMPLATE_FIELD_GROUP'],
    Editor: TemplateEditor,
    Metadata: TemplateMetadata,
  },
  TEMPLATE_FIELD: {
    label: 'Field',
    Icon: TextFieldsIcon,
    children: [],
    Editor: TemplateFieldEditor,
    Metadata: TemplateFieldMetadata,
  },
  TEMPLATE_FIELD_GROUP: {
    label: 'Field Group',
    Icon: ViewAgendaIcon,
    children: ['TEMPLATE_FIELD'],
    Editor: NodeEditor,
    Metadata: NoNodeMetadata,
  },
  MEDIA: {
    label: 'Media',
    Icon: PermMediaIcon,
    children: [],
    Editor: MediaEditor,
    Metadata: MediaMetadata,
  },
  RENDERING: {
    label: 'Rendering',
    Icon: AppsIcon,
    children: [],
    Editor: RenderingEditor,
    Metadata: RenderingMetadata,
  },
};

export function getNodeTypeConfig(nodeType: NodeType): NodeTypeConfig {
  return NODE_TYPE_CONFIG[nodeType];
}

export function getNodeTypeLabel(nodeType: NodeType): string {
  return getNodeTypeConfig(nodeType).label;
}

export function getAllowedCreateOptions(nodeType: NodeType): NodeType[] {
  return getNodeTypeConfig(nodeType).children;
}
