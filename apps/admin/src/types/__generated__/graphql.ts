/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> = T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
export type StorageType =
  | 'BOOLEAN'
  | 'DATETIME'
  | 'FLOAT'
  | 'INTEGER'
  | 'JSON'
  | 'STRING'
  | 'UUID';

export type UpdateItemFieldInput = {
  id: string;
  value?: JSON | null | undefined;
};

export type UpdateItemInput = {
  description?: string | null | undefined;
  displayName?: string | null | undefined;
  fields?: Array<UpdateItemFieldInput> | null | undefined;
  name?: string | null | undefined;
  sortOrder?: number | null | undefined;
};

export type UpdateItemWithFieldsMutationVariables = Exact<{
  id: string;
  input: UpdateItemInput;
}>;


export type UpdateItemWithFieldsMutation = { updateItemWithFields: { __typename: 'Item', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, createdAt: string, updatedAt: string, template: { __typename: 'Template', id: string, displayName: string }, parent: { __typename: 'Item', id: string, displayName: string } | null, fields: Array<{ __typename: 'ItemField', id: string, value: JSON | null, updatedAt: string, templateField: { __typename: 'TemplateField', id: string, name: string, displayName: string | null, description: string | null, source: string | null, defaultValue: JSON | null, sortOrder: number, isShared: boolean, isUnversioned: boolean, isRequired: boolean, regex: string | null, minLength: number | null, maxLength: number | null, minValue: number | null, maxValue: number | null, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } } }> } | null };

export type GetContentNodeQueryVariables = Exact<{
  path: string;
}>;


export type GetContentNodeQuery = { item: { __typename: 'Item', id: string, displayName: string, path: string } | null };

export type GetContentChildrenNodesQueryVariables = Exact<{
  id: string;
}>;


export type GetContentChildrenNodesQuery = { item: { __typename: 'Item', id: string, children: Array<{ __typename: 'Item', id: string, displayName: string, path: string }> } | null };

export type GetItemByIdQueryVariables = Exact<{
  id: string;
}>;


export type GetItemByIdQuery = { item: { __typename: 'Item', id: string, name: string, displayName: string, description: string | null, path: string, sortOrder: number, createdAt: string, updatedAt: string, template: { __typename: 'Template', id: string, displayName: string }, parent: { __typename: 'Item', id: string, displayName: string } | null, fields: Array<{ __typename: 'ItemField', id: string, value: JSON | null, updatedAt: string, templateField: { __typename: 'TemplateField', id: string, name: string, displayName: string | null, description: string | null, source: string | null, defaultValue: JSON | null, sortOrder: number, isShared: boolean, isUnversioned: boolean, isRequired: boolean, regex: string | null, minLength: number | null, maxLength: number | null, minValue: number | null, maxValue: number | null, fieldType: { __typename: 'FieldType', id: string, name: string, displayName: string, description: string | null, storageType: StorageType } } }> } | null };
