import type { CodegenConfig } from '@graphql-codegen/cli';

const graphqlUrl = process.env.COMPOSECMS_GRAPHQL_ENDPOINT ?? 'http://localhost:8000/graphql';
const edgeUrl = process.env.COMPOSECMS_EDGE_ENDPOINT ?? 'http://localhost:8000/edge';

const config: CodegenConfig = {
  overwrite: true,

  schema: edgeUrl,

  documents: ['src/**/*.graphql'],

  ignoreNoDocuments: true,

  generates: {
    './src/types/__generated__/graphql.ts': {
      plugins: ['typescript'],
      config: {
        skipTypename: true,
        defaultScalarType: 'unknown',
        enumsAsTypes: true,
        scalars: {
          UUID: 'string',
          DateTime: 'string',
          JSON: 'JSON',
          PageJSON: 'Page',
        },
      },
    },

    './src/': {
      preset: 'near-operation-file',
      presetConfig: {
        extension: '.generated.ts',
        baseTypesPath: 'types/__generated__/graphql.ts',
      },
      plugins: ['typescript-operations', 'typed-document-node'],
      config: {
        skipTypename: true,
        scalars: {
          UUID: 'string',
          DateTime: 'string',
          JSON: 'JSON',
          PageJSON: 'Types.Page',
        },
      },
    },
  },
};

export default config;
