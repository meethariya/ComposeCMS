import type { NextRequest } from 'next/server';
import { LocaleProxy, SiteProxy, defineProxy } from '@composecms/sdk/proxy';
import locales from './composecms/locales.json';
import sites from './composecms/sites.json';

const proxies = defineProxy(new SiteProxy(sites), new LocaleProxy(locales));

export function proxy(request: NextRequest) {
  return proxies.exec(request);
}

export const config = {
  /*
   * Match all paths except for:
   * 1. API route handlers
   * 2. /_next (Next.js internals)
   * 3. /healthz (Health check)
   * 4. all root files inside /public
   */
  matcher: [
    '/',
    '/((?!api/|\\.well-known/|sitemap|robots|llms|_next/|healthz||-/|favicon.ico||ai/).*)',
  ],
};
