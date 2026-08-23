import { gql } from '@apollo/client';

export const GET_ITEM_BY_ID = gql`
  query GetItemById($nodeId: UUID!) {
    item(nodeId: $nodeId) {
      id
      node {
        id
        name
        displayName
        description
        path
        sortOrder
        nodeType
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
