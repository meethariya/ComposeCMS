import { gql } from '@apollo/client';

export const GET_MEDIA = gql`
  query GetMedia($nodeId: UUID, $id: UUID) {
    media(nodeId: $nodeId, id: $id) {
      id
      publicId
      secureUrl
    }
  }
`;
