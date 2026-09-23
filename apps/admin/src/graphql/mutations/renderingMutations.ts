import { gql } from '@apollo/client';

export const UPDATE_RENDERING = gql`
  mutation UpdateRendering($nodeId: UUID!, $input: UpdateRenderingInput!) {
    updateRendering(renderingNodeId: $nodeId, input: $input) {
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
      }
      componentName
      datasourceTemplate {
        id
        node {
          id
          displayName
          path
        }
      }
      parametersTemplate {
        id
        node {
          id
          displayName
          path
        }
      }
      placeholders {
        id
        node {
          id
          displayName
        }
      }
    }
  }
`;
