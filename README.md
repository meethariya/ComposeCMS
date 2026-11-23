# ComposeCMS

<p align="center">
  <strong>A Sitecore-inspired, headless CMS built to explore modern content architecture.</strong>
  <br />
  Model content, compose pages, publish through background workers, and deliver it to Next.js applications through GraphQL.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.14+-3776AB?logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white" />
  <img alt="GraphQL" src="https://img.shields.io/badge/API-GraphQL-E10098?logo=graphql&logoColor=white" />
  <img alt="Next.js" src="https://img.shields.io/badge/Next.js-16-black?logo=next.js" />
  <img alt="React" src="https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white" />
  <img alt="PostgreSQL" src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green.svg" />
</p>

---

## What is ComposeCMS?

ComposeCMS is a personal, full-stack headless CMS project inspired by concepts found in enterprise content platforms such as Sitecore and XM Cloud.

It is being built as a practical exploration of content modeling, GraphQL APIs, presentation composition, asynchronous publishing, and headless content delivery. The goal is to get a working end-to-end CMS first, then improve its resilience, developer experience, and feature depth incrementally.

**ComposeCMS separates content authoring from content delivery:**

- Editors work in a Next.js administration application.
- A FastAPI backend exposes the CMS through GraphQL.
- Publishing workers move authored content into a delivery-facing data store.
- Next.js websites consume published content through the `@composecms/sdk`.

> ComposeCMS is an independent educational project. It is not affiliated with, endorsed by, or a replica of Sitecore or any other commercial CMS.

## Architecture

```mermaid
flowchart LR
    Editor["Content Editor"] --> Admin["Next.js Admin"]
    Admin -->|"Authoring GraphQL"| API["FastAPI and Strawberry"]
    API --> Authoring[("Authoring PostgreSQL")]
    API --> Jobs["Publish Jobs"]
    Jobs --> Workers["Async Publish Workers"]
    Workers -->|"Read authored content"| Authoring
    Workers -->|"Publish content"| Edge[("Delivery PostgreSQL")]
    Website["Next.js Website"] --> SDK["ComposeCMS SDK"]
    SDK -->|"Edge GraphQL"| API
    API -->|"Published content"| Edge
```

The backend owns the CMS application API and its GraphQL contracts. Authoring and delivery data are deliberately separated so that delivery applications read published content rather than querying the mutable authoring model.

### Monorepo layout

| Path | Responsibility |
| --- | --- |
| `apps/backend/` | FastAPI application, GraphQL schemas, domain features, persistence, migrations, and publishing workers |
| `apps/admin/` | Next.js CMS administration UI |
| `apps/website/` | Example Next.js headless delivery website |
| `packages/nextjs/` | `@composecms/sdk`, the Next.js delivery SDK and CLI |
| `postman/` | Collections for manual API and GraphQL verification |

## Technology stack

### Backend
- **Python 3.14+**
- **FastAPI** for application hosting and lifecycle management
- **Strawberry GraphQL** for the authoring and delivery APIs
- **SQLAlchemy 2.x** with async sessions
- **PostgreSQL** hosted on Neon
- **Alembic** for database migrations
- **pytest** and **Ruff** for backend testing and code quality

### Admin application
- **Next.js 16**, **React 19**, and **TypeScript**
- **Apollo Client** for GraphQL communication
- **Material UI** for the administration interface
- **React Hook Form** for form state
- **CKEditor 5** for rich-text editing
- **Cloudinary** for media asset storage and delivery

### Delivery
- **Next.js 16** and **React 19**
- **`@composecms/sdk`** for the delivery client, generated GraphQL types, page contracts, and placeholder rendering
- A CLI command, **`composecms generate`**, for generating the website rendering registry

## Core capabilities

### Content modeling
- A unified node tree for folders, content items, templates, template fields, and field groups.
- Hierarchical content paths and parent-child relationships.
- Template-driven content items.
- Field inheritance across template hierarchies.
- Structured content editing in the admin application.

### Media management
- Media assets stored and delivered through Cloudinary.
- Signed uploads rather than sending image data as Base64 through the CMS API.
- Media selection and reuse from the content editor.
- Asset metadata and media tree workflows.

### Presentation composition
- Page presentation built from renderings and placements.
- Nested placeholders for composing page layouts.
- Datasource and rendering configuration associated with placements.
- Presentation data exposed through the delivery GraphQL contract.

### Asynchronous publishing
- Publish batches containing independently processed publish jobs.
- Multiple background workers, with atomic job claiming to prevent workers from taking the same job.
- Separate authoring and delivery database sessions.
- Published content committed to the delivery store before the authoring job is marked complete.
- Stale-running job handling and graceful worker shutdown/requeue behavior.
- Job monitoring with filtering, sorting, and cursor-based pagination.

### Next.js delivery SDK
The `@composecms/sdk` package is the integration layer for Next.js delivery applications. It includes:

- Delivery client and provider integration.
- GraphQL documents and generated types.
- Page and rendering contracts.
- Placeholder rendering components.
- A `composecms generate` CLI for generating a rendering registry from the website's registered renderings.

## Publishing flow

At a high level, publishing follows this path:

1. An editor initiates publishing from the admin application.
2. The backend creates a publish batch and its jobs.
3. A worker atomically claims an available job.
4. The worker reads the relevant authored content and presentation data.
5. The worker writes the published representation to the delivery database.
6. Once the delivery write succeeds, the authoring job is marked as completed.
7. A delivery website retrieves the published page through the SDK and renders its registered components and placeholders.

The authoring database remains the source of truth for editable content. The delivery database is the read model for published content.

## Development setup

### Prerequisites

- Python **3.14 or later**
- Node.js compatible with the Next.js 16 toolchain
- Access to the configured Neon PostgreSQL databases/branches
- Cloudinary credentials for media upload workflows

ComposeCMS uses hosted PostgreSQL. A local PostgreSQL server or Docker setup is not assumed.

### Configuration

Each application/package has its own dependencies and configuration. Configure the required environment variables for the backend, admin application, and delivery website using the example/configuration files maintained alongside those applications.

Do not commit `.env` files, database credentials, API keys, or Cloudinary secrets.

### Backend

From the repository root, create/activate the project's Python virtual environment and install the backend dependencies. The backend package and its development/test dependencies are defined in `apps/backend/pyproject.toml`.

Typical development commands, run from `apps/backend/`:

```bash
# Run the seeder
python -m seeder

# Start the API (use the project's configured environment)
uvicorn app.main:app --reload

# Run backend tests
pytest

# Lint and format checks
ruff check .
ruff format --check .
```

Apply the appropriate Alembic migrations to the intended database before running against a fresh branch. Use the repository's configured Alembic environments and make sure the selected environment points to the correct database.

The backend exposes its GraphQL application API and a root health endpoint at `/healthz`.

### Admin application

```bash
cd apps/admin
npm install
npm run dev
```

The admin development server is configured to run on port **4000**.

Useful commands:

```bash
npm run lint
npm run codegen
npm run build
```

### Next.js delivery website

Build the SDK package before consuming it from a delivery application:

```bash
cd packages/nextjs
npm install
npm run build
```

Then run the example website:

```bash
cd apps/website
npm install
npm run dev
```

The website's development/build scripts run `composecms generate` before starting Next.js.

> Exact environment variable names and database connection settings are maintained in the individual application configuration. Check the relevant application guidance before starting services.

## Testing and verification

Backend behavior is covered with pytest. Current tests include GraphQL publishing operations and worker lifecycle/error scenarios. Manual GraphQL verification is also used while developing end-to-end workflows.

Frontend automated tests are not currently part of this project's scope. Admin and website changes are verified through the relevant lint/build checks and manual functional testing.

For backend coverage:

```bash
cd apps/backend
pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html
```

Always verify against the intended Neon branch. Development and test databases must not be confused when applying migrations or running tests.

## Design principles

- **GraphQL-first:** GraphQL is the CMS application API; CMS functionality should not grow a parallel REST API.
- **Feature-oriented backend:** Domain behavior belongs with its feature; shared infrastructure stays reusable and avoids cross-feature coupling.
- **Service-owned transactions:** Repositories and utility functions do not commit or roll back transactions. The service layer owns transaction boundaries.
- **Authoring/delivery separation:** Editable content and published read models have distinct responsibilities.
- **Small, verifiable changes:** Prefer incremental implementation and report what has actually been tested.
- **Architecture before imitation:** Learn from established CMS patterns without claiming feature parity with commercial platforms.

## Contributing

This is currently a personal learning and portfolio project, but thoughtful issues and suggestions are welcome. Before proposing a change, review the repository's `AGENTS.md` files and the relevant feature guidance so that changes follow the existing architecture and conventions.

## License

This project is intended to be released under the **MIT License**. See the repository's `LICENSE` file for the applicable terms.
