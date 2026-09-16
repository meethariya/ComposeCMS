import { gql } from '@apollo/client';
import { NODE_PROPERTIES } from '../queries/nodes';

export const CREATE_MEDIA_UPLOAD_SIGNATURE = gql`
  mutation CreateMediaUploadSignature {
    createMediaUploadSignature {
      timestamp
      signature
      apiKey
      cloudName
      folder
    }
  }
`;

export const UPDATE_MEDIA_UPLOAD_SIGNATURE = gql`
  mutation UpdateMediaUploadSignature($id: UUID, $nodeId: UUID) {
    updateMediaUploadSignature(id: $id, nodeId: $nodeId) {
      timestamp
      signature
      apiKey
      cloudName
    }
  }
`;

export const CREATE_MEDIA = gql`
  mutation CreateMedia($input: CreateMediaInput!) {
    createMedia(input: $input) {
      id
      node {
        ...NodeProperties
      }

      assetId
      publicId
      secureUrl
      version
    }
  }
  ${NODE_PROPERTIES}
`;

export const UPDATE_MEDIA = gql`
  mutation UpdateMedia($input: UpdateMediaInput!) {
    updateMedia(input: $input) {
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
      assetId
      publicId
      secureUrl
      version
    }
  }
`;
