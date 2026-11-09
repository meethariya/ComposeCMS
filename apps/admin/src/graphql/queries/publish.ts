import { gql } from '@apollo/client';

export const GET_ALL_PUBLISH_JOBS = gql`
  query GetAllPublishJobs($input: PublishJobQueryInput!) {
    publishJobs(input: $input) {
      totalCount
      pageInfo {
        hasNextPage
        endCursor
      }
      results {
        id
        itemId
        batchId
        status
        createdAt
        startedAt
        completedAt
        includeDatasources
        error
      }
    }
  }
`;

export const GET_PUBLISH_JOBS = gql`
  query GetPublishJob($id: UUID!) {
    publishJob(id: $id) {
      id
      itemId
      item {
        id
        node {
          id
          path
          name
          displayName
        }
        createdAt
        updatedAt
        publishedAt
      }
      batchId
      status
      createdAt
      updatedAt
      startedAt
      completedAt
      includeDatasources
      error
    }
  }
`;
