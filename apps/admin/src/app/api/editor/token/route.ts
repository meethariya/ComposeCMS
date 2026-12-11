import { RequestEditorTokenDocument } from '@/graphql/mutations/secretMutations.generated';
import { apolloClient } from '@/utils/ApolloClient';

function normalizeHost(value: string): string {
  const url = new URL(value);

  if (!['http:', 'https:'].includes(url.protocol)) {
    throw new Error('Only HTTP and HTTPS hosts are supported.');
  }

  if (url.username || url.password) {
    throw new Error('Credentials are not allowed in the website host.');
  }

  if (url.pathname !== '/' || url.search || url.hash) {
    throw new Error('Provide a website origin, not a URL path.');
  }

  return url.origin;
}

export async function POST(request: Request) {
  const origin = request.headers.get('origin');

  if (origin !== new URL(request.url).origin) {
    return Response.json({ error: 'Forbidden' }, { status: 403 });
  }

  const secret = process.env.EDITING_SECRET;

  if (!secret) {
    return Response.json({ error: 'Editor authentication is not configured' }, { status: 500 });
  }

  const body: { host?: string } = await request.json();
  if (!body.host) {
    return Response.json({ error: 'Website host is required' }, { status: 400 });
  }
  let audience: string;
  try {
    audience = normalizeHost(body.host);
  } catch {
    return Response.json({ error: 'Invalid website host' }, { status: 400 });
  }

  try {
    const { data } = await apolloClient.mutate({
      mutation: RequestEditorTokenDocument,
      variables: { secret, audience },
    });

    const token = data?.requestEditorToken;

    if (!token) {
      return Response.json({ error: 'Editor authentication failed' }, { status: 401 });
    }

    return Response.json(
      { token },
      {
        headers: {
          'Cache-Control': 'no-store',
        },
      }
    );
  } catch (error) {
    console.error('Editor token request failed:', error);

    return Response.json({ error: 'Unable to generate editor token' }, { status: 502 });
  } finally {
    apolloClient.stop();
  }
}
