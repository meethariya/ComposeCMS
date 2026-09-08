/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
import * as Types from '../../types/__generated__/graphql';

import { TypedDocumentNode as DocumentNode } from '@graphql-typed-document-node/core';
export type StorageType = 'BOOLEAN' | 'DATETIME' | 'FLOAT' | 'INTEGER' | 'JSON' | 'STRING' | 'UUID';

export type GetFieldTypesQueryVariables = Exact<{ [key: string]: never }>;

export type GetFieldTypesQuery = {
  fieldTypes: Array<{
    __typename: 'FieldType';
    id: string;
    name: string;
    displayName: string;
    storageType: Types.StorageType;
  }>;
};

export const GetFieldTypesDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'query',
      name: { kind: 'Name', value: 'GetFieldTypes' },
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'fieldTypes' },
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                { kind: 'Field', name: { kind: 'Name', value: 'name' } },
                { kind: 'Field', name: { kind: 'Name', value: 'displayName' } },
                { kind: 'Field', name: { kind: 'Name', value: 'storageType' } },
              ],
            },
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<GetFieldTypesQuery, GetFieldTypesQueryVariables>;
