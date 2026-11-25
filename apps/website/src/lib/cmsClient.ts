import { ComposeCMSClient } from '@composecms/sdk/client';
import locales from '@/composecms/locales.json';
import sites from '@/composecms/sites.json';

export const cmsClient = new ComposeCMSClient({
  endpoint: process.env.COMPOSECMS_EDGE_ENDPOINT!,
  sites,
  locales,
});
