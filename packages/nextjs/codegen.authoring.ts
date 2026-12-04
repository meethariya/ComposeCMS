import type { CodegenConfig } from '@graphql-codegen/cli';

const authoringSchema =
  process.env.PACKAGE_INTERNAL_AUTHORING_ENDPOINT ?? '../../apps/backend/schema.graphql';

const config: CodegenConfig = {
  overwrite: true,
  schema: authoringSchema,
  documents: ['src/graphql/authoring/**/*.graphql'],
  generates: {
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
