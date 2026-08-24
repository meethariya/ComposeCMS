import { gql } from '@apollo/client';

export const NODE_METADATA = gql`
  fragment NodeMetadata on Node {
    id
    parent {
      id
      displayName
      path
    }
    createdAt
    updatedAt
  }
`;

export const NODE_PROPERTIES = gql`
  fragment NodeProperties on Node {
    id
    displayName
    path
    nodeType
    hasChildren
  }
`;

export const GET_NODE = gql`
  query GetNode($path: String!) {
    node(path: $path) {
      ...NodeProperties
    }
  }
  ${NODE_PROPERTIES}
`;

export const GET_NODE_CHILDREN = gql`
  query GetNodeChildren($id: UUID!) {
    node(id: $id) {
      id
      children {
        ...NodeProperties
      }
    }
  }
  ${NODE_PROPERTIES}
`;
