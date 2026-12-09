import { GetPageDocument } from '@/graphql/edge/getPage.generated';
import { GetAuthoringPageDocument } from '@/graphql/authoring/getAuthoringPage.generated';
import { Page, RenderingRegistry } from '@/types';
import { ApolloClient, HttpLink, InMemoryCache } from '@apollo/client';

export interface ComposeCMSClientOptions {
  endpoint: string;
  authoringEndpoint?: string;
  renderingRegistry: RenderingRegistry;
  sites: readonly ComposeCMSSite[];
  locales: readonly ComposeCMSLocale[];
}

export interface ComposeCMSSite {
  id: string;
  node: {
    name: string;
    displayName: string;
  };
  defaultLocale: ComposeCMSLocale;
  rootNode?: {
    id: string;
    name: string;
    displayName: string;
    path: string;
  };
}

export interface ComposeCMSLocale {
  id: string;
  code: string;
  name: string;
  languageId: string;
  language: {
    code: string;
    name: string;
  };
}

export class ComposeCMSClient {
  private readonly endpoint: string;
  private readonly client: ApolloClient;
  private readonly authoringClient?: ApolloClient;
  readonly sites: readonly ComposeCMSSite[];
  readonly locales: readonly ComposeCMSLocale[];
  readonly registry: RenderingRegistry;

  constructor(options: ComposeCMSClientOptions) {
    this.endpoint = options.endpoint;
    this.sites = options.sites;
    this.locales = options.locales;
    this.registry = options.renderingRegistry;
    this.client = new ApolloClient({
      cache: new InMemoryCache(),
      link: new HttpLink({
        uri: this.endpoint,
      }),
    });
    this.authoringClient = options.authoringEndpoint
      ? new ApolloClient({
          cache: new InMemoryCache(),
          link: new HttpLink({
            uri: options.authoringEndpoint,
          }),
        })
      : undefined;
  }

  async getPage(
    path: string,
    isEditorMode = false,
    siteName?: string,
  ): Promise<Page | null> {
    path = path.endsWith('/') ? path.slice(0, -1) : path;
    const site = siteName
      ? this.sites.find(({ node }) => node.name === siteName)
      : this.sites[0];
    if (!site) {
      throw new Error(
        siteName
          ? `Site "${siteName}" does not match a configured site.`
          : 'No sites are configured for ComposeCMSClient.',
      );
    }
    const resolvedPath = `/root/content/collection/${site.node.name}/home/home${path.trim()}`;

    if (isEditorMode) {
      if (!this.authoringClient) {
        throw new Error('authoringEndpoint is required to fetch pages in editor mode.');
      }

      const { data, error } = await this.authoringClient.query({
        query: GetAuthoringPageDocument,
        variables: {
          path: resolvedPath,
        },
        fetchPolicy: 'no-cache',
      });

      if (error) {
        throw Error(error.message);
      }

      return data?.item?.page ?? null;
    }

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
