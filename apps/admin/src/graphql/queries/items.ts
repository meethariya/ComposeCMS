import { gql } from '@apollo/client';

export const CONTENT_NODE = gql`
  query GetContentNode($path: String!) {
    item(path: $path) {
      id
      displayName
      path
    }
  }
`;

export const CONTENT_CHILDREN_NODES = gql`
  query GetContentChildrenNodes($id: UUID!) {
    item(id: $id) {
      children {
        id
        displayName
        path
      }
    }
  }
`;
