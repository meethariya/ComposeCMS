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
    }
  }
  ${NODE_PROPERTIES}
`;
