/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
import * as Types from '../../types/__generated__/graphql';

import { TypedDocumentNode as DocumentNode } from '@graphql-typed-document-node/core';
export type PublishItemInput = {
  includeChildren?: boolean;
  includeDatasources?: boolean;
  itemId?: string | null | undefined;
  nodeId?: string | null | undefined;
  path?: string | null | undefined;
};

export type PublishStatus = 'COMPLETED' | 'FAILED' | 'QUEUED' | 'RUNNING';

export type PublishItemMutationVariables = Exact<{
  input: Types.PublishItemInput;
}>;

export type PublishItemMutation = {
  publish: {
    __typename: 'PublishJob';
    id: string;
    status: Types.PublishStatus;
    batchId: string | null;
  };
};

export const PublishItemDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'PublishItem' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'PublishItemInput' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'publish' },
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
                { kind: 'Field', name: { kind: 'Name', value: 'status' } },
                { kind: 'Field', name: { kind: 'Name', value: 'batchId' } },
              ],
            },
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<PublishItemMutation, PublishItemMutationVariables>;
