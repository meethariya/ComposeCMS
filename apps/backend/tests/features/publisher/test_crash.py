import asyncio
import os
import socket
import subprocess
import sys
from pathlib import Path
from uuid import UUID

import httpx
import pytest

from app.core.field_types.base import PublishStatus
from app.db.database import AsyncSessionLocal
from app.features.items.graphql import PublishItemInput
from app.features.publisher.models import PublishJob
from app.graphql.services import ServiceFactory

BACKEND_DIR = Path(__file__).resolve().parents[3]


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


async def wait_for_http(client: httpx.AsyncClient, timeout: float = 30) -> None:
    async with asyncio.timeout(timeout):
        while True:
            try:
                response = await client.get("/healthz")
                if response.status_code in {200, 503}:
                    return
            except httpx.TransportError:
                pass
            await asyncio.sleep(0.05)


async def wait_for_job(job_id: UUID, timeout: float = 30) -> PublishStatus:
    async with asyncio.timeout(timeout):
        while True:
            async with AsyncSessionLocal() as db:
                job = await db.get(PublishJob, job_id)
                assert job is not None
                if job.status in {PublishStatus.COMPLETED, PublishStatus.FAILED}:
                    return job.status
            await asyncio.sleep(0.05)


def start_app(
    port: int, point: str | None = None, tmp_path: Path | None = None
) -> subprocess.Popen:
    environment = os.environ.copy()
    environment["ENV_FILE"] = str(BACKEND_DIR / ".env.test")
    if point is not None and tmp_path is not None:
        environment["COMPOSECMS_TEST_FAULT_POINT"] = point
        environment["COMPOSECMS_TEST_FAULT_SIGNAL"] = str(tmp_path / "fault.signal")
        environment["COMPOSECMS_TEST_FAULT_RELEASE"] = str(tmp_path / "fault.release")
        environment["COMPOSECMS_TEST_FAULT_TIMEOUT"] = "60"

    return subprocess.Popen(
        [
            sys.executable,
            "-c",
            (
                "import asyncio, uvicorn; "
                f"config=uvicorn.Config('app.main:app', host='127.0.0.1', "
                f"port={port}, log_level='warning'); "
                "asyncio.run(uvicorn.Server(config).serve(), "
                "loop_factory=asyncio.SelectorEventLoop)"
            ),
        ],
        cwd=BACKEND_DIR,
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


@pytest.mark.parametrize(
    "point",
    [
        "claim_before_commit",
        "claim_after_commit",
        "edge_after_commit",
        "authoring_after_commit",
        "final_before_commit",
    ],
)
@pytest.mark.asyncio
async def test_process_crash_recovers_at_commit_boundary(
    tmp_path, publisher_workspace, db_session, point
):
    _, _, item = publisher_workspace
    port = free_port()
    process = start_app(port, point, tmp_path)

    try:
        async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{port}") as client:
            await wait_for_http(client)
            services = ServiceFactory(db_session)
            job = await services.publish_job.create_publish_job(
                PublishItemInput(
                    item_id=item.id,
                    include_children=False,
                    include_datasources=True,
                )
            )
            job_id = job.id

            signal = tmp_path / "fault.signal"
            async with asyncio.timeout(30):
                while not signal.exists():
                    await asyncio.sleep(0.05)
    finally:
        process.kill()
        process.wait(timeout=10)

    restarted_port = free_port()
    restarted = start_app(restarted_port)
    try:
        async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{restarted_port}") as client:
            await wait_for_http(client)
            status = await wait_for_job(job_id)
            assert status in {PublishStatus.COMPLETED, PublishStatus.FAILED}
    finally:
        restarted.terminate()
        restarted.wait(timeout=10)
