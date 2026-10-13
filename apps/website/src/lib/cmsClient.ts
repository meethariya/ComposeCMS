import { ComposeCMSClient } from '@composecms/sdk/client';

export const cmsClient = new ComposeCMSClient({
  endpoint: process.env.COMPOSECMS_GRAPHQL_ENDPOINT!,
});
