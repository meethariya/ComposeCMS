import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from strawberry.fastapi import GraphQLRouter

from app.graphql import get_context, schema

logger = logging.getLogger(__name__)

"""
To export schema: strawberry export-schema app.main:schema --output schema.graphql
To export coverage:
python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html

To add a new nodeType:
1. app/core/field_types/base.py
2. alembic revision
3. schema generation
4. app/features/nodes/util.py
5. app/feautres/new_type/...
6. add service in app/graphql/services.py

# frontend side
1. run codegen
2. add entry in src/utils/nodeTypeConfig.ts

"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("ComposeCMS starting...")

    yield

    logger.info("ComposeCMS shutting down...")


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


graphql_router = GraphQLRouter(schema, context_getter=get_context, graphql_ide="apollo-sandbox")
app.include_router(
    graphql_router,
    prefix="/graphql",
    tags=["GraphQL"],
)


@app.get("/healthz", tags=["Health Check"])
def healthz():
    """Health check endpoint to verify that the application is running."""
    return {"status": "ok"}
