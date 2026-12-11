import { gql } from '@apollo/client';

export const GENERATE_TOKEN = gql`
  mutation RequestEditorToken($secret: String!, $audience: String!) {
    requestEditorToken(secret: $secret, audience: $audience)
  }
`;
