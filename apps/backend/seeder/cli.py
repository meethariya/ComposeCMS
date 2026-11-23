from __future__ import annotations

import argparse
import asyncio
from typing import Literal

from app.core import validate_node_name

from .seed import seed
from .util import MODES, normalize_seed_name


def prompt_mode() -> Literal["CLEAN", "PATCH"]:
    while True:
        raw = input(
            "Select database operation:\n1. Clean and seed\n2. Patch existing database\n> "
        ).strip()
        if raw in {"1", "2"}:
            return "CLEAN" if raw == "1" else "PATCH"
        print("Please choose 1 or 2.")


def prompt_project_name() -> str:
    while True:
        raw = input("Project name: ").strip()
        if not raw:
            print("Project name cannot be empty.")
            continue

        try:
            validate_node_name(raw)
        except ValueError as exc:
            print(f"Invalid project name: {exc}")
            continue

        return raw


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed ComposeCMS project data.")
    parser.add_argument("--project", dest="project_name", help="Project name to seed.")
    parser.add_argument(
        "--mode",
        choices=["CLEAN", "PATCH"],
        help="clean removes the project and recreates it; patch leaves existing nodes in place.",
    )
    parser.add_argument(
        "--no-prompt",
        action="store_true",
        help="Do not prompt when project or mode are provided through flags.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    project_name = args.project_name
    mode = args.mode

    if not project_name and not args.no_prompt:
        project_name = normalize_seed_name(prompt_project_name())

    elif not project_name:
        raise SystemExit("A project name is required when --no-prompt is used.")

    if (not mode or mode not in MODES) and not args.no_prompt:
        mode = prompt_mode()
    elif not mode:
        raise SystemExit("A seeding mode is required when --no-prompt is used.")

    asyncio.run(seed(mode, project_name))
    return 0
