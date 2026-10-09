import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_RENDERING_BY_NODE_ID = gql`
  query GetRenderingByNodeId($nodeId: UUID!) {
    rendering(nodeId: $nodeId) {
      id
      node {
        id
        name
        displayName
        description
        sortOrder
      }
      componentName
      datasourceTemplate {
        id
        node {
          id
          displayName
          path
        }
      }
      parametersTemplate {
        id
        node {
          id
          displayName
          path
        }
      }
      placeholders {
        id
        node {
          id
          displayName
        }
      }
    }
  }
`;

export const GET_RENDERING_METADATA = gql`
  query GetRenderingMetaData($nodeId: UUID!) {
    rendering(nodeId: $nodeId) {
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

export const GET_VALID_DATASOURCES = gql`
  query GetValidDatasources($nodeId: UUID!) {
    getValidDatasourceItems(nodeId: $nodeId) {
      id
      nodeId
    }
  }
`;
