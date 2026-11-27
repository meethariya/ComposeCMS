import locales from '@/composecms/locales.json';
import { renderingRegistry } from '@/composecms/renderingRegistry';
import sites from '@/composecms/sites.json';
import { ComposeCMSClient } from '@composecms/sdk/client';

export const cmsClient = new ComposeCMSClient({
  endpoint: process.env.COMPOSECMS_EDGE_ENDPOINT!,
  sites,
  locales,
  renderingRegistry,
});
