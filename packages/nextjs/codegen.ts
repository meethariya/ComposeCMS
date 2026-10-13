import type { CodegenConfig } from '@graphql-codegen/cli';

const graphqlUrl = process.env.COMPOSECMS_GRAPHQL_ENDPOINT ?? 'http://localhost:8000/graphql';

const config: CodegenConfig = {
  overwrite: true,

  schema: graphqlUrl,

  documents: ['src/**/*.graphql'],

  ignoreNoDocuments: true,

  generates: {
    './src/types/__generated__/graphql.ts': {
      plugins: ['typescript'],
      config: {
        nonOptionalTypename: false,
        skipTypeName: true,
        defaultScalarType: 'unknown',
        enumsAsTypes: true,
        scalars: {
          UUID: 'string',
          DateTime: 'string',
          JSON: 'JSON',
          PresentationJSON: 'Presentation',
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
        nonOptionalTypename: false,
        skipTypeName: true,
        scalars: {
          UUID: 'string',
          DateTime: 'string',
          JSON: 'JSON',
          PresentationJSON: 'Types.Presentation',
        },
      },
    },
  },
};

export default config;
