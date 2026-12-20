
import sys


def main():
    if "--cli" in sys.argv[1:]:
        sys.argv.remove("--cli")

        from .cli import main as cli_main

        return cli_main()

    from .gui import main as gui_main

    return gui_main()


if __name__ == "__main__":
    sys.exit(main())
