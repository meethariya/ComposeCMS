import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_PLACEHOLDER_BY_NODE_ID = gql`
  query GetPlaceholderByNodeId($nodeId: UUID!) {
    placeholder(nodeId: $nodeId) {
      id
      node {
        id
        name
        displayName
        description
        sortOrder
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

export const GET_PLACEHOLDER_METADATA = gql`
  query GetPlaceholderMetaData($nodeId: UUID!) {
    placeholder(nodeId: $nodeId) {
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

export const GET_PLACEHOLDER_BY_KEY = gql`
  query GetPlaceholderByKey($key: String!) {
    placeholder(key: $key) {
      id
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
