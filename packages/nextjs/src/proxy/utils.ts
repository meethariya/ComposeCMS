import { NextResponse } from 'next/server';

export type ProxySite = {
  domain: string;
  node: {
    name: string;
  };
};

export interface ProxyRequest {
  url: string;
  headers: Headers;
  nextUrl: {
    hostname: string;
    href: string;
  };
}

export interface RequestProxy {
  exec(request: ProxyRequest, response: Response): Response;
}

export function defineProxy(...proxies: readonly RequestProxy[]) {
  return {
    exec(request: ProxyRequest): Response {
      return proxies.reduce<Response>(
        (response, proxy) => proxy.exec(request, response),
        NextResponse.next(),
      );
    },
  };
}

export function getCurrentUrl(request: ProxyRequest, response: Response): URL {
  const rewriteUrl = response.headers.get('x-middleware-rewrite');
  return rewriteUrl ? new URL(rewriteUrl, request.url) : new URL(request.nextUrl.href);
}

export function rewriteResponse(response: Response, url: URL): Response {
  const headers = new Headers(response.headers);
  headers.delete('x-middleware-next');
  return NextResponse.rewrite(url, { headers });
}

export function getPathSegments(url: URL): string[] {
  return url.pathname.split('/').filter(Boolean);
}

export function setPathSegments(url: URL, segments: readonly string[]): void {
  url.pathname = `/${segments.join('/')}`;
}
