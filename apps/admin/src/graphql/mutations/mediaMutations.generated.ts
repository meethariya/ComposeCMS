/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
import * as Types from '../../types/__generated__/graphql';

import { TypedDocumentNode as DocumentNode } from '@graphql-typed-document-node/core';
export type CreateMediaInput = {
  assetId: string;
  height: number;
  node: CreateNodeInput;
  publicId: string;
  secureUrl: string;
  version: number;
  width: number;
};

export type CreateNodeInput = {
  description?: string | null | undefined;
  displayName?: string | null | undefined;
  name: string;
  nodeType?: NodeType | null | undefined;
  parentId?: string | null | undefined;
  sortOrder?: number | null | undefined;
};

export type NodeType =
  | 'FOLDER'
  | 'ITEM'
  | 'LAYOUT'
  | 'MEDIA'
  | 'PLACEHOLDER'
  | 'RENDERING'
  | 'SITE'
  | 'TEMPLATE'
  | 'TEMPLATE_FIELD'
  | 'TEMPLATE_FIELD_GROUP';

export type UpdateMediaInput = {
  assetId?: string | null | undefined;
  height?: number | null | undefined;
  id: string;
  node?: UpdateNodeInput | null | undefined;
  publicId?: string | null | undefined;
  secureUrl?: string | null | undefined;
  version?: number | null | undefined;
  width?: number | null | undefined;
};

export type UpdateNodeInput = {
  description?: string | null | undefined;
  displayName?: string | null | undefined;
  name?: string | null | undefined;
  sortOrder?: number | null | undefined;
};

export type CreateMediaUploadSignatureMutationVariables = Exact<{ [key: string]: never }>;

export type CreateMediaUploadSignatureMutation = {
  createMediaUploadSignature: {
    __typename: 'UploadSignature';
    timestamp: number;
    signature: string;
    apiKey: string;
    cloudName: string;
    folder: string;
  };
};

export type UpdateMediaUploadSignatureMutationVariables = Exact<{
  id?: string | null | undefined;
  nodeId?: string | null | undefined;
}>;

export type UpdateMediaUploadSignatureMutation = {
  updateMediaUploadSignature: {
    __typename: 'UploadSignature';
    timestamp: number;
    signature: string;
    apiKey: string;
    cloudName: string;
  };
};

export type CreateMediaMutationVariables = Exact<{
  input: Types.CreateMediaInput;
}>;

export type CreateMediaMutation = {
  createMedia: {
    __typename: 'Media';
    id: string;
    assetId: string;
    publicId: string;
    secureUrl: string;
    version: number;
    node: {
      __typename: 'Node';
      id: string;
      displayName: string;
      path: string;
      nodeType: Types.NodeType;
      hasChildren: boolean;
      parentId: string | null;
    };
  };
};

export type UpdateMediaMutationVariables = Exact<{
  input: Types.UpdateMediaInput;
}>;

export type UpdateMediaMutation = {
  updateMedia: {
    __typename: 'Media';
    id: string;
    assetId: string;
    publicId: string;
    secureUrl: string;
    version: number;
    node: {
      __typename: 'Node';
      id: string;
      name: string;
      displayName: string;
      description: string | null;
      path: string;
      sortOrder: number;
      nodeType: Types.NodeType;
      hasChildren: boolean;
      parentId: string | null;
    };
  };
};

export const CreateMediaUploadSignatureDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'CreateMediaUploadSignature' },
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'createMediaUploadSignature' },
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'Field', name: { kind: 'Name', value: 'timestamp' } },
                { kind: 'Field', name: { kind: 'Name', value: 'signature' } },
                { kind: 'Field', name: { kind: 'Name', value: 'apiKey' } },
                { kind: 'Field', name: { kind: 'Name', value: 'cloudName' } },
                { kind: 'Field', name: { kind: 'Name', value: 'folder' } },
              ],
            },
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<
  CreateMediaUploadSignatureMutation,
  CreateMediaUploadSignatureMutationVariables
>;
export const UpdateMediaUploadSignatureDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'UpdateMediaUploadSignature' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
          type: { kind: 'NamedType', name: { kind: 'Name', value: 'UUID' } },
        },
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'nodeId' } },
          type: { kind: 'NamedType', name: { kind: 'Name', value: 'UUID' } },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'updateMediaUploadSignature' },
            arguments: [
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'id' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
              },
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'nodeId' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'nodeId' } },
              },
            ],
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'Field', name: { kind: 'Name', value: 'timestamp' } },
                { kind: 'Field', name: { kind: 'Name', value: 'signature' } },
                { kind: 'Field', name: { kind: 'Name', value: 'apiKey' } },
                { kind: 'Field', name: { kind: 'Name', value: 'cloudName' } },
              ],
            },
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<
  UpdateMediaUploadSignatureMutation,
  UpdateMediaUploadSignatureMutationVariables
>;
export const CreateMediaDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'CreateMedia' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'CreateMediaInput' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'createMedia' },
            arguments: [
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'input' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
              },
            ],
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                {
                  kind: 'Field',
                  name: { kind: 'Name', value: 'node' },
                  selectionSet: {
                    kind: 'SelectionSet',
                    selections: [
                      { kind: 'FragmentSpread', name: { kind: 'Name', value: 'NodeProperties' } },
                    ],
                  },
                },
                { kind: 'Field', name: { kind: 'Name', value: 'assetId' } },
                { kind: 'Field', name: { kind: 'Name', value: 'publicId' } },
                { kind: 'Field', name: { kind: 'Name', value: 'secureUrl' } },
                { kind: 'Field', name: { kind: 'Name', value: 'version' } },
              ],
            },
          },
        ],
      },
    },
    {
      kind: 'FragmentDefinition',
      name: { kind: 'Name', value: 'NodeProperties' },
      typeCondition: { kind: 'NamedType', name: { kind: 'Name', value: 'Node' } },
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          { kind: 'Field', name: { kind: 'Name', value: 'id' } },
          { kind: 'Field', name: { kind: 'Name', value: 'displayName' } },
          { kind: 'Field', name: { kind: 'Name', value: 'path' } },
          { kind: 'Field', name: { kind: 'Name', value: 'nodeType' } },
          { kind: 'Field', name: { kind: 'Name', value: 'hasChildren' } },
          { kind: 'Field', name: { kind: 'Name', value: 'parentId' } },
        ],
      },
    },
  ],
} as unknown as DocumentNode<CreateMediaMutation, CreateMediaMutationVariables>;
export const UpdateMediaDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'UpdateMedia' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'UpdateMediaInput' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'updateMedia' },
            arguments: [
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'input' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
              },
            ],
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                {
                  kind: 'Field',
                  name: { kind: 'Name', value: 'node' },
                  selectionSet: {
                    kind: 'SelectionSet',
                    selections: [
                      { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'name' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'displayName' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'description' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'path' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'sortOrder' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'nodeType' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'hasChildren' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'parentId' } },
                    ],
                  },
                },
                { kind: 'Field', name: { kind: 'Name', value: 'assetId' } },
                { kind: 'Field', name: { kind: 'Name', value: 'publicId' } },
                { kind: 'Field', name: { kind: 'Name', value: 'secureUrl' } },
                { kind: 'Field', name: { kind: 'Name', value: 'version' } },
              ],
            },
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<UpdateMediaMutation, UpdateMediaMutationVariables>;
