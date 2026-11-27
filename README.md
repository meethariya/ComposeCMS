# ComposeCMS

<p align="center">
  <strong>A Sitecore-inspired, headless CMS built to explore modern content architecture.</strong>
  <br />
  Model content, compose pages, publish asynchronously, and deliver published content to Next.js applications through GraphQL.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.14+-3776AB?logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" />
  <img alt="GraphQL" src="https://img.shields.io/badge/GraphQL-E10098?logo=graphql&logoColor=white" />
  <img alt="Next.js" src="https://img.shields.io/badge/Next.js-16-black?logo=next.js" />
  <img alt="React" src="https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white" />
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green.svg" />
</p>

> **Project status:** ComposeCMS is an independent personal project under active development. It is intended to demonstrate CMS architecture and full-stack engineering practices. It is not currently positioned as production-ready software, and APIs and features may change.

---

## Overview

ComposeCMS is a full-stack headless content management system inspired by concepts found in enterprise content platforms such as Sitecore and XM Cloud. It explores how content modeling, presentation composition, publishing, and headless delivery can fit together in a cohesive system.

The project separates the authoring experience from content delivery:

- Editors manage content and presentation in a Next.js administration application.
- A FastAPI backend exposes CMS operations through Strawberry GraphQL.
- Background workers publish authored content into a separate delivery data store.
- Next.js delivery applications retrieve published content through the `@composecms/sdk` package.

The aim is to build a working end-to-end system, then improve its reliability, developer experience, and feature depth incrementally.

ComposeCMS is an independent project. It is not affiliated with, endorsed by, or a replica of Sitecore or any other commercial CMS.

## Architecture

The authoring and delivery sides have separate responsibilities. The authoring application works with mutable content and publishing jobs; delivery applications read the published representation.

```mermaid
flowchart LR
    Editor["Content Editor"] --> Admin["Next.js Admin"]
    Admin -->|"Authoring GraphQL"| API["FastAPI + Strawberry"]
    API --> Authoring[("Authoring PostgreSQL")]
    API --> Jobs["Publish Batches and Jobs"]
    Jobs --> Workers["Background Workers"]
    Workers -->|"Read authored data"| Authoring
    Workers -->|"Write published data"| Delivery[("Delivery PostgreSQL")]
    Website["Next.js Website"] --> SDK["@composecms/sdk"]
    SDK -->|"Delivery GraphQL"| API
    API -->|"Read published data"| Delivery
```

### Monorepo structure

| Path | Responsibility |
| --- | --- |
| `apps/admin/` | Next.js administration application for managing CMS content and configuration |
| `apps/backend/` | FastAPI application, GraphQL schemas, domain features, persistence, migrations, seeder, and publishing workers |
| `apps/website/` | Example Next.js headless delivery website |
| `packages/nextjs/` | `@composecms/sdk`, the Next.js delivery SDK and `composecms` CLI |
| `postman/` | Collections for manual API and GraphQL verification |

## Technology stack

### Backend

- **Python 3.14+**
- **FastAPI** for application hosting and lifecycle management
- **Strawberry GraphQL** for the authoring and delivery APIs
- **SQLAlchemy 2.x** with asynchronous sessions
- **PostgreSQL** hosted on Neon
- **Alembic** for database migrations
- **pytest** and **Ruff** for backend testing and code quality

### Administration application

- **Next.js 16**, **React 19**, and **TypeScript**
- **Apollo Client** for GraphQL communication
- **Material UI** for the administration interface
- **React Hook Form** for form state
- **CKEditor 5** for rich-text editing
- **Cloudinary** for media storage and delivery

### Headless delivery

- **Next.js 16** and **React 19**
- **`@composecms/sdk`** for the delivery client, GraphQL types, page contracts, and placeholder rendering
- **`composecms generate`** to generate a rendering registry for a delivery website

## Core capabilities

### Content modeling

- A unified, hierarchical node tree for folders, sites, content items, templates, template fields, and template field groups.
- Content items based on templates.
- Template inheritance, including inherited fields.
- Structured content editing through the administration application.
- Language and locale configuration associated with sites.

### Media management

- Media assets stored and delivered through Cloudinary.
- Signed uploads instead of sending image data as Base64 through the CMS API.
- Media selection and reuse in the content editor.
- Media metadata and tree-based organization.

### Presentation composition

- Page presentation composed from rendering definitions and placements.
- Nested placeholders for arranging components within a page.
- Rendering and datasource configuration associated with placements.
- Presentation data exposed through the delivery GraphQL contract.

### Asynchronous publishing

- Publish batches containing independently processed jobs.
- Multiple background workers.
- Atomic job claiming to prevent workers from processing the same job concurrently.
- Separate authoring and delivery database sessions.
- Delivery writes completed before the corresponding authoring job is marked successful.
- Handling for stale running jobs and graceful worker shutdown/requeue.
- Job monitoring with filtering, sorting, and cursor-based pagination.

### Next.js SDK

The `@composecms/sdk` package provides the integration layer for Next.js delivery applications. It includes:

- Delivery client and provider integration.
- GraphQL documents and generated types.
- Page and rendering contracts.
- Placeholder rendering components.
- A `composecms generate` CLI for generating a rendering registry from a website's registered renderings.

## Publishing lifecycle

A publish operation follows this general sequence:

1. An editor initiates publishing from the administration application.
2. The backend creates a publish batch and its jobs.
3. A background worker atomically claims an available job.
4. The worker reads the required authored content and presentation data.
5. The worker writes the published representation to the delivery database.
6. After the delivery write succeeds, the authoring job is marked complete.
7. A delivery website requests the published page through GraphQL and renders its registered components and placeholders.

The authoring database remains the source of truth for editable content. The delivery database holds the published read model consumed by delivery applications.

## Getting started

ComposeCMS is a multi-application monorepo. Each application has its own dependencies and environment configuration. The backend uses hosted PostgreSQL; a local PostgreSQL server or Docker setup is not assumed.

### Prerequisites

- Python **3.14 or later**
- Node.js compatible with the Next.js 16 toolchain
- npm
- Access to the required Neon PostgreSQL databases/branches
- Cloudinary credentials for media workflows

### Clone the repository

```bash
git clone https://github.com/meethariya/ComposeCMS.git
cd ComposeCMS
```

### Configure environment variables

Review the example environment files and application-specific guidance before starting the applications. Configure the backend, admin application, and website with the appropriate endpoints and credentials for your environment.

Do not commit real `.env` files, database connection strings, API tokens, private keys, or Cloudinary secrets. Use separate Neon branches or databases for development and testing, and verify the selected database before running migrations or tests.

### Backend

The backend project and its dependencies are defined in `apps/backend/pyproject.toml`. The following example creates a repository-root virtual environment and installs the backend with its development dependencies:

```bash
# Run from the repository root
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e "./apps/backend[dev]"
```

Configure the backend environment and apply the appropriate Alembic migrations to the intended database branch before starting the application.

Run the following commands from `apps/backend/`:

```bash
# Bootstrap or update the development content
python -m seeder

# Start the API
uvicorn app.main:app --reload

# Run backend tests
pytest

# Lint and formatting checks
ruff check .
ruff format --check .
```

The backend exposes its GraphQL APIs and a root health endpoint at `/healthz`.

### Admin application

```bash
cd apps/admin
npm install
npm run dev
```

The admin development server uses port **4000**.

Useful commands:

```bash
npm run lint
npm run codegen
npm run build
```

### Next.js SDK

Build the SDK before installing and running the example website, which consumes it as a local package dependency:

```bash
cd packages/nextjs
npm install
npm run build
```

The SDK also provides a type-check command:

```bash
npm run typecheck
```

### Example delivery website

After building the SDK:

```bash
cd apps/website
npm install
npm run dev
```

The website's development and build scripts run `composecms generate` before invoking Next.js. The website must also be configured to connect to the appropriate ComposeCMS delivery GraphQL endpoint.

> **Configuration note:** Environment variable names and application-specific settings are maintained with the relevant application and package. Consult their `AGENTS.md`, `SKILLS.md`, and example configuration files when setting up or changing a feature. Do not assume that a development configuration is safe for a production or shared environment.

## Testing and verification

Backend behavior is tested with pytest. The current test focus includes publishing operations and background-worker lifecycle and error scenarios. Manual GraphQL verification is also used during end-to-end development.

Frontend automated tests are not currently part of the project's testing scope. Admin and website changes are checked using the available lint and build commands, along with manual functional verification.

To run backend tests with coverage:

```bash
cd apps/backend
pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html
```

Always verify that the intended Neon branch is selected before applying migrations, seeding data, or running tests. Development and test databases must not be confused.

## Engineering conventions

The repository includes root and application-level `AGENTS.md` files, along with feature-specific `SKILLS.md` guidance. These documents describe implementation conventions and domain rules for contributors and coding agents.

A few important architectural conventions:

- **GraphQL-first:** GraphQL is the CMS application API. CMS functionality should not grow a parallel REST API.
- **Feature-oriented backend:** Domain behavior belongs with its feature; shared infrastructure should remain reusable and avoid unnecessary cross-feature coupling.
- **Service-owned transactions:** Repositories and utility functions do not commit or roll back transactions. The service layer owns transaction boundaries.
- **Authoring/delivery separation:** Editable content and published read models have distinct responsibilities.
- **Backend tests:** Backend behavior is verified with pytest; frontend automated tests are currently outside the project's scope.
- **Incremental verification:** Prefer small changes and distinguish implemented behavior from behavior that has actually been tested.

## Contributing

ComposeCMS is currently maintained as a personal learning and portfolio project. Issues, questions, and constructive suggestions are welcome.

Before proposing a change:

1. Read this overview and the relevant application documentation.
2. Review the root and applicable application-level `AGENTS.md` files.
3. Review the feature-specific `SKILLS.md` guidance when changing backend domain behavior.
4. Keep changes focused and run the relevant checks.
5. Never include secrets, personal data, or production database content in commits, issues, or pull requests.

For substantial changes, open an issue first to discuss the intended behavior and design.

## License

ComposeCMS is released under the [MIT License](./LICENSE). See the `LICENSE` file for the full license text.
