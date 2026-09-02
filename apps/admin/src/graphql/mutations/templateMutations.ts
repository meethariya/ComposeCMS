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
  mutation TemplateDesigner($input: UpdateTemplateDesignerInput!) {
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
