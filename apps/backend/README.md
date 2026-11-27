# ComposeCMS Backend

The Python backend for [ComposeCMS](../../README.md), a Sitecore-inspired headless CMS. It provides the authoring and delivery GraphQL APIs, persists content and presentation data, and publishes content asynchronously to a separate delivery database.

## Responsibilities

- **Authoring API:** GraphQL queries and mutations for nodes, templates, items, field types, sites, languages/locales, media, layouts, placeholders, renderings, placements, and publishing.
- **Delivery API:** A read-oriented GraphQL endpoint for published pages.
- **Persistence:** Async SQLAlchemy with PostgreSQL, with separate authoring and delivery database sessions.
- **Migrations:** Alembic migration histories for the authoring and delivery databases.
- **Publishing:** Background workers that move published read models from the authoring database to the delivery database.
- **Bootstrap data:** An interactive seeder for creating the initial CMS structure and sample site content.

## Technology

| Area | Technology |
| --- | --- |
| Runtime | Python 3.14+ |
| Application | FastAPI, Uvicorn |
| API | Strawberry GraphQL |
| Database access | SQLAlchemy 2.x (asyncio) |
| Database | PostgreSQL (Neon) |
| Migrations | Alembic |
| Configuration | Pydantic Settings |
| Media | Cloudinary |
| Testing | pytest, pytest-asyncio, pytest-cov |
| Linting and formatting | Ruff |

## Project structure

```text
apps/backend/
├── app/
│   ├── core/             # Settings, shared types, exceptions and utilities
│   ├── db/               # SQLAlchemy models, sessions and repositories
│   ├── features/         # Feature-oriented domain logic and GraphQL resolvers
│   ├── graphql/          # GraphQL schemas, context and service wiring
│   ├── static/           # Static application assets
│   └── main.py           # FastAPI application and lifespan
├── migrations/
│   ├── neondb/           # Authoring database migration history
│   └── edge/             # Delivery database migration history
├── seeder/               # CLI and bootstrap definitions
├── tests/                # Backend tests
├── .env.example          # Required environment variable names
├── alembic.ini           # Alembic database sections
└── pyproject.toml        # Package and tool configuration
```

## Prerequisites

- Python **3.14 or later**
- Access to two PostgreSQL databases or Neon branches: authoring and delivery
- A Cloudinary account for media workflows
- Git

The backend expects hosted PostgreSQL; a local PostgreSQL server or Docker is not required by this project setup.

## Local setup

From the repository root:

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e "./apps/backend[dev]"
```

Create a local environment file from the example:

```bash
# Run from apps/backend
cp .env.example .env
```

On Windows, copy the file with:

```powershell
Copy-Item .env.example .env
```

Set the values described below. Keep real credentials in local environment files and never commit them.

### Environment variables

The application loads the file specified by `ENV_FILE`, defaulting to `.env` in the current working directory. The example file lists the required settings:

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection URL for the authoring database |
| `EDGE_DATABASE_URL` | PostgreSQL connection URL for the delivery database |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret |
| `CLOUDINARY_URL` | Cloudinary connection URL |
| `PUBLISH_WORKER_COUNT` | Number of publishing workers started with the API |
| `PUBLISH_WORKER_POLL_INTERVAL` | Worker polling interval, in seconds |
| `PUBLISH_WORKER_STALE_AFTER` | Age, in seconds, after which a running job is considered stale |
| `PUBLISH_CURSOR_SECRET` | Secret used to sign publishing pagination cursors |

Use the PostgreSQL URL format supported by SQLAlchemy and the configured async driver. Keep authoring and delivery URLs pointed at the intended databases/branches.

To use a separate test environment file, set `ENV_FILE` before running a command:

```powershell
# Windows PowerShell
$env:ENV_FILE = ".env.test"
pytest
```

```bash
# macOS / Linux
ENV_FILE=.env.test pytest
```

The selected environment file is resolved relative to the backend working directory. Verify the target database before running migrations, the seeder, or tests.

## Database migrations

Run migration commands from `apps/backend/`. The two Alembic sections target different databases and maintain separate migration histories.

```bash
# Apply authoring database migrations
alembic -n neondb upgrade head

# Apply delivery database migrations
alembic -n edge upgrade head
```

Create a new migration for the relevant database:

```bash
# Authoring database
alembic -n neondb revision --autogenerate -m "describe authoring schema change"

# Delivery database
alembic -n edge revision --autogenerate -m "describe delivery schema change"
```

Review generated migration files before applying them. Autogeneration is a starting point, not a substitute for checking the migration.

## Run the backend

From `apps/backend/`, with the virtual environment activated and environment configured:

```bash
uvicorn app.main:app --reload
```

The API exposes two GraphQL endpoints:

| Endpoint | Purpose |
| --- | --- |
| `/graphql` | Authoring GraphQL API |
| `/edge` | Published content delivery GraphQL API |
| `/healthz` | Dependency and publishing-worker health status |

The root path `/` redirects to `/healthz`.

The health endpoint checks connectivity to both databases and Cloudinary. It returns HTTP 503 if any dependency check fails. It also reports the configured publishing worker count and the status of the workers.

The FastAPI lifespan starts the publishing worker manager on application startup and stops it during shutdown. Running the API therefore also starts the configured background workers.

## Seed the CMS

The seeder creates or updates the initial CMS structure, templates, rendering and placeholder definitions, sample site content, datasource items, placements, and a published home page.

Run it from `apps/backend/`:

```bash
python -m seeder
```

The interactive CLI asks for:

1. **Mode**
   - `CLEAN`: clears the managed authoring and delivery data before rebuilding the seed structure.
   - `PATCH`: preserves existing data and creates or updates the seed structure.
2. **Project name** used when creating project-specific templates and site content.

The CLI also supports non-interactive execution:

```bash
python -m seeder --mode PATCH --project composecms --no-prompt
```

Or, for a clean rebuild:

```bash
python -m seeder --mode CLEAN --project composecms --no-prompt
```

**Warning:** `CLEAN` is destructive. It truncates the seeder-managed tables in both the authoring and delivery databases. Confirm the configured database URLs before selecting this mode. Do not run it against production or any database containing data you need to keep.

## Tests and code quality

Run commands from `apps/backend/`:

```bash
# Run the backend test suite
pytest

# Run tests with branch coverage
pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html

# Lint
ruff check .

# Check formatting
ruff format --check .

# Apply formatting
ruff format .
```

Tests use the configuration in `pyproject.toml` and the environment selected by `ENV_FILE`. Use a dedicated test database/Neon branch. Never point tests at a database containing data you need to preserve.

## Architecture notes

- **GraphQL-first:** Strawberry GraphQL is the application API. The backend does not expose a parallel REST content API.
- **Feature-oriented organization:** Domain models, services, repositories, and GraphQL operations are organized by feature under `app/features/`.
- **Service-owned transactions:** Repositories and utility functions do not commit or roll back transactions. Transaction boundaries belong to the service layer.
- **Separate authoring and delivery stores:** Authoring data is the editable source of truth; the delivery database contains published read models.
- **Asynchronous publishing:** Workers claim jobs safely, process them independently, and write delivery data before marking the corresponding authoring job successful.
- **Worker lifecycle:** Workers are managed by the FastAPI lifespan and are stopped gracefully during application shutdown.

For repository-wide architecture, setup, and contribution guidance, see the [root README](../../README.md). Also review the root and backend `AGENTS.md` and relevant `SKILLS.md` files before making changes.

## License

This backend is part of ComposeCMS and is distributed under the repository's [MIT License](../../LICENSE).
