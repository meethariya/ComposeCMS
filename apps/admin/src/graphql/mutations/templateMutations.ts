import { gql } from '@apollo/client';
import { NODE_PROPERTIES } from '../queries/nodes';

export const EXTENDED_NODE_PROPERTIES = gql`
  fragment ExtendedNodeProperties on Node {
    ...NodeProperties
    name
    description
    sortOrder
  }
  ${NODE_PROPERTIES}
`;

export const UPDATE_TEMPLATE = gql`
  mutation UpdateTemplate($id: UUID!, $input: UpdateTemplateInput!) {
    updateTemplate(id: $id, input: $input) {
      id
      node {
        ...ExtendedNodeProperties
      }
      layout {
        id
        node {
          id
          name
          displayName
        }
      }
      baseTemplates {
        id
        node {
          id
          name
          displayName
        }
      }
    }
  }
  ${EXTENDED_NODE_PROPERTIES}
`;

export const TEMPLATE_DESIGNER = gql`
  mutation TemplateDesigner($input: TemplateDesignerInput!) {
    templateDesigner(input: $input) {
      id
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
`;

export const UPDATE_TEMPLATE_FIELD = gql`
  mutation UpdateTemplateField($input: UpdateTemplateFieldInput!) {
    updateTemplateField(input: $input) {
      id
      node {
        id
        name
        displayName
        description
        sortOrder
        path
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
