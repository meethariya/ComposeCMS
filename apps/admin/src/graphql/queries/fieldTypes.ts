import { gql } from '@apollo/client';

export const GET_TEMPLATE_DATA = gql`
  query GetFieldTypes {
    fieldTypes {
      id
      name
      displayName
      storageType
    }
  }
`;
