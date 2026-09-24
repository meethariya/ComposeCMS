import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_LAYOUT_BY_NODE_ID = gql`
  query GetLayoutByNodeId($nodeId: UUID!) {
    layout(nodeId: $nodeId) {
      id
      node {
        id
        name
        displayName
        description
        sortOrder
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

export const GET_LAYOUT_METADATA = gql`
  query GetLayoutMetaData($nodeId: UUID!) {
    layout(nodeId: $nodeId) {
      id
      node {
        ...NodeMetadata
      }
      createdAt
      updatedAt
    }
  }
  ${NODE_METADATA}
`;
