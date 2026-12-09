import { gql } from '@apollo/client';

const SITE_UPDATE_FIELDS = gql`
  fragment SiteUpdateFields on Site {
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
      name
      code
    }
    locales {
      id
      name
      code
    }
  }
`;

export const UPDATE_SITE = gql`
  mutation UpdateSite($siteId: UUID!, $input: UpdateSiteInput!) {
    updateSite(id: $siteId, input: $input) {
      ...SiteUpdateFields
    }
  }
  ${SITE_UPDATE_FIELDS}
`;

export const ADD_SITE_LOCALE = gql`
  mutation AddSiteLocale($siteId: UUID!, $localeId: UUID!) {
    addLocale(siteId: $siteId, localeId: $localeId) {
      ...SiteUpdateFields
    }
  }
  ${SITE_UPDATE_FIELDS}
`;

export const REMOVE_SITE_LOCALE = gql`
  mutation RemoveSiteLocale($siteId: UUID!, $localeId: UUID!) {
    removeLocale(siteId: $siteId, localeId: $localeId)
  }
`;
