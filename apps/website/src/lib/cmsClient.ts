import { ComposeCMSClient } from '@composecms/sdk';

export const cmsClient = new ComposeCMSClient({
  endpoint: process.env.COMPOSECMS_GRAPHQL_ENDPOINT!,
});
