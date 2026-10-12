import { ApolloClient, HttpLink, InMemoryCache } from '@apollo/client';
import { GetPageDocument } from '../graphql/documents/getPage.generated';

export interface ComposeCMSClientOptions {
  endpoint: string;
  headers?: Record<string, string>;
}

export class ComposeCMSClient {
  private readonly client: ApolloClient;

  constructor(options: ComposeCMSClientOptions) {
    this.client = new ApolloClient({
      cache: new InMemoryCache(),
      link: new HttpLink({
        uri: options.endpoint,
        headers: options.headers,
      }),
    });
  }

  async getPage(path: string) {
    const { data } = await this.client.query({
      query: GetPageDocument,
      variables: {
        path,
      },
      fetchPolicy: 'no-cache',
    });

    return data?.item;
  }
}
