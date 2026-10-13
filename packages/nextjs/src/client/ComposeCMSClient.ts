import { ApolloClient, HttpLink, InMemoryCache } from '@apollo/client';
import { GetPageDocument } from '../graphql/documents/getPage.generated';

async function getCachedPage(
  endpoint: string,
  headers: Record<string, string> | undefined,
  path: string,
) {
  'use cache';

  const resolvedPath = `/root/items${path.trim()}`;
  const client = new ApolloClient({
    cache: new InMemoryCache(),
    link: new HttpLink({
      uri: endpoint,
      headers,
    }),
  });

  const { data, error } = await client.query({
    query: GetPageDocument,
    variables: {
      path: resolvedPath,
    },
    fetchPolicy: 'no-cache',
  });

  if (error) {
    throw Error(error.message);
  }

  return data?.item;
}

export interface ComposeCMSClientOptions {
  endpoint: string;
  headers?: Record<string, string>;
}

export class ComposeCMSClient {
  private readonly endpoint: string;
  private readonly headers?: Record<string, string>;

  constructor(options: ComposeCMSClientOptions) {
    this.endpoint = options.endpoint;
    this.headers = options.headers;
  }

  async getPage(path: string) {
    return getCachedPage(this.endpoint, this.headers, path);
  }
}
