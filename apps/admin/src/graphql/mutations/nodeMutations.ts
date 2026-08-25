import { gql } from '@apollo/client';

export const UPDATE_NODE = gql`
  mutation UpdateNode($id: UUID!, $input: UpdateNodeInput!) {
    updateNode(id: $id, input: $input) {
      id
      name
      displayName
      description
      sortOrder
      path
    }
  }
`;
