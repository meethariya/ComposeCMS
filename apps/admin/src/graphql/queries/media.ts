import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_MEDIA = gql`
  query GetMedia($nodeId: UUID, $id: UUID) {
    media(nodeId: $nodeId, id: $id) {
      id
      publicId
      secureUrl
      version
    }
  }
`;

export const GET_MEDIA_BY_NODE_ID = gql`
  query GetMediaByNodeId($nodeId: UUID!) {
    media(nodeId: $nodeId) {
      id
      assetId
      publicId
      secureUrl
      version
      node {
        id
        name
        displayName
        description
        sortOrder
      }
    }
  }
`;

export const GET_MEDIA_METADATA = gql`
  query GetMediaMetaData($nodeId: UUID!) {
    media(nodeId: $nodeId) {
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
