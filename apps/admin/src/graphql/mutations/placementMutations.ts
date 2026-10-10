import { gql } from '@apollo/client';

export const PLACEMENT_DATA = gql`
  fragment PlacementData on Placement {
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
`;

export const CREATE_PLACEMENT = gql`
  mutation CreatePlacement($input: CreatePlacementInput!) {
    createPlacement(input: $input) {
      ...PlacementData
    }
  }
  ${PLACEMENT_DATA}
`;

export const DELETE_PLACEMENT = gql`
  mutation DeletePlacement($id: UUID!) {
    deletePlacement(id: $id)
  }
`;

export const UPDATE_PLACEMENT = gql`
  mutation UpdatePlacement($id: UUID!, $input: UpdatePlacementInput!) {
    updatePlacement(id: $id, input: $input) {
      ...PlacementData
    }
  }
  ${PLACEMENT_DATA}
`;

export const COPY_PLACEMENT = gql`
  mutation CopyPlacement($id: UUID!, $input: CopyPlacementInput!) {
    copyPlacement(id: $id, input: $input) {
      ...PlacementData
    }
  }
  ${PLACEMENT_DATA}
`;
