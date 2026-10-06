import type { CodegenConfig } from '@graphql-codegen/cli';

const graphqlUrl = process.env.NEXT_PUBLIC_GRAPHQL_URL ?? 'http://localhost:8000/graphql';

const config: CodegenConfig = {
  overwrite: true,

  schema: graphqlUrl,

  documents: ['src/**/*.{ts,tsx}', '!src/**/*.generated.{ts,tsx}', '!src/types/**'],

  ignoreNoDocuments: true,

  generates: {
    './src/types/__generated__/graphql.ts': {
      plugins: ['typescript'],
      config: {
        nonOptionalTypename: true,
        skipTypeNameForRoot: true,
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
        nonOptionalTypename: true,
        skipTypeNameForRoot: true,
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
