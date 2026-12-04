# ComposeCMS Website Agent Instructions

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.

<!-- END:nextjs-agent-rules -->

## Stack and Purpose

- Next.js 16 App Router delivery application.
- React 19 and TypeScript.
- The website consumes published content through `@composecms/sdk`.
- It is a delivery application, not the ComposeCMS authoring admin.

## Structure

- `src/app/` contains App Router layouts, routes, loading/error/not-found states, and the catch-all content route.
- `src/components/` contains registered rendering components.
- `src/lib/cmsClient.ts` owns website SDK client construction.
- `src/Providers.tsx` connects SDK context.
- `src/Layout.tsx` maps page placeholder structure to SDK rendering.
- Generated `src/composecms/renderingRegistry.ts` must be produced by the SDK generator.

## Content Delivery and Editor Preview

- Fetch pages through `cmsClient.getPage(...)`. The SDK uses the edge endpoint in delivery mode and the authoring endpoint for the admin iframe's editor-mode page request; do not query authoring GraphQL models directly from website components.
- Preserve catch-all item path resolution and `notFound()` behavior.
- Rendering component names must match names in the generated rendering registry.
- Rendering components receive SDK props. Read existing components before adding new rendering contracts.
- Placeholder and layout keys are delivery data and should be handled explicitly.

## SDK Integration

- The local package is linked from `../../packages/nextjs`.
- Run generation before development and builds; both scripts use `composecms generate`.
- Do not hand-edit generated `src/composecms/renderingRegistry.ts`.
- If SDK imports or GraphQL documents change, rebuild/typecheck the SDK before debugging the website.

## Environment and Commands

```text
COMPOSECMS_EDGE_ENDPOINT=...
```

Run from `apps/website`:

```bash
npm run generate
npm run dev
npm run lint
npm run build
```

Do not commit environment values or credentials.

## Verification

- Run generation before lint/build checks.
- Validate catch-all routes, loading, not-found, and nested placeholder rendering.
- Run the relevant SDK build/typecheck when delivery code depends on package changes.
- Report runtime behavior that was not exercised against a delivery endpoint.
