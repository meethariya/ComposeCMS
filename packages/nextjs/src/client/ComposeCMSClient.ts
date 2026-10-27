import { GetPageDocument } from '@/graphql/documents/getPage.generated';
import { Page } from '@/types';
import { ApolloClient, HttpLink, InMemoryCache } from '@apollo/client';

export interface ComposeCMSClientOptions {
  endpoint: string;
}

export class ComposeCMSClient {
  private readonly endpoint: string;
  private readonly client: ApolloClient;

  constructor(options: ComposeCMSClientOptions) {
    this.endpoint = options.endpoint;
    this.client = new ApolloClient({
      cache: new InMemoryCache(),
      link: new HttpLink({
        uri: options.endpoint,
      }),
    });
  }

  async getPage(path: string): Promise<Page | null> {
    const resolvedPath = `/root/items${path.trim()}`;

    const { data, error } = await this.client.query({
      query: GetPageDocument,
      variables: {
        path: resolvedPath,
      },
      fetchPolicy: 'no-cache',
    });

    if (error) {
      throw Error(error.message);
    }

    if (!data || !data.layout) return null;

    return data.layout;
  }
}
