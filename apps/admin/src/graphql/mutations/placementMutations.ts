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
  }
`;
