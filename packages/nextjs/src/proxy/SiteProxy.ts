import {
  getCurrentUrl,
  getPathSegments,
  rewriteResponse,
  setPathSegments,
  type ProxySite,
  type ProxyRequest,
  type RequestProxy,
} from './utils';

function normalizeDomain(domain: string): string {
  const hostname = domain.includes('://')
    ? new URL(domain).hostname
    : new URL(`http://${domain}`).hostname;
  return hostname.toLowerCase().replace(/\.$/, '');
}

export class SiteProxy implements RequestProxy {
  constructor(private readonly sites: readonly ProxySite[]) {}

  exec(request: ProxyRequest, response: Response): Response {
    const hostname = request.nextUrl.hostname.toLowerCase().replace(/\.$/, '');
    const matchingSite = this.sites.find((site) => normalizeDomain(site.domain) === hostname);
    const site = matchingSite ?? this.getDefaultSite();

    const url = getCurrentUrl(request, response);
    const segments = getPathSegments(url);
    if (this.sites.some((configuredSite) => configuredSite.node.name === segments[0])) {
      segments.shift();
    }
    if (segments[0] === 'root') {
      segments.shift();
    }

    setPathSegments(url, [site.node.name, ...segments]);
    return rewriteResponse(response, url);
  }

  private getDefaultSite(): ProxySite {
    const defaultSite = process.env.DEFAULT_SITE;
    if (!defaultSite) {
      throw new Error(
        'No site matches the request domain. Set DEFAULT_SITE to a configured site name.',
      );
    }

    const site = this.sites.find(({ node }) => node.name === defaultSite);
    if (!site) {
      throw new Error(`DEFAULT_SITE "${defaultSite}" does not match a configured site.`);
    }

    return site;
  }
}
