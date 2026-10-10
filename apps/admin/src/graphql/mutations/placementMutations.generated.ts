/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
import * as Types from '../../types/__generated__/graphql';

import { TypedDocumentNode as DocumentNode } from '@graphql-typed-document-node/core';
export type CopyPlacementInput = {
  itemId: string;
  order: PlacementOrder;
  placeholderKey: string;
};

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

export type UpdatePlacementInput = {
  datasourceId?: string | null | undefined;
  itemId?: string | null | undefined;
  order?: PlacementOrder | null | undefined;
  placeholderKey?: string | null | undefined;
  renderingId?: string | null | undefined;
};

export type PlacementDataFragment = {
  __typename: 'Placement';
  id: string;
  params: JSON | null;
  rendering: {
    __typename: 'Rendering';
    id: string;
    nodeId: string;
    componentName: string;
    datasourceTemplateId: string | null;
    parametersTemplateId: string | null;
    placeholders: Array<{ __typename: 'Placeholder'; id: string; key: string }>;
  };
  datasource: {
    __typename: 'Item';
    id: string;
    node: { __typename: 'Node'; id: string; displayName: string; path: string };
  } | null;
};

export type CreatePlacementMutationVariables = Exact<{
  input: Types.CreatePlacementInput;
}>;

export type CreatePlacementMutation = {
  createPlacement: {
    __typename: 'Placement';
    id: string;
    params: JSON | null;
    rendering: {
      __typename: 'Rendering';
      id: string;
      nodeId: string;
      componentName: string;
      datasourceTemplateId: string | null;
      parametersTemplateId: string | null;
      placeholders: Array<{ __typename: 'Placeholder'; id: string; key: string }>;
    };
    datasource: {
      __typename: 'Item';
      id: string;
      node: { __typename: 'Node'; id: string; displayName: string; path: string };
    } | null;
  };
};

export type DeletePlacementMutationVariables = Exact<{
  id: string;
}>;

export type DeletePlacementMutation = { deletePlacement: boolean };

export type UpdatePlacementMutationVariables = Exact<{
  id: string;
  input: Types.UpdatePlacementInput;
}>;

export type UpdatePlacementMutation = {
  updatePlacement: {
    __typename: 'Placement';
    id: string;
    params: JSON | null;
    rendering: {
      __typename: 'Rendering';
      id: string;
      nodeId: string;
      componentName: string;
      datasourceTemplateId: string | null;
      parametersTemplateId: string | null;
      placeholders: Array<{ __typename: 'Placeholder'; id: string; key: string }>;
    };
    datasource: {
      __typename: 'Item';
      id: string;
      node: { __typename: 'Node'; id: string; displayName: string; path: string };
    } | null;
  } | null;
};

export type CopyPlacementMutationVariables = Exact<{
  id: string;
  input: Types.CopyPlacementInput;
}>;

export type CopyPlacementMutation = {
  copyPlacement: {
    __typename: 'Placement';
    id: string;
    params: JSON | null;
    rendering: {
      __typename: 'Rendering';
      id: string;
      nodeId: string;
      componentName: string;
      datasourceTemplateId: string | null;
      parametersTemplateId: string | null;
      placeholders: Array<{ __typename: 'Placeholder'; id: string; key: string }>;
    };
    datasource: {
      __typename: 'Item';
      id: string;
      node: { __typename: 'Node'; id: string; displayName: string; path: string };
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
                { kind: 'FragmentSpread', name: { kind: 'Name', value: 'PlacementData' } },
              ],
            },
          },
        ],
      },
    },
    {
      kind: 'FragmentDefinition',
      name: { kind: 'Name', value: 'PlacementData' },
      typeCondition: { kind: 'NamedType', name: { kind: 'Name', value: 'Placement' } },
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
                    selections: [
                      { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'key' } },
                    ],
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
              ],
            },
          },
          { kind: 'Field', name: { kind: 'Name', value: 'params' } },
        ],
      },
    },
  ],
} as unknown as DocumentNode<CreatePlacementMutation, CreatePlacementMutationVariables>;
export const DeletePlacementDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'DeletePlacement' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'UUID' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'deletePlacement' },
            arguments: [
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'id' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
              },
            ],
          },
        ],
      },
    },
  ],
} as unknown as DocumentNode<DeletePlacementMutation, DeletePlacementMutationVariables>;
export const UpdatePlacementDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'UpdatePlacement' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'UUID' } },
          },
        },
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'UpdatePlacementInput' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'updatePlacement' },
            arguments: [
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'id' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
              },
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'input' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
              },
            ],
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'FragmentSpread', name: { kind: 'Name', value: 'PlacementData' } },
              ],
            },
          },
        ],
      },
    },
    {
      kind: 'FragmentDefinition',
      name: { kind: 'Name', value: 'PlacementData' },
      typeCondition: { kind: 'NamedType', name: { kind: 'Name', value: 'Placement' } },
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
                    selections: [
                      { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'key' } },
                    ],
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
              ],
            },
          },
          { kind: 'Field', name: { kind: 'Name', value: 'params' } },
        ],
      },
    },
  ],
} as unknown as DocumentNode<UpdatePlacementMutation, UpdatePlacementMutationVariables>;
export const CopyPlacementDocument = {
  kind: 'Document',
  definitions: [
    {
      kind: 'OperationDefinition',
      operation: 'mutation',
      name: { kind: 'Name', value: 'CopyPlacement' },
      variableDefinitions: [
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'UUID' } },
          },
        },
        {
          kind: 'VariableDefinition',
          variable: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
          type: {
            kind: 'NonNullType',
            type: { kind: 'NamedType', name: { kind: 'Name', value: 'CopyPlacementInput' } },
          },
        },
      ],
      selectionSet: {
        kind: 'SelectionSet',
        selections: [
          {
            kind: 'Field',
            name: { kind: 'Name', value: 'copyPlacement' },
            arguments: [
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'id' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'id' } },
              },
              {
                kind: 'Argument',
                name: { kind: 'Name', value: 'input' },
                value: { kind: 'Variable', name: { kind: 'Name', value: 'input' } },
              },
            ],
            selectionSet: {
              kind: 'SelectionSet',
              selections: [
                { kind: 'FragmentSpread', name: { kind: 'Name', value: 'PlacementData' } },
              ],
            },
          },
        ],
      },
    },
    {
      kind: 'FragmentDefinition',
      name: { kind: 'Name', value: 'PlacementData' },
      typeCondition: { kind: 'NamedType', name: { kind: 'Name', value: 'Placement' } },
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
                    selections: [
                      { kind: 'Field', name: { kind: 'Name', value: 'id' } },
                      { kind: 'Field', name: { kind: 'Name', value: 'key' } },
                    ],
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
              ],
            },
          },
          { kind: 'Field', name: { kind: 'Name', value: 'params' } },
        ],
      },
    },
  ],
} as unknown as DocumentNode<CopyPlacementMutation, CopyPlacementMutationVariables>;
