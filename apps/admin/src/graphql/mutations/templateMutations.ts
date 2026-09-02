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

export const UPDATE_ITEM = gql`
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
