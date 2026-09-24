import { gql } from '@apollo/client';

export const UPDATE_LAYOUT = gql`
  mutation UpdateLayout($nodeId: UUID!, $input: UpdateLayoutInput!) {
    updateLayout(layoutNodeId: $nodeId, input: $input) {
      id
      node {
        id
        name
        displayName
        description
        path
        sortOrder
        nodeType
        hasChildren
        parentId
      }
      placeholders {
        id
        node {
          id
          displayName
          path
        }
      }
    }
  }
`;
