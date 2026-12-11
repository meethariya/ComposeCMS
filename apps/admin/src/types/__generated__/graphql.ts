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
  PageJSON: { input: unknown; output: unknown; }
  PresentationJSON: { input: Presentation; output: Presentation; }
  UUID: { input: string; output: string; }
  Void: { input: unknown; output: unknown; }
};

export type CopyPlacementInput = {
  itemId: Scalars['UUID']['input'];
  order: PlacementOrder;
  placeholderKey: Scalars['String']['input'];
};

export type CreateFieldTypeInput = {
  description?: InputMaybe<Scalars['String']['input']>;
  displayName?: InputMaybe<Scalars['String']['input']>;
  name: Scalars['String']['input'];
  storageType: StorageType;
};

export type CreateLanguageInput = {
  code: Scalars['String']['input'];
  name: Scalars['String']['input'];
  nativeName?: InputMaybe<Scalars['String']['input']>;
};

export type CreateLayoutInput = {
  node: CreateNodeInput;
};

export type CreateLocaleInput = {
  code: Scalars['String']['input'];
  languageId: Scalars['UUID']['input'];
  name: Scalars['String']['input'];
};

export type CreateMediaInput = {
  assetId: Scalars['String']['input'];
  height: Scalars['Int']['input'];
  node: CreateNodeInput;
  publicId: Scalars['String']['input'];
  secureUrl: Scalars['String']['input'];
  version: Scalars['Int']['input'];
  width: Scalars['Int']['input'];
};

export type CreateNodeInput = {
  description?: InputMaybe<Scalars['String']['input']>;
  displayName?: InputMaybe<Scalars['String']['input']>;
  name: Scalars['String']['input'];
  nodeType?: InputMaybe<NodeType>;
  parentId?: InputMaybe<Scalars['UUID']['input']>;
  sortOrder?: InputMaybe<Scalars['Int']['input']>;
};

export type CreatePlaceholderInput = {
  key: Scalars['String']['input'];
  node: CreateNodeInput;
};

export type CreatePlacementInput = {
  datasourceId?: InputMaybe<Scalars['UUID']['input']>;
  itemId: Scalars['UUID']['input'];
  order: PlacementOrder;
  placeholderKey: Scalars['String']['input'];
  renderingId: Scalars['UUID']['input'];
};

export type CreateRenderingInput = {
  componentName: Scalars['String']['input'];
  datasourceTemplateId?: InputMaybe<Scalars['UUID']['input']>;
  node: CreateNodeInput;
  parametersTemplateId?: InputMaybe<Scalars['UUID']['input']>;
};

export type CreateSecretInput = {
  key: Scalars['String']['input'];
  value?: InputMaybe<Scalars['String']['input']>;
};

export type CreateSiteInput = {
  defaultLocaleId: Scalars['UUID']['input'];
  domain: Scalars['String']['input'];
  node: CreateNodeInput;
};

export type CreateTemplateFieldInput = {
  defaultValue?: InputMaybe<Scalars['JSON']['input']>;
  fieldTypeId: Scalars['UUID']['input'];
  isRequired?: InputMaybe<Scalars['Boolean']['input']>;
  isShared?: InputMaybe<Scalars['Boolean']['input']>;
  isUnversioned?: InputMaybe<Scalars['Boolean']['input']>;
  maxLength?: InputMaybe<Scalars['Int']['input']>;
  maxValue?: InputMaybe<Scalars['Int']['input']>;
  minLength?: InputMaybe<Scalars['Int']['input']>;
  minValue?: InputMaybe<Scalars['Int']['input']>;
  node: CreateNodeInput;
  regex?: InputMaybe<Scalars['String']['input']>;
  source?: InputMaybe<Scalars['String']['input']>;
};

export type FieldType = {
  __typename: 'FieldType';
  description?: Maybe<Scalars['String']['output']>;
  displayName: Scalars['String']['output'];
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  storageType: StorageType;
};

export type Item = {
  __typename: 'Item';
  createdAt: Scalars['DateTime']['output'];
  groups: Array<ItemFieldGroup>;
  id: Scalars['UUID']['output'];
  layout?: Maybe<Layout>;
  node: Node;
  nodeId: Scalars['UUID']['output'];
  page?: Maybe<Scalars['PageJSON']['output']>;
  presentation?: Maybe<Scalars['PresentationJSON']['output']>;
  publishedAt?: Maybe<Scalars['DateTime']['output']>;
  template: Template;
  templateId: Scalars['UUID']['output'];
  updatedAt: Scalars['DateTime']['output'];
};

export type ItemField = {
  __typename: 'ItemField';
  createdAt?: Maybe<Scalars['DateTime']['output']>;
  id?: Maybe<Scalars['UUID']['output']>;
  itemId: Scalars['UUID']['output'];
  templateField: TemplateField;
  templateFieldId: Scalars['UUID']['output'];
  updatedAt?: Maybe<Scalars['DateTime']['output']>;
  value?: Maybe<Scalars['JSON']['output']>;
};

export type ItemFieldGroup = {
  __typename: 'ItemFieldGroup';
  fields: Array<ItemField>;
  node: Node;
};

export type ItemFieldInput = {
  itemId: Scalars['UUID']['input'];
  templateFieldId: Scalars['UUID']['input'];
  value?: InputMaybe<Scalars['JSON']['input']>;
};

export type ItemInput = {
  node: CreateNodeInput;
  templateId: Scalars['UUID']['input'];
};

export type Language = {
  __typename: 'Language';
  code: Scalars['String']['output'];
  createdAt: Scalars['DateTime']['output'];
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  nativeName?: Maybe<Scalars['String']['output']>;
  updatedAt: Scalars['DateTime']['output'];
};

export type Layout = {
  __typename: 'Layout';
  createdAt: Scalars['DateTime']['output'];
  id: Scalars['UUID']['output'];
  node: Node;
  nodeId: Scalars['UUID']['output'];
  placeholders: Array<Placeholder>;
  updatedAt: Scalars['DateTime']['output'];
};

export type Locale = {
  __typename: 'Locale';
  code: Scalars['String']['output'];
  createdAt: Scalars['DateTime']['output'];
  id: Scalars['UUID']['output'];
  language: Language;
  languageId: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  updatedAt: Scalars['DateTime']['output'];
};

export type Media = {
  __typename: 'Media';
  assetId: Scalars['String']['output'];
  createdAt: Scalars['DateTime']['output'];
  id: Scalars['UUID']['output'];
  node: Node;
  publicId: Scalars['String']['output'];
  secureUrl: Scalars['String']['output'];
  updatedAt: Scalars['DateTime']['output'];
  version: Scalars['Int']['output'];
};

export type Mutation = {
  __typename: 'Mutation';
  addLocale: Site;
  copyNode: Node;
  copyPlacement: Placement;
  createFieldType: FieldType;
  createItem: Item;
  createItemField: ItemField;
  createLanguage: Language;
  createLayout: Layout;
  createLocale: Locale;
  createMedia: Media;
  createMediaUploadSignature: UploadSignature;
  createNode: Node;
  createPlaceholder: Placeholder;
  createPlacement: Placement;
  createRendering: Rendering;
  createSecret: Secret;
  createSite: Site;
  createTemplate: Template;
  createTemplateField: TemplateField;
  deleteFieldType: Scalars['Boolean']['output'];
  deleteItem: Scalars['Boolean']['output'];
  deleteLanguage: Scalars['Boolean']['output'];
  deleteLayout: Scalars['Boolean']['output'];
  deleteLocale: Scalars['Boolean']['output'];
  deleteMedia: Scalars['Boolean']['output'];
  deleteNode: Scalars['Boolean']['output'];
  deletePlaceholder: Scalars['Boolean']['output'];
  deletePlacement: Scalars['Boolean']['output'];
  deleteRendering: Scalars['Boolean']['output'];
  deleteSecret: Scalars['Boolean']['output'];
  deleteSite: Scalars['Boolean']['output'];
  deleteTemplate: Scalars['Boolean']['output'];
  deleteTemplateField: Scalars['Boolean']['output'];
  moveNode: Node;
  publish: PublishJob;
  removeLocale?: Maybe<Scalars['Void']['output']>;
  requestEditorToken?: Maybe<Scalars['String']['output']>;
  templateDesigner: Template;
  updateFieldType?: Maybe<FieldType>;
  updateItem?: Maybe<Item>;
  updateItemField?: Maybe<ItemField>;
  updateLanguage?: Maybe<Language>;
  updateLayout?: Maybe<Layout>;
  updateLocale?: Maybe<Locale>;
  updateMedia: Media;
  updateMediaUploadSignature: UploadSignature;
  updateNode?: Maybe<Node>;
  updatePlaceholder?: Maybe<Placeholder>;
  updatePlacement?: Maybe<Placement>;
  updateRendering?: Maybe<Rendering>;
  updateSecret?: Maybe<Secret>;
  updateSite: Site;
  updateTemplate?: Maybe<Template>;
  updateTemplateField?: Maybe<TemplateField>;
};


export type MutationAddLocaleArgs = {
  localeId: Scalars['UUID']['input'];
  siteId: Scalars['UUID']['input'];
};


export type MutationCopyNodeArgs = {
  nodeId: Scalars['UUID']['input'];
  parentId: Scalars['UUID']['input'];
};


export type MutationCopyPlacementArgs = {
  id: Scalars['UUID']['input'];
  input: CopyPlacementInput;
};


export type MutationCreateFieldTypeArgs = {
  input: CreateFieldTypeInput;
};


export type MutationCreateItemArgs = {
  input: ItemInput;
};


export type MutationCreateItemFieldArgs = {
  input: ItemFieldInput;
};


export type MutationCreateLanguageArgs = {
  input: CreateLanguageInput;
};


export type MutationCreateLayoutArgs = {
  input: CreateLayoutInput;
};


export type MutationCreateLocaleArgs = {
  input: CreateLocaleInput;
};


export type MutationCreateMediaArgs = {
  input: CreateMediaInput;
};


export type MutationCreateNodeArgs = {
  input: CreateNodeInput;
};


export type MutationCreatePlaceholderArgs = {
  input: CreatePlaceholderInput;
};


export type MutationCreatePlacementArgs = {
  input: CreatePlacementInput;
};


export type MutationCreateRenderingArgs = {
  input: CreateRenderingInput;
};


export type MutationCreateSecretArgs = {
  input: CreateSecretInput;
};


export type MutationCreateSiteArgs = {
  input: CreateSiteInput;
};


export type MutationCreateTemplateArgs = {
  input: CreateNodeInput;
};


export type MutationCreateTemplateFieldArgs = {
  input: CreateTemplateFieldInput;
};


export type MutationDeleteFieldTypeArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteItemArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteLanguageArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteLayoutArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteLocaleArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteMediaArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteNodeArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeletePlaceholderArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeletePlacementArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteRenderingArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteSecretArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  key?: InputMaybe<Scalars['String']['input']>;
};


export type MutationDeleteSiteArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteTemplateArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationDeleteTemplateFieldArgs = {
  id: Scalars['UUID']['input'];
};


export type MutationMoveNodeArgs = {
  nodeId: Scalars['UUID']['input'];
  parentId: Scalars['UUID']['input'];
};


export type MutationPublishArgs = {
  input: PublishItemInput;
};


export type MutationRemoveLocaleArgs = {
  localeId: Scalars['UUID']['input'];
  siteId: Scalars['UUID']['input'];
};


export type MutationRequestEditorTokenArgs = {
  audience: Scalars['String']['input'];
  secret: Scalars['String']['input'];
};


export type MutationTemplateDesignerArgs = {
  input: TemplateDesignerInput;
};


export type MutationUpdateFieldTypeArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateFieldTypeInput;
};


export type MutationUpdateItemArgs = {
  input: UpdateItemInput;
  itemNodeId: Scalars['UUID']['input'];
};


export type MutationUpdateItemFieldArgs = {
  id: Scalars['UUID']['input'];
  input: ItemFieldInput;
};


export type MutationUpdateLanguageArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateLanguageInput;
};


export type MutationUpdateLayoutArgs = {
  input: UpdateLayoutInput;
  layoutNodeId: Scalars['UUID']['input'];
};


export type MutationUpdateLocaleArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateLocaleInput;
};


export type MutationUpdateMediaArgs = {
  input: UpdateMediaInput;
};


export type MutationUpdateMediaUploadSignatureArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
};


export type MutationUpdateNodeArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateNodeInput;
};


export type MutationUpdatePlaceholderArgs = {
  input: UpdatePlaceholderInput;
  placeholderNodeId: Scalars['UUID']['input'];
};


export type MutationUpdatePlacementArgs = {
  id: Scalars['UUID']['input'];
  input: UpdatePlacementInput;
};


export type MutationUpdateRenderingArgs = {
  input: UpdateRenderingInput;
  renderingNodeId: Scalars['UUID']['input'];
};


export type MutationUpdateSecretArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateSecretInput;
};


export type MutationUpdateSiteArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateSiteInput;
};


export type MutationUpdateTemplateArgs = {
  id: Scalars['UUID']['input'];
  input: UpdateTemplateInput;
};


export type MutationUpdateTemplateFieldArgs = {
  input: UpdateTemplateFieldInput;
};

export type Node = {
  __typename: 'Node';
  children: Array<Node>;
  createdAt: Scalars['DateTime']['output'];
  description?: Maybe<Scalars['String']['output']>;
  displayName: Scalars['String']['output'];
  hasChildren: Scalars['Boolean']['output'];
  id: Scalars['UUID']['output'];
  name: Scalars['String']['output'];
  nodeType: NodeType;
  parent?: Maybe<Node>;
  parentId?: Maybe<Scalars['UUID']['output']>;
  path: Scalars['String']['output'];
  sortOrder: Scalars['Int']['output'];
  updatedAt: Scalars['DateTime']['output'];
};

export type NodeType =
  | 'FOLDER'
  | 'ITEM'
  | 'LAYOUT'
  | 'MEDIA'
  | 'PLACEHOLDER'
  | 'RENDERING'
  | 'SITE'
  | 'TEMPLATE'
  | 'TEMPLATE_FIELD'
  | 'TEMPLATE_FIELD_GROUP';

export type Placeholder = {
  __typename: 'Placeholder';
  allowedRenderings: Array<Rendering>;
  createdAt: Scalars['DateTime']['output'];
  id: Scalars['UUID']['output'];
  key: Scalars['String']['output'];
  node: Node;
  nodeId: Scalars['UUID']['output'];
  updatedAt: Scalars['DateTime']['output'];
};

export type Placement = {
  __typename: 'Placement';
  createdAt: Scalars['DateTime']['output'];
  datasource?: Maybe<Item>;
  datasourceId?: Maybe<Scalars['UUID']['output']>;
  id: Scalars['UUID']['output'];
  item: Item;
  itemId: Scalars['UUID']['output'];
  params?: Maybe<Scalars['JSON']['output']>;
  placeholderKey: Scalars['String']['output'];
  rendering: Rendering;
  renderingId: Scalars['UUID']['output'];
  sortOrder: Scalars['Int']['output'];
  updatedAt: Scalars['DateTime']['output'];
};

export type PlacementOrder = {
  anchorPlacement?: InputMaybe<Scalars['UUID']['input']>;
  position: PlacementPosition;
};

export type PlacementPosition =
  | 'AFTER'
  | 'FIRST'
  | 'LAST';

export type Presentation = {
  __typename: 'Presentation';
  placeholders: Array<PresentationPlaceholder>;
};

export type PresentationPlaceholder = {
  __typename: 'PresentationPlaceholder';
  id: Scalars['UUID']['output'];
  key: Scalars['String']['output'];
  placements: Array<PresentationPlacement>;
};

export type PresentationPlacement = {
  __typename: 'PresentationPlacement';
  datasource?: Maybe<PresentationPlacementDatasource>;
  id: Scalars['UUID']['output'];
  params?: Maybe<Scalars['JSON']['output']>;
  placeholders: Array<PresentationPlaceholder>;
  rendering: PresentationRendering;
};

export type PresentationPlacementDatasource = {
  __typename: 'PresentationPlacementDatasource';
  displayName: Scalars['String']['output'];
  id: Scalars['UUID']['output'];
  nodeId: Scalars['UUID']['output'];
  path: Scalars['String']['output'];
};

export type PresentationRendering = {
  __typename: 'PresentationRendering';
  componentName: Scalars['String']['output'];
  datasourceTemplateId?: Maybe<Scalars['UUID']['output']>;
  id: Scalars['UUID']['output'];
  nodeId: Scalars['UUID']['output'];
  parametersTemplateId?: Maybe<Scalars['UUID']['output']>;
};

export type PublishItemInput = {
  includeChildren?: Scalars['Boolean']['input'];
  includeDatasources?: Scalars['Boolean']['input'];
  itemId?: InputMaybe<Scalars['UUID']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};

export type PublishJob = {
  __typename: 'PublishJob';
  batchId?: Maybe<Scalars['UUID']['output']>;
  completedAt?: Maybe<Scalars['DateTime']['output']>;
  createdAt: Scalars['DateTime']['output'];
  error?: Maybe<Scalars['String']['output']>;
  id: Scalars['UUID']['output'];
  includeDatasources: Scalars['Boolean']['output'];
  item: Item;
  itemId: Scalars['UUID']['output'];
  startedAt?: Maybe<Scalars['DateTime']['output']>;
  status: PublishStatus;
  updatedAt: Scalars['DateTime']['output'];
};

export type PublishJobFilterInput = {
  includeDatasources?: InputMaybe<Scalars['Boolean']['input']>;
  searchText?: InputMaybe<Scalars['String']['input']>;
  status?: InputMaybe<PublishStatus>;
};

export type PublishJobPageInfo = {
  __typename: 'PublishJobPageInfo';
  endCursor?: Maybe<Scalars['String']['output']>;
  hasNextPage: Scalars['Boolean']['output'];
};

export type PublishJobPaginationInput = {
  endCursor?: InputMaybe<Scalars['String']['input']>;
  rowsPerPage?: Scalars['Int']['input'];
};

export type PublishJobQueryInput = {
  filter?: InputMaybe<PublishJobFilterInput>;
  pagination?: InputMaybe<PublishJobPaginationInput>;
  sort?: InputMaybe<PublishJobSortInput>;
};

export type PublishJobSortField =
  | 'CREATED_AT'
  | 'DATASOURCE'
  | 'STATUS';

export type PublishJobSortInput = {
  descending?: Scalars['Boolean']['input'];
  field?: InputMaybe<PublishJobSortField>;
};

export type PublishJobs = {
  __typename: 'PublishJobs';
  pageInfo: PublishJobPageInfo;
  results: Array<PublishJob>;
  totalCount: Scalars['Int']['output'];
};

export type PublishStatus =
  | 'COMPLETED'
  | 'FAILED'
  | 'QUEUED'
  | 'RUNNING';

export type Query = {
  __typename: 'Query';
  fieldType?: Maybe<FieldType>;
  fieldTypes: Array<FieldType>;
  getValidDatasourceItems?: Maybe<Array<Item>>;
  item?: Maybe<Item>;
  itemField?: Maybe<ItemField>;
  language?: Maybe<Language>;
  languages: Array<Language>;
  layout?: Maybe<Layout>;
  layouts: Array<Layout>;
  locale?: Maybe<Locale>;
  locales: Array<Locale>;
  media?: Maybe<Media>;
  node?: Maybe<Node>;
  nodes: Array<Node>;
  placeholder?: Maybe<Placeholder>;
  placement?: Maybe<Placement>;
  placementsOfItem: Array<Placement>;
  placementsOfItemAndPlaceholder: Array<Placement>;
  publishJob?: Maybe<PublishJob>;
  publishJobs: PublishJobs;
  rendering?: Maybe<Rendering>;
  renderings: Array<Rendering>;
  secret?: Maybe<Secret>;
  secrets: Array<Secret>;
  site?: Maybe<Site>;
  sites: Array<Site>;
  template?: Maybe<Template>;
  templateField?: Maybe<TemplateField>;
};


export type QueryFieldTypeArgs = {
  id: Scalars['UUID']['input'];
};


export type QueryGetValidDatasourceItemsArgs = {
  nodeId: Scalars['UUID']['input'];
};


export type QueryItemArgs = {
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryItemFieldArgs = {
  id: Scalars['UUID']['input'];
};


export type QueryLanguageArgs = {
  code?: InputMaybe<Scalars['String']['input']>;
  id?: InputMaybe<Scalars['UUID']['input']>;
};


export type QueryLayoutArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryLayoutsArgs = {
  ids?: InputMaybe<Array<Scalars['UUID']['input']>>;
  nodeIds?: InputMaybe<Array<Scalars['UUID']['input']>>;
  paths?: InputMaybe<Array<Scalars['String']['input']>>;
};


export type QueryLocaleArgs = {
  code?: InputMaybe<Scalars['String']['input']>;
  id?: InputMaybe<Scalars['UUID']['input']>;
};


export type QueryMediaArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryNodeArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryNodesArgs = {
  ids?: InputMaybe<Array<Scalars['UUID']['input']>>;
  paths?: InputMaybe<Array<Scalars['String']['input']>>;
};


export type QueryPlaceholderArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  key?: InputMaybe<Scalars['String']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryPlacementArgs = {
  id: Scalars['UUID']['input'];
};


export type QueryPlacementsOfItemArgs = {
  itemId: Scalars['UUID']['input'];
};


export type QueryPlacementsOfItemAndPlaceholderArgs = {
  itemId: Scalars['UUID']['input'];
  placeholderKey: Scalars['String']['input'];
};


export type QueryPublishJobArgs = {
  id: Scalars['UUID']['input'];
};


export type QueryPublishJobsArgs = {
  input: PublishJobQueryInput;
};


export type QueryRenderingArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryRenderingsArgs = {
  ids?: InputMaybe<Array<Scalars['UUID']['input']>>;
  nodeIds?: InputMaybe<Array<Scalars['UUID']['input']>>;
  paths?: InputMaybe<Array<Scalars['String']['input']>>;
};


export type QuerySecretArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  key?: InputMaybe<Scalars['String']['input']>;
};


export type QuerySiteArgs = {
  id?: InputMaybe<Scalars['UUID']['input']>;
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
};


export type QueryTemplateArgs = {
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
  templateId?: InputMaybe<Scalars['UUID']['input']>;
};


export type QueryTemplateFieldArgs = {
  nodeId?: InputMaybe<Scalars['UUID']['input']>;
  path?: InputMaybe<Scalars['String']['input']>;
  templateFieldId?: InputMaybe<Scalars['UUID']['input']>;
};

export type Rendering = {
  __typename: 'Rendering';
  componentName: Scalars['String']['output'];
  createdAt: Scalars['DateTime']['output'];
  datasourceTemplate?: Maybe<Template>;
  datasourceTemplateId?: Maybe<Scalars['UUID']['output']>;
  id: Scalars['UUID']['output'];
  node: Node;
  nodeId: Scalars['UUID']['output'];
  parametersTemplate?: Maybe<Template>;
  parametersTemplateId?: Maybe<Scalars['UUID']['output']>;
  placeholders: Array<Placeholder>;
  updatedAt: Scalars['DateTime']['output'];
};

export type Secret = {
  __typename: 'Secret';
  createdAt: Scalars['DateTime']['output'];
  id: Scalars['UUID']['output'];
  key: Scalars['String']['output'];
  updatedAt: Scalars['DateTime']['output'];
  value: Scalars['String']['output'];
};

export type Site = {
  __typename: 'Site';
  createdAt: Scalars['DateTime']['output'];
  defaultLocale: Locale;
  defaultLocaleId: Scalars['UUID']['output'];
  domain: Scalars['String']['output'];
  id: Scalars['UUID']['output'];
  locales: Array<Locale>;
  node: Node;
  nodeId: Scalars['UUID']['output'];
  rootNode?: Maybe<Node>;
  rootNodeId?: Maybe<Scalars['UUID']['output']>;
  updatedAt: Scalars['DateTime']['output'];
};

export type StorageType =
  | 'BOOLEAN'
  | 'DATETIME'
  | 'FLOAT'
  | 'INTEGER'
  | 'JSON'
  | 'STRING'
  | 'UUID';

export type Template = {
  __typename: 'Template';
  baseTemplates: Array<Template>;
  createdAt: Scalars['DateTime']['output'];
  effectiveGroups: Array<TemplateFieldGroup>;
  groups: Array<TemplateFieldGroup>;
  id: Scalars['UUID']['output'];
  layout?: Maybe<Layout>;
  layoutId?: Maybe<Scalars['UUID']['output']>;
  node: Node;
  updatedAt: Scalars['DateTime']['output'];
};

export type TemplateDesignerFieldInput = {
  fieldTypeId: Scalars['UUID']['input'];
  id?: InputMaybe<Scalars['UUID']['input']>;
  isShared: Scalars['Boolean']['input'];
  isUnversioned: Scalars['Boolean']['input'];
  name: Scalars['String']['input'];
  source?: InputMaybe<Scalars['String']['input']>;
};

export type TemplateDesignerGroupInput = {
  fields: Array<TemplateDesignerFieldInput>;
  id?: InputMaybe<Scalars['UUID']['input']>;
  name: Scalars['String']['input'];
};

export type TemplateDesignerInput = {
  groups: Array<TemplateDesignerGroupInput>;
  templateId: Scalars['UUID']['input'];
};

export type TemplateField = {
  __typename: 'TemplateField';
  createdAt: Scalars['DateTime']['output'];
  defaultValue?: Maybe<Scalars['JSON']['output']>;
  fieldType: FieldType;
  id: Scalars['UUID']['output'];
  isRequired: Scalars['Boolean']['output'];
  isShared: Scalars['Boolean']['output'];
  isUnversioned: Scalars['Boolean']['output'];
  maxLength?: Maybe<Scalars['Int']['output']>;
  maxValue?: Maybe<Scalars['Int']['output']>;
  minLength?: Maybe<Scalars['Int']['output']>;
  minValue?: Maybe<Scalars['Int']['output']>;
  node: Node;
  regex?: Maybe<Scalars['String']['output']>;
  source?: Maybe<Scalars['String']['output']>;
  updatedAt: Scalars['DateTime']['output'];
};

export type TemplateFieldGroup = {
  __typename: 'TemplateFieldGroup';
  fields: Array<TemplateField>;
  node: Node;
};

export type UpdateFieldTypeInput = {
  description?: InputMaybe<Scalars['String']['input']>;
  displayName?: InputMaybe<Scalars['String']['input']>;
  name?: InputMaybe<Scalars['String']['input']>;
  storageType?: InputMaybe<StorageType>;
};

export type UpdateItemFieldInput = {
  templateFieldId: Scalars['UUID']['input'];
  value?: InputMaybe<Scalars['JSON']['input']>;
};

export type UpdateItemInput = {
  fields?: InputMaybe<Array<UpdateItemFieldInput>>;
  node?: InputMaybe<UpdateNodeInput>;
};

export type UpdateLanguageInput = {
  code?: InputMaybe<Scalars['String']['input']>;
  name?: InputMaybe<Scalars['String']['input']>;
  nativeName?: InputMaybe<Scalars['String']['input']>;
};

export type UpdateLayoutInput = {
  node?: InputMaybe<UpdateNodeInput>;
  placeholderIds?: InputMaybe<Array<Scalars['UUID']['input']>>;
};

export type UpdateLocaleInput = {
  code?: InputMaybe<Scalars['String']['input']>;
  languageId?: InputMaybe<Scalars['UUID']['input']>;
  name?: InputMaybe<Scalars['String']['input']>;
};

export type UpdateMediaInput = {
  assetId?: InputMaybe<Scalars['String']['input']>;
  height?: InputMaybe<Scalars['Int']['input']>;
  id: Scalars['UUID']['input'];
  node?: InputMaybe<UpdateNodeInput>;
  publicId?: InputMaybe<Scalars['String']['input']>;
  secureUrl?: InputMaybe<Scalars['String']['input']>;
  version?: InputMaybe<Scalars['Int']['input']>;
  width?: InputMaybe<Scalars['Int']['input']>;
};

export type UpdateNodeInput = {
  description?: InputMaybe<Scalars['String']['input']>;
  displayName?: InputMaybe<Scalars['String']['input']>;
  name?: InputMaybe<Scalars['String']['input']>;
  sortOrder?: InputMaybe<Scalars['Int']['input']>;
};

export type UpdatePlaceholderInput = {
  allowedRenderingIds?: InputMaybe<Array<Scalars['UUID']['input']>>;
  key?: InputMaybe<Scalars['String']['input']>;
  node?: InputMaybe<UpdateNodeInput>;
};

export type UpdatePlacementInput = {
  datasourceId?: InputMaybe<Scalars['UUID']['input']>;
  itemId?: InputMaybe<Scalars['UUID']['input']>;
  order?: InputMaybe<PlacementOrder>;
  placeholderKey?: InputMaybe<Scalars['String']['input']>;
  renderingId?: InputMaybe<Scalars['UUID']['input']>;
};

export type UpdateRenderingInput = {
  componentName?: InputMaybe<Scalars['String']['input']>;
  datasourceTemplateId?: InputMaybe<Scalars['UUID']['input']>;
  node?: InputMaybe<UpdateNodeInput>;
  parametersTemplateId?: InputMaybe<Scalars['UUID']['input']>;
  placeholderIds?: InputMaybe<Array<Scalars['UUID']['input']>>;
};

export type UpdateSecretInput = {
  key?: InputMaybe<Scalars['String']['input']>;
  value?: InputMaybe<Scalars['String']['input']>;
};

export type UpdateSiteInput = {
  defaultLocaleId?: InputMaybe<Scalars['UUID']['input']>;
  domain?: InputMaybe<Scalars['String']['input']>;
  node?: InputMaybe<UpdateNodeInput>;
  rootNodeId?: InputMaybe<Scalars['UUID']['input']>;
};

export type UpdateTemplateFieldInput = {
  defaultValue?: InputMaybe<Scalars['JSON']['input']>;
  fieldTypeId?: InputMaybe<Scalars['UUID']['input']>;
  id?: InputMaybe<Scalars['UUID']['input']>;
  isRequired?: InputMaybe<Scalars['Boolean']['input']>;
  isShared?: InputMaybe<Scalars['Boolean']['input']>;
  isUnversioned?: InputMaybe<Scalars['Boolean']['input']>;
  maxLength?: InputMaybe<Scalars['Int']['input']>;
  maxValue?: InputMaybe<Scalars['Int']['input']>;
  minLength?: InputMaybe<Scalars['Int']['input']>;
  minValue?: InputMaybe<Scalars['Int']['input']>;
  node?: InputMaybe<UpdateNodeInput>;
  regex?: InputMaybe<Scalars['String']['input']>;
  source?: InputMaybe<Scalars['String']['input']>;
};

export type UpdateTemplateInput = {
  baseTemplates?: InputMaybe<Array<Scalars['UUID']['input']>>;
  layoutId?: InputMaybe<Scalars['UUID']['input']>;
  node?: InputMaybe<UpdateNodeInput>;
};

export type UploadSignature = {
  __typename: 'UploadSignature';
  apiKey: Scalars['String']['output'];
  cloudName: Scalars['String']['output'];
  folder: Scalars['String']['output'];
  signature: Scalars['String']['output'];
  timestamp: Scalars['Int']['output'];
};
