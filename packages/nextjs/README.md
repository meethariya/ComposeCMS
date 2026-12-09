# @composecms/sdk

The Next.js SDK for [ComposeCMS](../../README.md). It connects a website to the ComposeCMS delivery GraphQL API and, in editor mode, retrieves authoring page data for preview. It provides the contracts and components needed to render pages with locally implemented React components.

> **Project status:** This package is part of an independently maintained project under active development. It is not currently intended for production use. APIs and generated contracts may change.

## What it provides

- **Page client:** `ComposeCMSClient` fetches published page data from delivery and authoring page data for editor-mode previews.
- **Rendering contracts:** Generated GraphQL types and the `ComponentProps` / `RenderingRegistry` types.
- **Placeholder renderer:** `Placeholder` maps CMS presentation components to React components in your registry, passing datasource fields, parameters, and nested placeholders.
- **React context:** `ComposeCMSProvider` and `useComposeCMS` expose page context, route data, and editor-mode state.
- **CLI:** `composecms generate` generates a rendering registry and site/locale configuration for the consuming website.

The SDK supports headless delivery and editor page preview. Content authoring, template management, and publishing are handled by the ComposeCMS admin application and backend.

## Requirements

- Node.js compatible with the Next.js 16 toolchain
- Next.js 16
- React 19 and React DOM 19
- A reachable ComposeCMS backend with authoring and delivery GraphQL endpoints
- A site with published content and configured rendering definitions

## Installation

Install the package from npm when a published release is available:

```bash
npm install @composecms/sdk
```

For development inside the ComposeCMS monorepo, build the package and use it as a local dependency:

```bash
cd packages/nextjs
npm install
npm run build
```

Then, in the consuming website, reference the local package:

```json
{
  "dependencies": {
    "@composecms/sdk": "file:../../packages/nextjs"
  }
}
```

Install the website's dependencies after adding or changing the local package reference.

## Configuration

The SDK CLI reads the consuming Next.js application's environment files from its working directory. Configure these variables in the website's `.env.local`:

| Variable | Used by | Description |
| --- | --- | --- |
| `COMPOSECMS_AUTHORING_ENDPOINT` | `composecms generate`, editor-mode page fetches | Authoring GraphQL endpoint used to retrieve site/locale configuration and runtime authoring pages in the editor. |
| `COMPOSECMS_EDGE_ENDPOINT` | Your website | Delivery GraphQL endpoint used by `ComposeCMSClient` to fetch published pages. |
| `DEFAULT_SITE` | Website proxy | Configured site name (`site.node.name`) used when the request domain does not match a generated site. |
| `DEFAULT_LOCALE` | Website proxy | Configured locale code used when neither the URL nor `Accept-Language` selects a locale. |

Example:

```dotenv
COMPOSECMS_AUTHORING_ENDPOINT=http://localhost:8000/graphql
COMPOSECMS_EDGE_ENDPOINT=http://localhost:8000/edge
```

Use the actual endpoints for your environment. Both endpoints must be configured for editor-mode page fetching. Delivery mode only uses the edge endpoint. The authoring endpoint must also be reachable when generating configuration. Do not commit credentials or environment files containing secrets.

## Route requests by site and locale

The `@composecms/sdk/proxy` export provides `SiteProxy`, `LocaleProxy`, and
`defineProxy` for Next.js Proxy. The site proxy matches the request hostname
against generated `sites.json` domains, then falls back to `DEFAULT_SITE`.
The locale proxy preserves a recognized locale URL segment, otherwise checks
`Accept-Language` and then `DEFAULT_LOCALE`. The resulting internal route is
`/[site]/[locale]/[[...path]]`.

```ts
// src/proxy.ts
import type { NextRequest } from 'next/server';
import { LocaleProxy, SiteProxy, defineProxy } from '@composecms/sdk/proxy';
import locales from './composecms/locales.json';
import sites from './composecms/sites.json';

const proxies = defineProxy(new SiteProxy(sites), new LocaleProxy(locales));

export function proxy(request: NextRequest) {
  return proxies.exec(request);
}
```

## Generate website configuration

Run the CLI from the root of the consuming Next.js website:

```bash
npx composecms generate
```

The command generates files under `src/composecms/`:

| Generated file | Purpose |
| --- | --- |
| `renderingRegistry.ts` | Imports rendering components discovered under `src/components/**/*.tsx` and maps their filenames to the registry keys. |
| `sites.json` | Site data retrieved from the authoring GraphQL API, including each site's default locale. |
| `locales.json` | Locale data retrieved from the authoring GraphQL API. |

The registry generator recursively scans `src/components/`, discovers `.tsx` files, sorts them, and uses each file's basename as the rendering key. Therefore, rendering component filenames must match the rendering names configured in ComposeCMS.

For example:

```text
src/
  components/
    Image.tsx
    Title.tsx
    Content/
      RichText.tsx
```

This produces registry keys `Image`, `Title`, and `RichText`. Avoid duplicate basenames in different folders because registry keys are based on filenames, not full paths.

**Do not edit generated files manually.** Change your components or CMS configuration and run the generator again.

## Create the delivery client

Use the generated files to configure `ComposeCMSClient`:

```ts
// src/lib/cmsClient.ts
import { ComposeCMSClient } from '@composecms/sdk/client';
import { renderingRegistry } from '@/composecms/renderingRegistry';
import sites from '@/composecms/sites.json';
import locales from '@/composecms/locales.json';

export const cmsClient = new ComposeCMSClient({
  endpoint: process.env.COMPOSECMS_EDGE_ENDPOINT!,
  authoringEndpoint: process.env.COMPOSECMS_AUTHORING_ENDPOINT,
  renderingRegistry,
  sites,
  locales,
});
```

The client exposes:

- `getPage(path: string, isEditorMode?: boolean, siteName?: string): Promise<Page | null>` to retrieve a page. Delivery mode reads `layout` from edge; editor mode reads `item { page }` from authoring. The optional site name selects a configured site, defaulting to the first site.
- `sites`, `locales`, and `registry` as read-only configuration properties.

A GraphQL request error is thrown. If the response does not contain a page layout, `getPage` returns `null`.

The proxy includes the selected locale in the website route. `getPage` currently
queries by content path and site name; locale-specific GraphQL lookup is not
part of the existing delivery or authoring operation.

## Render placeholders

The SDK exports `Placeholder` from `@composecms/sdk/components`. It receives a page placeholder and the rendering registry, then renders the matching component for each presentation component in that placeholder.

A rendering component uses the SDK's `ComponentProps` contract:

```tsx
import type { ComponentProps } from '@composecms/sdk/types';
import type { ReactElement } from 'react';

export default function Title({ fields, params }: ComponentProps): ReactElement {
  return (
    <h1>
      {String(fields.title ?? '')}
    </h1>
  );
}
```

The props supplied by the SDK are:

| Prop | Description |
| --- | --- |
| `id` | Presentation component identifier. |
| `fields` | Datasource fields mapped by field name. |
| `params` | Rendering parameters. |
| `placeholders` | Nested placeholders belonging to the presentation component. |

Render nested placeholders by passing the relevant `PagePlaceholder` and the same registry to `Placeholder`:

```tsx
import { Placeholder } from '@composecms/sdk/components';
import type { ComponentProps } from '@composecms/sdk/types';
import type { ReactElement } from 'react';
import { renderingRegistry } from '@/composecms/renderingRegistry';

export default function Container({ placeholders }: ComponentProps): ReactElement {
  const nestedPlaceholder = placeholders.find(
    (placeholder) => placeholder.key === 'column-left',
  );

  return (
    <section>
      {nestedPlaceholder && (
        <Placeholder
          placeholder={nestedPlaceholder}
          registry={renderingRegistry}
        />
      )}
    </section>
  );
}
```

If a component name from the CMS is missing from the registry, the SDK renders its not-found fallback component.

## React provider and editor context

Wrap the page's client-side component tree with `ComposeCMSProvider`, passing the resolved page:

```tsx
'use client';

import { ComposeCMSProvider } from '@composecms/sdk';
import type { Page } from '@composecms/sdk/types';

export function Providers({
  page,
  children,
}: {
  page: Page;
  children: React.ReactNode;
}) {
  return (
    <ComposeCMSProvider page={page}>
      {children}
    </ComposeCMSProvider>
  );
}
```

Inside a descendant component, use `useComposeCMS`:

```tsx
'use client';

import { useComposeCMS } from '@composecms/sdk';

export function EditorAwareComponent() {
  const { context, route, isEditor } = useComposeCMS();

  // Use the page context, route, or editor state as needed.
  return <div>{isEditor ? 'Editor mode' : 'Delivery mode'}</div>;
}
```

The provider exposes:

- `context`: page context returned by the delivery API.
- `route`: route data returned by the delivery API.
- `isEditor`: whether the website has received the editor initialization message.

Editor mode is detected through the SDK's `postMessage` integration with the ComposeCMS admin iframe. The current admin origin is configured in the SDK source as `http://localhost:4000`; this is a development limitation and must be addressed before using the integration with a deployed admin origin.

## CLI commands

Run commands from the consuming website's root directory:

| Command | Description |
| --- | --- |
| `npx composecms generate` | Generate the rendering registry, sites, and locales. |
| `npx composecms dev` | Generate the rendering registry and watch `src/components/` for component additions and removals. |

The `dev` command is a watcher, not a replacement for `next dev`. Run it alongside the Next.js development server if you want the registry to regenerate as components change. Site and locale data are generated by the `generate` command.

## Package development

Run these commands from `packages/nextjs/`:

```bash
npm install
npm run codegen
npm run typecheck
npm run build
```

| Script | Description |
| --- | --- |
| `npm run codegen` | Generate the edge and authoring typed operation documents. |
| `npm run typecheck` | Run TypeScript type checking without emitting files. |
| `npm run build` | Build the package into `dist/` and emit declaration files. |

GraphQL code generation reads `PACKAGE_INTERNAL_EDGE_ENDPOINT` for edge and defaults to `http://localhost:8000/edge`. The authoring operation reads `PACKAGE_INTERNAL_AUTHORING_ENDPOINT`, falling back to `apps/backend/schema.graphql`. The edge endpoint must be reachable when running code generation.

The package exports these entry points:

| Import | Exposes |
| --- | --- |
| `@composecms/sdk` | `ComposeCMSProvider`, `ComposeCMSContext`, `useComposeCMS`, and editor message constants. |
| `@composecms/sdk/client` | `ComposeCMSClient` and its options/site/locale types. |
| `@composecms/sdk/components` | `Placeholder` and `PlaceholderProps`. |
| `@composecms/sdk/types` | Generated page and GraphQL types, `ComponentProps`, and `RenderingRegistry`. |

## Related documentation

- [ComposeCMS overview](../../README.md)
- [Example delivery website](../../apps/website/README.md)
- [SDK development instructions](./AGENTS.md)
