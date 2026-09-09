import { gql } from '@apollo/client';
import { NODE_PROPERTIES } from '../queries/nodes';

export const UPDATE_NODE = gql`
  mutation UpdateNode($id: UUID!, $input: UpdateNodeInput!) {
    updateNode(id: $id, input: $input) {
      id
      name
      displayName
      description
      sortOrder
      path
    }
  }
`;

export const COPY_NODE = gql`
  mutation CopyNode($nodeId: UUID!, $parentId: UUID!) {
    copyNode(nodeId: $nodeId, parentId: $parentId) {
      ...NodeProperties
    }
    ${NODE_PROPERTIES}
  }
`;

export const MOVE_NODE = gql`
  mutation MoveNode($nodeId: UUID!, $parentId: UUID!) {
    moveNode(nodeId: $nodeId, parentId: $parentId) {
      ...NodeProperties
    }
    ${NODE_PROPERTIES}
  }
`;

export const DELETE_NODE = gql`
  mutation DeleteNode($id: UUID!) {
    deleteNode(id: $id)
  }
`;

export const CREATE_NODE = gql`
  mutation CreateNode($input: CreateNodeInput!) {
    createNode(input: $input) {
      ...NodeProperties
    }
  }
  ${NODE_PROPERTIES}
`;
