# ComposeCMS Next.js SDK Agent Instructions

## Package Purpose

`@composecms/sdk` is the delivery and editor-preview package for ComposeCMS Next.js applications.
It owns the edge and authoring page clients, generated GraphQL types/documents, rendering contracts,
placeholder rendering, React context, and the `composecms generate` CLI.

## Stack

- TypeScript package built with `tsup`.
- React 19 peer dependencies.
- Apollo Client for edge delivery and authoring-mode page fetching.
- GraphQL Code Generator for generated SDK types/documents.
- Next.js applications consume the package through local dependencies.

## Structure

- `src/client/` contains edge delivery and authoring-preview HTTP/client behavior.
- `src/graphql/documents/` contains GraphQL operations and generated output.
- `src/types/` contains generated shared GraphQL types and SDK public types.
- `src/context/` contains delivery page React context.
- `src/components/` contains reusable delivery components such as Placeholder.
- `src/rendering/` contains rendering props and registry generation.
- `src/cli/` contains the `composecms` command.

## Public API

- Preserve package exports in `src/index.ts` and `package.json`.
- Use `.types`, `.client`, and `.components` export paths where appropriate.
- Avoid breaking `ComposeCMSClient`, `ComposeCMSProvider`, `Placeholder`, generated
  SDK types, or CLI behavior without updating the website and related docs.
- GraphQL document changes require corresponding generated files.

## GraphQL and Generated Code

```bash
npm run codegen
```

Do not manually implement generated output. Keep generated GraphQL data separate
from SDK runtime logic.

## Rendering Registry

`composecms generate` scans the consuming website's `src/components/**/*.tsx`
files and writes `src/composecms/renderingRegistry.ts`. Preserve:

- Component filename/name as the registry key.
- SDK `RenderingRegistry` typing.
- Nested placeholder traversal.
- Generated-file warning.
- `.tsx` component discovery and sorted output.

`src/rendering/componentProps.ts` is the public contract between the SDK and
delivery rendering components.

## Site and Locale Data

`composecms generate` also queries `COMPOSECMS_AUTHORING_ENDPOINT` and writes
`src/composecms/sites.json` and `src/composecms/locales.json` in the consuming
website. It loads the consuming Next.js app's `.env*` files before reading the
endpoint. These files contain the selected site and locale fields from the
authoring GraphQL schema. Pass the generated arrays to `ComposeCMSClient` as
the `sites` and `locales` options alongside the delivery `endpoint`.

## Client Behavior

- Delivery-mode `getPage(path)` reads from the configured published endpoint.
- Editor-mode `getPage(path, true)` reads `item { page }` from the configured authoring endpoint.
- `getPage` resolves site item paths and rejects GraphQL errors.
- Preserve `no-cache` behavior and the null result contract for missing layouts.
- API, environment, serialization, and nullability changes must be checked
  against the edge schema and consuming website.

## Commands

Run from `packages/nextjs`:

```bash
npm run codegen
npm run typecheck
npm run build
```

## Verification

- Run code generation after GraphQL document/schema changes.
- Run typecheck and build for SDK changes.
- Test the CLI against `apps/website`.
- Verify nested placeholders, datasources, params, missing rendering components,
  provider values, and page-not-found behavior.
