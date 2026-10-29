import { gql } from '@apollo/client';

export const PUBLISH_ITEM = gql`
  mutation PublishItem($input: PublishItemInput!) {
    publish(input: $input) {
      id
      status
      batchId
    }
  }
`;
