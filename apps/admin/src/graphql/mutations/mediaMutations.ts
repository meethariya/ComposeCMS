import { gql } from '@apollo/client';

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
