import { NextResponse, type NextRequest } from 'next/server';

export function proxy(request: NextRequest) {
  const url = request.nextUrl.clone();
  const { pathname } = url;

  // Check if the URL starts with /root
  if (pathname.startsWith('/root')) {
    // Remove '/root' from the pathname (e.g., /root/dashboard becomes /dashboard)
    // If it's just /root or /root/, map it to the homepage /
    const newPathname = pathname.replace(/^\/root/, '') || '/';

    url.pathname = newPathname;

    // Rewrite internally so the browser URL stays unchanged
    return NextResponse.rewrite(url);
  }

  return NextResponse.next();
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
