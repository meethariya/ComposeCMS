import { gql } from '@apollo/client';

export const UPDATE_ITEM = gql`
  mutation UpdateItem($id: UUID!, $input: UpdateItemInput!) {
    updateItem(id: $id, input: $input) {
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
        parent {
          id
          displayName
        }
      }
      template {
        id
        node {
          displayName
        }
      }
      createdAt
      updatedAt
      fields {
        node {
          id
          name
          displayName
        }
        fields {
          id
          templateField {
            id
            node {
              name
              displayName
              description
              sortOrder
            }
            fieldType {
              id
              name
              displayName
              description
              storageType
            }
            source
            defaultValue
            isShared
            isUnversioned
            isRequired
            regex
            minLength
            maxLength
            minValue
            maxValue
          }
          value
          updatedAt
        }
      }
    }
  }
`;
