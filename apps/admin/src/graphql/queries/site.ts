import { gql } from '@apollo/client';
import { NODE_METADATA } from './nodes';

export const GET_ALL_SITES = gql`
  query GetAllSites {
    sites {
      id
      node {
        id
        name
        displayName
        path
      }
      rootNode {
        id
        name
        displayName
        path
      }
    }
  }
`;

export const GET_SITE_BY_NODE_ID = gql`
  query GetSiteByNodeId($nodeId: UUID!) {
    site(nodeId: $nodeId) {
      id
      domain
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
      defaultLocale {
        id
        language {
          name
          nativeName
          code
        }
        code
        name
      }
      locales {
        id
        language {
          name
          nativeName
          code
        }
        code
        name
      }
      rootNode {
        id
        name
        displayName
        path
      }
    }
  }
`;

export const GET_ALL_LOCALES = gql`
  query GetAllLocales {
    locales {
      id
      name
      code
    }
  }
`;

export const GET_SITE_METADATA = gql`
  query GetSiteMetaData($nodeId: UUID!) {
    site(nodeId: $nodeId) {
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
