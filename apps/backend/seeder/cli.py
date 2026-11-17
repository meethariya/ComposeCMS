from __future__ import annotations

from app.core import validate_node_name


def prompt_mode() -> str:
    while True:
        raw = input(
            "Select database operation:\n"
            "1. Clean and seed\n"
            "2. Patch existing database\n"
            "> "
        ).strip()
        if raw in {"1", "2"}:
            return "clean" if raw == "1" else "patch"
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
