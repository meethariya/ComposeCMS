import { gql } from '@apollo/client';

export const UPDATE_PLACEHOLDER = gql`
  mutation UpdatePlaceholder($nodeId: UUID!, $input: UpdatePlaceholderInput!) {
    updatePlaceholder(placeholderNodeId: $nodeId, input: $input) {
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
      key
      allowedRenderings {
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
