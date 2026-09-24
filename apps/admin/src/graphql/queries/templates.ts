import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_TEMPLATE_DATA = gql`
  query GetTemplateByNodeId($nodeId: UUID!) {
    template(nodeId: $nodeId) {
      id
      node {
        id
        name
        displayName
        description
        sortOrder
      }
      baseTemplates {
        id
        node {
          id
          name
          displayName
        }
      }
      layout {
        id
        node {
          id
          name
          displayName
        }
      }
      groups {
        node {
          id
          name
          displayName
        }
        fields {
          id
          node {
            id
            name
            displayName
          }
          fieldType {
            id
            name
            displayName
            description
            storageType
          }
          source
          isShared
          isUnversioned
        }
      }
    }
  }
  ${NODE_METADATA}
`;

export const GET_TEMPLATE_METADATA = gql`
  query GetTemplateMetaData($nodeId: UUID!) {
    template(nodeId: $nodeId) {
      id
      node {
        ...NodeMetadata
      }
      createdAt
      updatedAt
    }
  }
  ${NODE_METADATA}
`;

export const GET_TEMPLATE_FIELD_DATA = gql`
  query GetTemplateFieldByNodeId($nodeId: UUID!) {
    templateField(nodeId: $nodeId) {
      id
      node {
        id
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
  }
`;

export const GET_TEMPLATE_FIELD_METADATA = gql`
  query GetTemplateFieldMetaData($nodeId: UUID!) {
    templateField(nodeId: $nodeId) {
      id
      node {
        id
        parent {
          id
          displayName
          path
          parent {
            id
            displayName
            path
          }
        }
      }
      createdAt
      updatedAt
    }
  }
`;
