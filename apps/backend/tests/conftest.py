import asyncio
import os
import shutil
import subprocess
import sys
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any, cast

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

BACKEND_DIR = Path(__file__).resolve().parents[1]
TEST_ENV_FILE = BACKEND_DIR / ".env.test"
os.environ["ENV_FILE"] = str(TEST_ENV_FILE)
_hidden_asyncio_callspecs: dict[str, object] = {}


def pytest_asyncio_loop_factories() -> dict[str, Callable[[], asyncio.AbstractEventLoop]]:
    return {"selector": asyncio.SelectorEventLoop}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        callspec = getattr(item, "callspec", None)
        if callspec is not None and set(callspec.params) == {"_asyncio_loop_factory"}:
            _hidden_asyncio_callspecs[item.nodeid] = callspec
            delattr(item, "callspec")


def pytest_runtest_setup(item: pytest.Item) -> None:
    callspec = _hidden_asyncio_callspecs.get(item.nodeid)
    if callspec is not None:
        cast(Any, item).callspec = callspec


def pytest_runtest_teardown(item: pytest.Item) -> None:
    if item.nodeid in _hidden_asyncio_callspecs:
        delattr(item, "callspec")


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


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    del session, exitstatus
    shutil.rmtree(BACKEND_DIR / ".pytest-tmp", ignore_errors=True)


@pytest.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    from app.db.database import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        yield session


@pytest.fixture
def services(db_session: AsyncSession):
    from app.graphql.services import ServiceFactory

    return ServiceFactory(db_session)
