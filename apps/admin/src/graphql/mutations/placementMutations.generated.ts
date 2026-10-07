/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
import * as Types from '../../types/__generated__/graphql';

import { TypedDocumentNode as DocumentNode } from '@graphql-typed-document-node/core';
export type CreatePlacementInput = {
  datasourceId?: string | null | undefined;
  itemId: string;
  order: PlacementOrder;
  placeholderKey: string;
  renderingId: string;
};

export type PlacementOrder = {
  anchorPlacement?: string | null | undefined;
  position: PlacementPosition;
};

export type PlacementPosition = 'AFTER' | 'FIRST' | 'LAST';

export type StorageType = 'BOOLEAN' | 'DATETIME' | 'FLOAT' | 'INTEGER' | 'JSON' | 'STRING' | 'UUID';

export type CreatePlacementMutationVariables = Exact<{
  input: Types.CreatePlacementInput;
}>;

export type CreatePlacementMutation = {
  createPlacement: {
    __typename: 'Placement';
    id: string;
    rendering: {
      __typename: 'Rendering';
      id: string;
      nodeId: string;
      componentName: string;
      datasourceTemplateId: string | null;
      parametersTemplateId: string | null;
      placeholders: Array<{ __typename: 'Placeholder'; key: string }>;
    };
    datasource: {
      __typename: 'Item';
      id: string;
      node: { __typename: 'Node'; id: string; displayName: string; path: string };
      groups: Array<{
        __typename: 'ItemFieldGroup';
        node: { __typename: 'Node'; id: string; name: string; displayName: string };
        fields: Array<{
          __typename: 'ItemField';
          id: string | null;
          value: JSON | null;
          updatedAt: string | null;
          templateField: {
            __typename: 'TemplateField';
            id: string;
            source: string | null;
            defaultValue: JSON | null;
            isShared: boolean;
            isUnversioned: boolean;
            isRequired: boolean;
            regex: string | null;
            minLength: number | null;
            maxLength: number | null;
            minValue: number | null;
            maxValue: number | null;
            node: {
              __typename: 'Node';
              name: string;
              displayName: string;
              description: string | null;
              sortOrder: number;
            };
            fieldType: {
              __typename: 'FieldType';
              id: string;
              name: string;
              displayName: string;
              description: string | null;
              storageType: Types.StorageType;
            };
          };
        }>;
      }>;
    } | null;
  };
};

export const CreatePlacementDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'CreatePlacement' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'CreatePlacementInput' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'createPlacement' },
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
                  name: { kind: 'Name', value: 'rendering' },
                  selectionSet: {
                    kind: 'SelectionSet',
                    selections: [
                      { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'nodeId' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'componentName' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'datasourceTemplateId' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'parametersTemplateId' } },
                      {
                        kind: 'Field',
                        name: { kind: 'Name', value: 'placeholders' },
                        selectionSet: {
                          kind: 'SelectionSet',
                          selections: [{ kind: 'Field', name: { kind: 'Name', value: 'key' } }],
                        },
                      },
                    ],
                  },
                },
                {
                  kind: 'Field',
                  name: { kind: 'Name', value: 'datasource' },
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
                            { kind: 'Field', name: { kind: 'Name', value: 'displayName' } },
                            { kind: 'Field', name: { kind: 'Name', value: 'path' } },
                          ],
                        },
                      },
                      {
                        kind: 'Field',
                        name: { kind: 'Name', value: 'groups' },
                        selectionSet: {
                          kind: 'SelectionSet',
                          selections: [
                            {
                              kind: 'Field',
                              name: { kind: 'Name', value: 'node' },
                              selectionSet: {
                                kind: 'SelectionSet',
                                selections: [
                                  { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                                  { kind: 'Field', name: { kind: 'Name', value: 'name' } },
                                  { kind: 'Field', name: { kind: 'Name', value: 'displayName' } },
                                ],
                              },
                            },
                            {
                              kind: 'Field',
                              name: { kind: 'Name', value: 'fields' },
                              selectionSet: {
                                kind: 'SelectionSet',
                                selections: [
                                  { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                                  {
                                    kind: 'Field',
                                    name: { kind: 'Name', value: 'templateField' },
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
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'name' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'displayName' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'description' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'sortOrder' },
                                              },
                                            ],
                                          },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'fieldType' },
                                          selectionSet: {
                                            kind: 'SelectionSet',
                                            selections: [
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'id' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'name' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'displayName' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'description' },
                                              },
                                              {
                                                kind: 'Field',
                                                name: { kind: 'Name', value: 'storageType' },
                                              },
                                            ],
                                          },
                                        },
                                        { kind: 'Field', name: { kind: 'Name', value: 'source' } },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'defaultValue' },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'isShared' },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'isUnversioned' },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'isRequired' },
                                        },
                                        { kind: 'Field', name: { kind: 'Name', value: 'regex' } },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'minLength' },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'maxLength' },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'minValue' },
                                        },
                                        {
                                          kind: 'Field',
                                          name: { kind: 'Name', value: 'maxValue' },
                                        },
                                      ],
                                    },
                                  },
                                  { kind: 'Field', name: { kind: 'Name', value: 'value' } },
                                  { kind: 'Field', name: { kind: 'Name', value: 'updatedAt' } },
                                ],
                              },
                            },
                          ],
                        },
                      },
                    ],
                  },
                },
              ],
            },
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<CreatePlacementMutation, CreatePlacementMutationVariables>;
