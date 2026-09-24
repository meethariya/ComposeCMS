/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> = T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
export type CreateMediaInput = {
  assetId: string;
  node: CreateNodeInput;
  publicId: string;
  secureUrl: string;
  version: number;
};

export type CreateNodeInput = {
  description?: string | null | undefined;
  displayName?: string | null | undefined;
  name: string;
  nodeType?: NodeType | null | undefined;
  parentId?: string | null | undefined;
  sortOrder?: number | null | undefined;
};

export type ItemInput = {
  node: CreateNodeInput;
  templateId: string;
};

export type NodeType =
  | 'FOLDER'
  | 'ITEM'
  | 'LAYOUT'
  | 'MEDIA'
  | 'PLACEHOLDER'
  | 'RENDERING'
  | 'TEMPLATE'
  | 'TEMPLATE_FIELD'
  | 'TEMPLATE_FIELD_GROUP';

export type StorageType =
  | 'BOOLEAN'
  | 'DATETIME'
  | 'FLOAT'
  | 'INTEGER'
  | 'JSON'
  | 'STRING'
  | 'UUID';

export type TemplateDesignerFieldInput = {
  fieldTypeId: string;
  id?: string | null | undefined;
  isShared: boolean;
  isUnversioned: boolean;
  name: string;
  source?: string | null | undefined;
};

export type TemplateDesignerGroupInput = {
  fields: Array<TemplateDesignerFieldInput>;
  id?: string | null | undefined;
  name: string;
};

export type TemplateDesignerInput = {
  groups: Array<TemplateDesignerGroupInput>;
  templateId: string;
};

export type UpdateItemFieldInput = {
  templateFieldId: string;
  value?: JSON | null | undefined;
};

export type UpdateItemInput = {
  fields?: Array<UpdateItemFieldInput> | null | undefined;
  node?: UpdateNodeInput | null | undefined;
};

export type UpdateLayoutInput = {
  node?: UpdateNodeInput | null | undefined;
  placeholderIds?: Array<string> | null | undefined;
};

export type UpdateMediaInput = {
  assetId?: string | null | undefined;
  id: string;
  node?: UpdateNodeInput | null | undefined;
  publicId?: string | null | undefined;
  secureUrl?: string | null | undefined;
  version?: number | null | undefined;
};

export type UpdateNodeInput = {
  description?: string | null | undefined;
  displayName?: string | null | undefined;
  name?: string | null | undefined;
  sortOrder?: number | null | undefined;
};

export type UpdatePlaceholderInput = {
  allowedRenderingIds?: Array<string> | null | undefined;
  key?: string | null | undefined;
  node?: UpdateNodeInput | null | undefined;
};

export type UpdateRenderingInput = {
  componentName?: string | null | undefined;
  datasourceTemplateId?: string | null | undefined;
  node?: UpdateNodeInput | null | undefined;
  parametersTemplateId?: string | null | undefined;
  placeholderIds?: Array<string> | null | undefined;
};

export type UpdateTemplateFieldInput = {
  defaultValue?: JSON | null | undefined;
  fieldTypeId?: string | null | undefined;
  id?: string | null | undefined;
  isRequired?: boolean | null | undefined;
  isShared?: boolean | null | undefined;
  isUnversioned?: boolean | null | undefined;
  maxLength?: number | null | undefined;
  maxValue?: number | null | undefined;
  minLength?: number | null | undefined;
  minValue?: number | null | undefined;
  node?: UpdateNodeInput | null | undefined;
  regex?: string | null | undefined;
  source?: string | null | undefined;
};

export type UpdateTemplateInput = {
  baseTemplates?: Array<string> | null | undefined;
  layoutId?: string | null | undefined;
  node?: UpdateNodeInput | null | undefined;
};

export type UpdateItemMutationVariables = Exact<{
  itemNodeId: string;
  input: UpdateItemInput;
}>;


export type UpdateItemMutation = { updateItem: { __typename: 'Item', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, nodeType: NodeType, hasChildren: boolean, parentId: string | null, parent: { __typename: 'Node', id: string, displayName: string } | null }, template: { __typename: 'Template', id: string, node: { __typename: 'Node', displayName: string } }, groups: Array<{ __typename: 'ItemFieldGroup', node: { __typename: 'Node', id: string, name: string, displayName: string }, fields: Array<{ __typename: 'ItemField', id: string | null, value: JSON | null, updatedAt: string | null, templateField: { __typename: 'TemplateField', id: string, source: string | null, defaultValue: JSON | null, isShared: boolean, isUnversioned: boolean, isRequired: boolean, regex: string | null, minLength: number | null, maxLength: number | null, minValue: number | null, maxValue: number | null, node: { __typename: 'Node', name: string, displayName: string, description: string | null, sortOrder: number }, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } } }> }> } | null };

export type CreateItemMutationVariables = Exact<{
  input: ItemInput;
}>;


export type CreateItemMutation = { createItem: { __typename: 'Item', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null } } };

export type UpdateLayoutMutationVariables = Exact<{
  nodeId: string;
  input: UpdateLayoutInput;
}>;


export type UpdateLayoutMutation = { updateLayout: { __typename: 'Layout', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, nodeType: NodeType, hasChildren: boolean, parentId: string | null }, placeholders: Array<{ __typename: 'Placeholder', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } }> } | null };

export type CreateMediaUploadSignatureMutationVariables = Exact<{ [key: string]: never; }>;


export type CreateMediaUploadSignatureMutation = { createMediaUploadSignature: { __typename: 'UploadSignature', timestamp: number, signature: string, apiKey: string, cloudName: string, folder: string } };

export type UpdateMediaUploadSignatureMutationVariables = Exact<{
  id?: string | null | undefined;
  nodeId?: string | null | undefined;
}>;


export type UpdateMediaUploadSignatureMutation = { updateMediaUploadSignature: { __typename: 'UploadSignature', timestamp: number, signature: string, apiKey: string, cloudName: string } };

export type CreateMediaMutationVariables = Exact<{
  input: CreateMediaInput;
}>;


export type CreateMediaMutation = { createMedia: { __typename: 'Media', id: string, assetId: string, publicId: string, secureUrl: string, version: number, node: { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null } } };

export type UpdateMediaMutationVariables = Exact<{
  input: UpdateMediaInput;
}>;


export type UpdateMediaMutation = { updateMedia: { __typename: 'Media', id: string, assetId: string, publicId: string, secureUrl: string, version: number, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, nodeType: NodeType, hasChildren: boolean, parentId: string | null } } };

export type UpdateNodeMutationVariables = Exact<{
  id: string;
  input: UpdateNodeInput;
}>;


export type UpdateNodeMutation = { updateNode: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number, path: string } | null };

export type CopyNodeMutationVariables = Exact<{
  nodeId: string;
  parentId: string;
}>;


export type CopyNodeMutation = { copyNode: { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null } };

export type MoveNodeMutationVariables = Exact<{
  nodeId: string;
  parentId: string;
}>;


export type MoveNodeMutation = { moveNode: { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null } };

export type DeleteNodeMutationVariables = Exact<{
  id: string;
}>;


export type DeleteNodeMutation = { deleteNode: boolean };

export type CreateNodeMutationVariables = Exact<{
  input: CreateNodeInput;
}>;


export type CreateNodeMutation = { createNode: { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null } };

export type UpdatePlaceholderMutationVariables = Exact<{
  nodeId: string;
  input: UpdatePlaceholderInput;
}>;


export type UpdatePlaceholderMutation = { updatePlaceholder: { __typename: 'Placeholder', id: string, key: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, nodeType: NodeType, hasChildren: boolean, parentId: string | null }, allowedRenderings: Array<{ __typename: 'Rendering', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } }> } | null };

export type UpdateRenderingMutationVariables = Exact<{
  nodeId: string;
  input: UpdateRenderingInput;
}>;


export type UpdateRenderingMutation = { updateRendering: { __typename: 'Rendering', id: string, componentName: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, nodeType: NodeType, hasChildren: boolean, parentId: string | null }, datasourceTemplate: { __typename: 'Template', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } } | null, parametersTemplate: { __typename: 'Template', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } } | null, placeholders: Array<{ __typename: 'Placeholder', id: string, node: { __typename: 'Node', id: string, displayName: string } }> } | null };

export type ExtendedNodePropertiesFragment = { __typename: 'Node', name: string, description: string | null, sortOrder: number, id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null };

export type UpdateTemplateMutationVariables = Exact<{
  id: string;
  input: UpdateTemplateInput;
}>;


export type UpdateTemplateMutation = { updateTemplate: { __typename: 'Template', id: string, node: { __typename: 'Node', name: string, description: string | null, sortOrder: number, id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null }, layout: { __typename: 'Layout', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string } } | null, baseTemplates: Array<{ __typename: 'Template', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string } }> } | null };

export type TemplateDesignerMutationVariables = Exact<{
  input: TemplateDesignerInput;
}>;


export type TemplateDesignerMutation = { templateDesigner: { __typename: 'Template', id: string, groups: Array<{ __typename: 'TemplateFieldGroup', node: { __typename: 'Node', id: string, name: string, displayName: string }, fields: Array<{ __typename: 'TemplateField', id: string, source: string | null, isShared: boolean, isUnversioned: boolean, node: { __typename: 'Node', id: string, name: string, displayName: string }, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } }> }> } };

export type UpdateTemplateFieldMutationVariables = Exact<{
  input: UpdateTemplateFieldInput;
}>;


export type UpdateTemplateFieldMutation = { updateTemplateField: { __typename: 'TemplateField', id: string, source: string | null, defaultValue: JSON | null, isShared: boolean, isUnversioned: boolean, isRequired: boolean, regex: string | null, minLength: number | null, maxLength: number | null, minValue: number | null, maxValue: number | null, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number, path: string }, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } } | null };

export type GetFieldTypesQueryVariables = Exact<{ [key: string]: never; }>;


export type GetFieldTypesQuery = { fieldTypes: Array<{ __typename: 'FieldType', id: string, name: string, displayName: string, storageType: StorageType }> };

export type GetItemByIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetItemByIdQuery = { item: { __typename: 'Item', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number }, groups: Array<{ __typename: 'ItemFieldGroup', node: { __typename: 'Node', id: string, name: string, displayName: string }, fields: Array<{ __typename: 'ItemField', id: string | null, value: JSON | null, updatedAt: string | null, templateField: { __typename: 'TemplateField', id: string, source: string | null, defaultValue: JSON | null, isShared: boolean, isUnversioned: boolean, isRequired: boolean, regex: string | null, minLength: number | null, maxLength: number | null, minValue: number | null, maxValue: number | null, node: { __typename: 'Node', name: string, displayName: string, description: string | null }, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } } }> }> } | null };

export type GetItemMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetItemMetaDataQuery = { item: { __typename: 'Item', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null }, template: { __typename: 'Template', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } }, layout: { __typename: 'Layout', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } } | null } | null };

export type GetLayoutByNodeIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetLayoutByNodeIdQuery = { layout: { __typename: 'Layout', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number }, placeholders: Array<{ __typename: 'Placeholder', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } }> } | null };

export type GetLayoutMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetLayoutMetaDataQuery = { layout: { __typename: 'Layout', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } } | null };

export type GetMediaQueryVariables = Exact<{
  nodeId?: string | null | undefined;
  id?: string | null | undefined;
}>;


export type GetMediaQuery = { media: { __typename: 'Media', id: string, publicId: string, secureUrl: string, version: number } | null };

export type GetMediaByNodeIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetMediaByNodeIdQuery = { media: { __typename: 'Media', id: string, assetId: string, publicId: string, secureUrl: string, version: number, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number } } | null };

export type GetMediaMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetMediaMetaDataQuery = { media: { __typename: 'Media', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } } | null };

export type NodeMetadataFragment = { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null };

export type NodePropertiesFragment = { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null };

export type GetNodeQueryVariables = Exact<{
  path?: string | null | undefined;
  id?: string | null | undefined;
}>;


export type GetNodeQuery = { node: { __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null } | null };

export type GetNodeChildrenQueryVariables = Exact<{
  id: string;
}>;


export type GetNodeChildrenQuery = { node: { __typename: 'Node', id: string, children: Array<{ __typename: 'Node', id: string, displayName: string, path: string, nodeType: NodeType, hasChildren: boolean, parentId: string | null }> } | null };

export type GetFolderQueryVariables = Exact<{
  id?: string | null | undefined;
}>;


export type GetFolderQuery = { node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number } | null };

export type GetFolderMetaDataQueryVariables = Exact<{
  id?: string | null | undefined;
}>;


export type GetFolderMetaDataQuery = { node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } | null };

export type GetAllNodesQueryVariables = Exact<{
  ids?: Array<string> | string | null | undefined;
}>;


export type GetAllNodesQuery = { nodes: Array<{ __typename: 'Node', id: string, displayName: string }> };

export type GetPlaceholderByNodeIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetPlaceholderByNodeIdQuery = { placeholder: { __typename: 'Placeholder', id: string, key: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number }, allowedRenderings: Array<{ __typename: 'Rendering', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } }> } | null };

export type GetPlaceholderMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetPlaceholderMetaDataQuery = { placeholder: { __typename: 'Placeholder', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } } | null };

export type GetRenderingByNodeIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetRenderingByNodeIdQuery = { rendering: { __typename: 'Rendering', id: string, componentName: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number }, datasourceTemplate: { __typename: 'Template', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } } | null, parametersTemplate: { __typename: 'Template', id: string, node: { __typename: 'Node', id: string, displayName: string, path: string } } | null, placeholders: Array<{ __typename: 'Placeholder', id: string, node: { __typename: 'Node', id: string, displayName: string } }> } | null };

export type GetRenderingMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetRenderingMetaDataQuery = { rendering: { __typename: 'Rendering', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } } | null };

export type GetTemplateByNodeIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetTemplateByNodeIdQuery = { template: { __typename: 'Template', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number }, baseTemplates: Array<{ __typename: 'Template', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string } }>, layout: { __typename: 'Layout', id: string, node: { __typename: 'Node', id: string, name: string, displayName: string } } | null, groups: Array<{ __typename: 'TemplateFieldGroup', node: { __typename: 'Node', id: string, name: string, displayName: string }, fields: Array<{ __typename: 'TemplateField', id: string, source: string | null, isShared: boolean, isUnversioned: boolean, node: { __typename: 'Node', id: string, name: string, displayName: string }, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } }> }> } | null };

export type GetTemplateMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetTemplateMetaDataQuery = { template: { __typename: 'Template', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, createdAt: string, updatedAt: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } } | null };

export type GetTemplateFieldByNodeIdQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetTemplateFieldByNodeIdQuery = { templateField: { __typename: 'TemplateField', id: string, source: string | null, defaultValue: JSON | null, isShared: boolean, isUnversioned: boolean, isRequired: boolean, regex: string | null, minLength: number | null, maxLength: number | null, minValue: number | null, maxValue: number | null, node: { __typename: 'Node', id: string, name: string, displayName: string, description: string | null, sortOrder: number }, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } } | null };

export type GetTemplateFieldMetaDataQueryVariables = Exact<{
  nodeId: string;
}>;


export type GetTemplateFieldMetaDataQuery = { templateField: { __typename: 'TemplateField', id: string, createdAt: string, updatedAt: string, node: { __typename: 'Node', id: string, parent: { __typename: 'Node', id: string, displayName: string, path: string, parent: { __typename: 'Node', id: string, displayName: string, path: string } | null } | null } } | null };
