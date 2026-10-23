import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_ITEM_BY_ID = gql`
  query GetItemById($nodeId: UUID!) {
    item(nodeId: $nodeId) {
      id
      node {
        id
        name
        displayName
        description
        sortOrder
      }
      groups {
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

export const GET_ITEM_METADATA = gql`
  query GetItemMetaData($nodeId: UUID!) {
    item(nodeId: $nodeId) {
      id
      node {
        ...NodeMetadata
      }
      template {
        id
        node {
          id
          displayName
          path
        }
      }
      layout {
        id
        node {
          id
          displayName
          path
        }
      }
      createdAt
      updatedAt
      publishedAt
    }
  }
  ${NODE_METADATA}
`;

export const GET_ITEM_PRESENTATION = gql`
  query GetItemPresentation($nodeId: UUID!) {
    item(nodeId: $nodeId) {
      id
      presentation
    }
  }
`;
