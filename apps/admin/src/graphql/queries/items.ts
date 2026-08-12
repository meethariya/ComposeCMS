import { gql } from '@apollo/client';

export const CONTENT_NODE = gql`
  query GetContentNode($path: String!) {
    item(path: $path) {
      id
      displayName
      path
    }
  }
`;

export const CONTENT_CHILDREN_NODES = gql`
  query GetContentChildrenNodes($id: UUID!) {
    item(id: $id) {
      id
      children {
        id
        displayName
        path
      }
    }
  }
`;

export const GET_ITEM_BY_ID = gql`
  query GetItemById($id: UUID!) {
    item(id: $id) {
      id
      name
      displayName
      description
      path
      sortOrder
      template {
        id
        displayName
      }
      parent {
        id
        displayName
      }
      createdAt
      updatedAt
      fields {
        id
        templateField {
          id
          name
          displayName
          description
          source
          defaultValue
          sortOrder
          isShared
          isUnversioned
          isRequired
          regex
          minLength
          maxLength
          minValue
          maxValue
          fieldType {
            id
            name
            displayName
            description
            storageType
          }
        }
        value
        updatedAt
      }
    }
  }
`;
