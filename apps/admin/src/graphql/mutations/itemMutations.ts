import { gql } from '@apollo/client';
import { NODE_PROPERTIES } from '../queries/nodes';

export const UPDATE_ITEM = gql`
  mutation UpdateItem($itemNodeId: UUID!, $input: UpdateItemInput!) {
    updateItem(itemNodeId: $itemNodeId, input: $input) {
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

export const CREATE_ITEM = gql`
  mutation CreateItem($input: ItemInput!) {
    createItem(input: $input) {
      id
      node {
        ...NodeProperties
      }
    }
  }
  ${NODE_PROPERTIES}
`;

export const PUBLISH_ITEM = gql`
  mutation PublishItem($input: PublishItemInput!) {
    publish(input: $input)
  }
`;
