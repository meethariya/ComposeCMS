# ComposeCMS Agent Instructions

## Project

- ComposeCMS is a personal Sitecore/XMCloud-inspired headless CMS for learning and demonstrating modern CMS architecture.
- Backend: FastAPI + Strawberry GraphQL + async SQLAlchemy + PostgreSQL.
- Admin: Next.js + React + TypeScript + Apollo Client + MUI.
- Delivery website: Next.js using the `@composecms/sdk` package.
- GraphQL is the CMS application API. Do not introduce REST endpoints for CMS functionality.
- The repository default branch is `master`.
- Applications and packages are separate and have their own dependency files and commands.

## Repository Structure

- `apps/backend/` contains the FastAPI/GraphQL backend.
- `apps/backend/app/features/` contains feature-oriented backend modules.
- `apps/backend/app/core/` contains shared backend infrastructure and cross-feature primitives.
- `apps/backend/app/db/` contains SQLAlchemy base, database/session setup, repositories, and ORM model registration.
- `apps/backend/alembic/` contains database migrations.
- `apps/backend/seeder/` contains development seed logic.
- `apps/admin/` contains the Next.js administration application.
- `apps/admin/src/` contains frontend application code.
- `apps/website/` contains the headless delivery Next.js application.
- `packages/nextjs/` contains the published `@composecms/sdk` Next.js SDK.
- `postman/` contains manual GraphQL/API testing collections.

## Working Rules

- Inspect existing implementations before creating a new abstraction.
- Prefer extending an existing feature pattern over inventing a parallel architecture.
- Make the smallest change that satisfies the task.
- Preserve existing naming, GraphQL contracts, node conventions, and error semantics unless the task explicitly changes them.
- Do not add dependencies when existing dependencies can solve the problem.
- Do not silently refactor unrelated code while implementing a feature.
- Never commit secrets, `.env` files, database credentials, API keys, or Cloudinary credentials.
- Do not assume Docker or a local PostgreSQL instance is available. The project uses hosted PostgreSQL.

## Cross-Application Changes

When a backend authoring GraphQL schema changes:

1. Update the backend implementation.
2. Verify the GraphQL schema/operation.
3. Run admin GraphQL code generation.
4. Update frontend code using the generated types.
5. Run the relevant admin checks.

When a delivery/edge GraphQL contract changes:

1. Update the edge GraphQL types and resolvers.
2. Update or regenerate the SDK GraphQL documents/types.
3. Verify the SDK client and website integration.
4. Run the relevant package build and website checks.

When adding or changing a Node type, inspect all existing Node-type registration points before finishing. Backend validation, persistence, GraphQL schema, copy/move behavior, and admin `nodeTypeConfig.ts` may all be affected.

## Verification

- Do not claim something works merely because the code looks correct.
- Report what was actually executed and what was only inspected.
- Before completing work that changes Python files under `apps/backend/app/`, run
  the backend Ruff sequence documented in `apps/backend/AGENTS.md` from
  `apps/backend/`.
- Backend automated tests are currently pytest-based and live under `apps/backend/tests/`.
  Run the relevant suite before declaring backend behavior complete, for example:

```bash
cd apps/backend
pytest tests/features/nodes
pytest tests/features/templates
pytest
```

- For coverage, use:

```bash
cd apps/backend
pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html
```

- Manual GraphQL/Postman verification remains an accepted fallback when the affected behavior is not yet covered by the automated suite.
- Check migrations, generated types, lint/build output, and runtime behavior when they are relevant to the change.
- Before finishing, inspect the resulting diff and identify any unverified behavior.

## Agent Hierarchy

- These are repository-wide rules. They apply to every task and take precedence
  over feature guidance and reusable prompt templates.
- For work under `apps/backend/`, also follow `apps/backend/Agents.md`.
- For work under `apps/admin/`, also follow `apps/admin/Agents.md`.
- For work under `apps/website/`, also follow `apps/website/AGENTS.md`.
- For work under `packages/nextjs/`, also follow `packages/nextjs/AGENTS.md`.
- When working in a backend feature, read that feature's `SKILLS.md` as domain
  context. Read other feature skills when the change crosses feature boundaries.

## Guidance Layers

ComposeCMS keeps agent guidance in three distinct layers:

1. `AGENTS.md` files contain mandatory repository/application rules and
   definition-of-done requirements.
2. `apps/backend/app/features/<feature>/SKILLS.md` files contain verified,
   feature-specific domain context and point to the code that owns it.
3. `.codex/prompts/` contains reusable task procedures. Prompts describe how to
   perform a job; they do not override rules or replace feature domain knowledge.

## Definition of Done

A task is not complete simply because implementation code exists.

Before declaring completion, confirm:

- The requested behavior is implemented.
- Existing architecture and conventions are preserved.
- Required schema, migration, generated-code, or configuration changes are included.
- Relevant verification was actually performed.
- Known limitations or untested paths are explicitly reported.
