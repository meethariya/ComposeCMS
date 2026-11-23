import os


def main() -> int:
    os.environ["IS_SEEDER"] = "true"
    from .cli import main as cli_main

    return cli_main()


if __name__ == "__main__":
    main()
