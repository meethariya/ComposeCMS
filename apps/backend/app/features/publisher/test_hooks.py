import asyncio
import os
from pathlib import Path


async def test_fault_point(point: str) -> None:
    if os.getenv("COMPOSECMS_TEST_FAULT_POINT") != point:
        return

    signal_file = os.getenv("COMPOSECMS_TEST_FAULT_SIGNAL")
    release_file = os.getenv("COMPOSECMS_TEST_FAULT_RELEASE")
    if not signal_file or not release_file:
        return

    Path(signal_file).parent.mkdir(parents=True, exist_ok=True)
    Path(signal_file).write_text(point, encoding="utf-8")

    async with asyncio.timeout(float(os.getenv("COMPOSECMS_TEST_FAULT_TIMEOUT", "60"))):
        while not Path(release_file).exists():
            await asyncio.sleep(0.05)


def record_worker_job_processing(job_id: str) -> None:
    output_file = os.getenv("COMPOSECMS_TEST_PROCESSING_RECORD")
    if not output_file:
        return

    path = Path(output_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as records:
        records.write(f"{job_id}\n")
