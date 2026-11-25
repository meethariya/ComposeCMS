'use client';

import ItemEditor from '@/components/Content-Editor/Editor/ItemEditor/ItemEditor';
import LayoutEditor from '@/components/Content-Editor/Editor/LayoutEditor/LayoutEditor';
import MediaEditor from '@/components/Content-Editor/Editor/MediaEditor/MediaEditor';
import NodeEditor from '@/components/Content-Editor/Editor/NodeEditor/NodeEditor';
import PlaceholderEditor from '@/components/Content-Editor/Editor/PlaceholderEditor/PlaceholderEditor';
import RenderingEditor from '@/components/Content-Editor/Editor/RenderingEditor.tsx/RenderingEditor';
import SiteEditor from '@/components/Content-Editor/Editor/SiteEditor/SiteEditor';
import TemplateEditor from '@/components/Content-Editor/Editor/TemplateEditor/TemplateEditor';
import TemplateFieldEditor from '@/components/Content-Editor/Editor/TemplateFieldEditor/TemplateFieldEditor';
import {
  ItemMetadata,
  LayoutMetadata,
  MediaMetadata,
  NoNodeMetadata,
  PlaceholderMetadata,
  RenderingMetadata,
  SiteMetadata,
  TemplateFieldMetadata,
  TemplateMetadata,
} from '@/components/Content-Editor/Metadata/MetadataComponents';
import { NodeDataType } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import AddBoxIcon from '@mui/icons-material/AddBox';
import AppsIcon from '@mui/icons-material/Apps';
import ArticleIcon from '@mui/icons-material/Article';
import FolderIcon from '@mui/icons-material/Folder';
import PermMediaIcon from '@mui/icons-material/PermMedia';
import RoundedCornerIcon from '@mui/icons-material/RoundedCorner';
import TextFieldsIcon from '@mui/icons-material/TextFields';
import ViewAgendaIcon from '@mui/icons-material/ViewAgenda';
import ViewComfyIcon from '@mui/icons-material/ViewComfy';
import WebIcon from '@mui/icons-material/Web';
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
    children: ['FOLDER', 'TEMPLATE', 'ITEM', 'MEDIA', 'RENDERING', 'PLACEHOLDER', 'LAYOUT', 'SITE'],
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
  PLACEHOLDER: {
    label: 'Placeholder',
    Icon: RoundedCornerIcon,
    children: [],
    Editor: PlaceholderEditor,
    Metadata: PlaceholderMetadata,
  },
  LAYOUT: {
    label: 'Layout',
    Icon: ViewComfyIcon,
    children: [],
    Editor: LayoutEditor,
    Metadata: LayoutMetadata,
  },
  SITE: {
    label: 'Site',
    Icon: WebIcon,
    children: ['FOLDER'],
    Editor: SiteEditor,
    Metadata: SiteMetadata,
  },
};

export function getNodeTypeConfig(nodeType: NodeType): NodeTypeConfig {
  return NODE_TYPE_CONFIG[nodeType];
}

export function getNodeTypeLabel(nodeType: NodeType): string {
  return getNodeTypeConfig(nodeType).label;
}

export function getAllowedCreateOptions(node: NodeDataType): NodeType[] {
  const defaultRootPath = process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root';
  const allowedChildren = getNodeTypeConfig(node.nodeType).children;

  const rootByType: Partial<Record<NodeType, string>> = {
    TEMPLATE: '/templates',
    MEDIA: '/media',
    RENDERING: '/layout/renderings',
    PLACEHOLDER: '/layout/placeholders',
    LAYOUT: '/layout/layouts',
    SITE: '/content/collection',
  };

  return allowedChildren.filter((childType) => {
    const rootPath = rootByType[childType];
    if (!rootPath) return true;
    if (childType === 'MEDIA') {
      let matched = node.path.startsWith(`${defaultRootPath}${rootPath}`);
      if (!matched) {
        matched = node.path.endsWith(`${rootPath}`);
      }
      return matched;
    }
    return node.path.startsWith(`${defaultRootPath}${rootPath}`);
  });
}
