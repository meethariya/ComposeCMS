import logging
from asyncio import gather
from contextlib import asynccontextmanager
from pathlib import Path

import cloudinary.api
from cloudinary.exceptions import Error as CloudinaryError
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from starlette.concurrency import run_in_threadpool
from strawberry.fastapi import GraphQLRouter

from app.core import settings
from app.core.logger_config import setup_logging
from app.db import AsyncSessionLocal, EdgeAsyncSessionLocal
from app.features.publisher.worker import WorkerStatus
from app.features.publisher.worker_manager import PublishWorkerManager
from app.graphql import edge_schema, get_context, get_edge_context, schema

setup_logging(level=logging.INFO)
logger = logging.getLogger(__name__)

FAVICON_PATH = Path(__file__).parent / "static" / "favicon.ico"

"""
To export schema: strawberry export-schema app.main:schema --output schema.graphql
To export coverage:
python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html
To generate hash for secrets: python -c "import secrets; print(secrets.token_hex(32))"

To add a new nodeType:
1. app/core/field_types/base.py
2. alembic revision
3. schema generation
4. app/features/nodes/util.py
5. app/features/new_type/...
6. add service in app/graphql/services.py

# frontend side
1. run codegen
2. add entry in src/utils/nodeTypeConfig.ts

"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("ComposeCMS starting...")

    publish_worker_manager = PublishWorkerManager()
    app.state.publish_worker_manager = publish_worker_manager

    await publish_worker_manager.start()

    try:
        yield
    finally:
        logger.info("ComposeCMS shutting down...")
        await publish_worker_manager.stop()


app = FastAPI(
    title="ComposeCMS",
    version="0.2",
    description=(
        "A lightweight headless CMS built with Next.js, FastAPI, GraphQL, and PostgreSQL "
        "for learning modern content architecture."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:4000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return RedirectResponse(url="/healthz")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(FAVICON_PATH, media_type="image/x-icon")


graphql_router = GraphQLRouter(schema, context_getter=get_context, graphql_ide="apollo-sandbox")
app.include_router(
    graphql_router,
    prefix="/graphql",
    tags=["GraphQL", "authoring"],
)

edge_router = GraphQLRouter(
    edge_schema, context_getter=get_edge_context, graphql_ide="apollo-sandbox"
)
app.include_router(edge_router, prefix="/edge", tags=["GraphQL", "edge"])


async def _check_database(name: str, session_factory: async_sessionmaker[AsyncSession]) -> str:
    try:
        async with session_factory() as session:
            await session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("%s health check failed", name)
        return "error"
    return "ok"


def _check_cloudinary() -> str:
    try:
        response = cloudinary.api.ping(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
            timeout=3,
        )
    except CloudinaryError:
        logger.exception("Cloudinary health check failed")
        return "error"

    if response.get("status") != "ok":
        logger.error("Cloudinary health check returned an unexpected response")
        return "error"
    return "ok"


@app.get("/healthz", tags=["Health Check"])
async def healthz():
    """Check connectivity to all services required by the application."""
    names = ("authoring_database", "edge_database", "cloudinary")
    results = await gather(
        _check_database(names[0], AsyncSessionLocal),
        _check_database(names[1], EdgeAsyncSessionLocal),
        run_in_threadpool(_check_cloudinary),
    )
    checks = dict(zip(names, results, strict=True))
    healthy = all(status == "ok" for status in checks.values())

    workers_status: dict[str, WorkerStatus] = {}
    worker_manager: PublishWorkerManager = app.state.publish_worker_manager
    for worker in worker_manager.workers:
        workers_status[worker.name] = worker.status

    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "status": "ok" if healthy else "error",
            "checks": checks,
            "publishing": {
                "worker_count": settings.publish_worker_count,
                "poll_interval_seconds": settings.publish_worker_poll_interval,
                "stale_after_seconds": settings.publish_worker_stale_after,
                "workers": workers_status,
            },
        },
    )
