import asyncio
import os
import subprocess
import sys
from collections.abc import AsyncIterator, Callable
from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

BACKEND_DIR = Path(__file__).resolve().parents[1]
TEST_ENV_FILE = BACKEND_DIR / ".env.test"
os.environ["ENV_FILE"] = str(TEST_ENV_FILE)


def pytest_asyncio_loop_factories() -> dict[str, Callable[[], asyncio.AbstractEventLoop]]:
    return {"selector": asyncio.SelectorEventLoop}


def pytest_sessionstart(session: pytest.Session) -> None:
    del session

    if not TEST_ENV_FILE.is_file():
        raise FileNotFoundError(f"Test environment file not found: {TEST_ENV_FILE}")

    environment = os.environ.copy()
    environment["ENV_FILE"] = str(TEST_ENV_FILE)
    subprocess.run(
        [sys.executable, "-m", "alembic", "-n", "neondb", "upgrade", "head"],
        cwd=BACKEND_DIR,
        env=environment,
        check=True,
    )


@pytest.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    from app.db.database import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        yield session


@pytest.fixture
def services(db_session: AsyncSession):
    from app.graphql.services import ServiceFactory

    return ServiceFactory(db_session)
