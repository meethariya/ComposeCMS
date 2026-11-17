import os


def main() -> int:
    os.environ["IS_SEEDER"] = "true"
    from .seed import main as seed_main

    return seed_main()


if __name__ == "__main__":
    raise SystemExit(main())
