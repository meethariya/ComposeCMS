/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] };
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> = T | { [P in keyof T]?: P extends ' $fragmentName' | '__typename' ? T[P] : never };
export type GetContentNodeQueryVariables = Exact<{
  path: string;
}>;


export type GetContentNodeQuery = { item: { __typename: 'Item', id: string, displayName: string, path: string } | null };

export type GetContentChildrenNodesQueryVariables = Exact<{
  id: string;
}>;


export type GetContentChildrenNodesQuery = { item: { __typename: 'Item', children: Array<{ __typename: 'Item', id: string, displayName: string, path: string }> } | null };
