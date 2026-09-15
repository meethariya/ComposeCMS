/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
import * as Types from '../../types/__generated__/graphql';

import { TypedDocumentNode as DocumentNode } from '@graphql-typed-document-node/core';
export type CreateMediaInput = {
  assetId: string;
  node: CreateNodeInput;
  publicId: string;
  secureUrl: string;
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
  'FOLDER' | 'ITEM' | 'MEDIA' | 'TEMPLATE' | 'TEMPLATE_FIELD' | 'TEMPLATE_FIELD_GROUP';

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
