import { gql } from '@apollo/client';

export const NODE_METADATA = gql`
  fragment NodeMetadata on Node {
    id
    parent {
      id
      displayName
      path
    }
    createdAt
    updatedAt
  }
`;

export const NODE_PROPERTIES = gql`
  fragment NodeProperties on Node {
    id
    displayName
    path
    nodeType
    hasChildren
    parentId
  }
`;

export const GET_NODE = gql`
  query GetNode($path: String, $id: UUID) {
    node(path: $path, id: $id) {
      ...NodeProperties
    }
  }
  ${NODE_PROPERTIES}
`;

export const GET_NODE_CHILDREN = gql`
  query GetNodeChildren($id: UUID!) {
    node(id: $id) {
      id
      children {
        ...NodeProperties
      }
    }
  }
  ${NODE_PROPERTIES}
`;

export const FOLDER_DETAILS = gql`
  query GetFolder($id: UUID) {
    node(id: $id) {
      id
      name
      displayName
      description
      sortOrder
    }
  }
`;

export const FOLDER_METADATA = gql`
  query GetFolderMetaData($id: UUID) {
    node(id: $id) {
      ...NodeMetadata
    }
  }
  ${NODE_METADATA}
`;

export const NODE_PICKER_DETAILS = gql`
  query GetAllNodes($ids: [UUID!]) {
    nodes(ids: $ids) {
      id
      displayName
    }
  }
`;
