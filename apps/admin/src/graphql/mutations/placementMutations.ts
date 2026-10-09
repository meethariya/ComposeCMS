import { gql } from '@apollo/client';

export const CREATE_PLACEMENT = gql`
  mutation CreatePlacement($input: CreatePlacementInput!) {
    createPlacement(input: $input) {
      id
      rendering {
        id
        nodeId
        componentName
        datasourceTemplateId
        parametersTemplateId
        placeholders {
          id
          key
        }
      }
      datasource {
        id
        node {
          id
          displayName
          path
        }
      }
      params
    }
  }
`;
