# ComposeCMS Admin Agent Instructions

## Stack

- Next.js 16 application.
- React 19 with TypeScript.
- Apollo Client for GraphQL.
- MUI for UI components.
- React Hook Form for existing form workflows.
- GraphQL Code Generator for typed GraphQL operations.
- CKEditor is used by rich-text editing.
- `next-cloudinary` is used for media uploads.
- Sass is used by existing styled components/modules.

## Application Structure

The application lives under:

```text
apps/admin/
```

Source code lives under:

```text
src/
```

Common areas include:

- `src/atoms/` for reusable editor/UI building blocks.
- `src/components/` for composed application components.
- `src/contexts/` for React contexts.
- `src/providers/` for application providers.
- `src/utils/` for client utilities and configuration.
- `src/types/` for generated/shared TypeScript types.
- `src/graphql/` for GraphQL operations.

Use the existing directory conventions when adding files.

## TypeScript

- TypeScript is configured in strict mode.
- Use the `@/*` alias for imports from `src/*`.
- Prefer existing generated GraphQL types over manually duplicated API types.
- Do not place business logic in generated files.
- Treat files under generated output directories and `*.generated.ts` files as generated artifacts.

## GraphQL

Apollo Client is the application's GraphQL data layer.

GraphQL code generation is configured in:

```text
codegen.ts
```

It generates:

- shared GraphQL types under `src/types/__generated__/`
- near-operation generated files under the source tree

After changing the backend GraphQL schema or GraphQL operations:

```bash
npm run codegen
```

Do not manually edit generated GraphQL output to implement application behavior.

When changing a GraphQL operation, inspect existing operations first and follow their Apollo usage, cache behavior, loading/error handling, and generated-type patterns.

## Content Editor Architecture

The Content Editor is driven by the selected Node.

`src/utils/nodeTypeConfig.ts` defines the configuration for each node type, including:

- label
- icon
- allowed child node types
- editor component
- metadata component

The current node types include:

- `FOLDER`
- `ITEM`
- `TEMPLATE`
- `TEMPLATE_FIELD`
- `TEMPLATE_FIELD_GROUP`
- `MEDIA`
- `RENDERING`
- `PLACEHOLDER`
- `LAYOUT`

The editor resolves the component dynamically from this configuration.

When adding or changing a node type, update the configuration and verify:

- label
- icon
- allowed children
- editor
- metadata
- root-path restrictions
- GraphQL-generated `NodeType`

Do not scatter node-type-specific conditionals across unrelated components when the behavior belongs in `nodeTypeConfig.ts`.

## Content Tree

The Content Tree provides operations such as:

- insert
- rename
- refresh
- cut/move
- copy
- paste
- delete

Existing tree behavior uses the node-type configuration to determine which node types may be inserted.

Preserve existing loading, disabled-state, context-menu, and refresh behavior when modifying tree actions.

Publishing actions are available from supported node context menus. Keep publish job/batch loading, success, failure, and refresh behavior consistent with the existing node tree and item editor patterns. Do not duplicate publish APIs outside the GraphQL operations in `src/graphql/`.

Do not assume that a node can be created under any parent. Backend validation is authoritative, while the admin should continue to reflect the known node hierarchy.

## Forms and Editors

- Use React Hook Form for forms following the existing form architecture.
- Reuse existing form/provider patterns instead of introducing a second form abstraction.
- Preserve existing validation and submission behavior.
- Use MUI components and existing project styling conventions before introducing custom UI primitives.
- Prefer existing atoms/components over duplicating controls.
- Keep functional CMS behavior separate from cosmetic UI improvements unless the task explicitly includes both.

## Apollo and Client State

- Follow the existing Apollo Client setup in `src/utils/ApolloClient` and `ApolloProvider`.
- Use generated typed documents/types for GraphQL operations.
- Consider cache invalidation/refetch requirements when mutations change tree or editor state.
- Do not add a second data-fetching abstraction for GraphQL data.
- Preserve existing loading and error handling.

## Media

Media functionality uses Cloudinary through the existing media-upload flow.

- Do not expose Cloudinary secrets to the browser.
- Follow the existing signed-upload configuration.
- Preserve the existing media/node relationship.
- Image/media field values should follow the current GraphQL/backend contract rather than introducing another serialized representation.
- Do not reintroduce base64 media storage.

## Generated Code

Run:

```bash
npm run codegen
```

after relevant GraphQL changes.

Generated files should not be manually edited.

The codegen configuration currently maps:

- `UUID` → `string`
- `DateTime` → `string`
- `JSON` → `JSON`
- unknown/default GraphQL scalars → `unknown`

Preserve this mapping unless the API contract intentionally changes.

## Commands

Run from `apps/admin`:

```bash
npm run dev
npm run build
npm run lint
npm run codegen
npm run start
```

Use the command relevant to the change. Do not claim a build or lint passes unless it was actually executed.

## Testing

- There is currently no established frontend automated test suite in the repository.
- Do not claim frontend tests pass unless actual tests exist and were executed.
- If a frontend testing framework is introduced later, keep tests close to the affected UI behavior and prefer the project's existing tooling and scripts over ad hoc runner commands.
- Until an admin test suite exists, validate UI changes by running the app and checking the affected workflow in-browser.

## Verification

- There is currently no established frontend automated test suite in the repository.
- Do not claim frontend tests pass unless actual tests exist and were executed.
- For UI changes, verify the affected workflow in the running admin application when possible.
- For GraphQL changes, run codegen and verify the affected operation/component.
- For node-type changes, verify the Content Tree insertion rules and the selected editor/metadata components.
- For form changes, verify loading, validation, submission, success, and error states where applicable.
- For mutations, check that the UI state/cache/tree is refreshed correctly.

## Admin Definition of Done

Before declaring frontend work complete:

1. Existing Next.js/React architecture is preserved.
2. GraphQL operations use generated types.
3. Required code generation has been run.
4. Node-type behavior is registered centrally where appropriate.
5. Existing Apollo/form/loading/error patterns are preserved.
6. Relevant lint/build/runtime verification was actually performed.
7. Generated files were not manually implemented or modified incorrectly.
8. Remaining unverified behavior is explicitly reported.
