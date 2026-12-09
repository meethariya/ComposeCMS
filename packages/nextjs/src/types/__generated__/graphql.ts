export type Maybe<T> = T | null;
export type InputMaybe<T> = Maybe<T>;
/** All built-in and custom scalars, mapped to their actual values */
export type Scalars = {
  ID: { input: string; output: string; }
  String: { input: string; output: string; }
  Boolean: { input: boolean; output: boolean; }
  Int: { input: number; output: number; }
  Float: { input: number; output: number; }
  DateTime: { input: string; output: string; }
  JSON: { input: JSON; output: JSON; }
  PageJSON: { input: Page; output: Page; }
  UUID: { input: string; output: string; }
};

export type Component = {
  datasource?: Maybe<ItemDatasource>;
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  order: Scalars['Int']['output'];
  params?: Maybe<Scalars['JSON']['output']>;
  placeholders: Array<PagePlaceholder>;
};

export type EdgeQuery = {
  layout?: Maybe<Scalars['PageJSON']['output']>;
};


export type EdgeQueryLayoutArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};

export type ItemDatasource = {
  fields: Array<ItemField>;
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  publishedAt?: Maybe<Scalars['DateTime']['output']>;
};

export type ItemField = {
  fieldTypeName: Scalars['String']['output'];
  fieldTypeStorage: StorageType;
  groupName: Scalars['String']['output'];
  id?: Maybe<Scalars['UUID']['output']>;
  name: Scalars['String']['output'];
  value?: Maybe<Scalars['JSON']['output']>;
};

export type Page = {
  context: PageContext;
  placeholders: Array<PagePlaceholder>;
  publishedAt?: Maybe<Scalars['DateTime']['output']>;
  route: PageRoute;
};

export type PageContext = {
  description?: Maybe<Scalars['String']['output']>;
  displayName: Scalars['String']['output'];
  fields: Array<ItemField>;
  id: Scalars['UUID']['output'];
  layoutName: Scalars['String']['output'];
  name: Scalars['String']['output'];
  site: PageSite;
  template: PageTemplate;
};

export type PageLanguage = {
  code: Scalars['String']['output'];
  name: Scalars['String']['output'];
  nativeName?: Maybe<Scalars['String']['output']>;
};

export type PageLocale = {
  code: Scalars['String']['output'];
  language: PageLanguage;
  name: Scalars['String']['output'];
};

export type PagePlaceholder = {
  components: Array<Component>;
  key: Scalars['String']['output'];
};

export type PageRoute = {
  path: Scalars['String']['output'];
};

export type PageSite = {
  defaultLocale: PageLocale;
  description?: Maybe<Scalars['String']['output']>;
  displayName: Scalars['String']['output'];
  domain?: Maybe<Scalars['String']['output']>;
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  nodeId: Scalars['UUID']['output'];
  rootNodeDisplayName?: Maybe<Scalars['String']['output']>;
  rootNodeId?: Maybe<Scalars['UUID']['output']>;
  rootNodeName?: Maybe<Scalars['String']['output']>;
  rootNodePath?: Maybe<Scalars['String']['output']>;
};

export type PageTemplate = {
  displayName: Scalars['String']['output'];
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  path: Scalars['String']['output'];
};

export type StorageType =
  | 'BOOLEAN'
  | 'DATETIME'
  | 'FLOAT'
  | 'INTEGER'
  | 'JSON'
  | 'STRING'
  | 'UUID';
