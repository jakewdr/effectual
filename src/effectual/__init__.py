import sys

USAGE: str = """Usage: efec [OPTIONS] COMMAND

Options:
  -h, --help  Show this message and exit.

Commands:
  dev   Bundles your source directory into a developer bundle
  dist  Bundles your source directory into a production bundle"""

DIST_HELP: str = """Usage: efec dist [OPTIONS]

  Bundles your source directory into a production bundle

Options:
  -h, --help  Show this message and exit."""

DEV_HELP: str = """Usage: efec dev [OPTIONS]

  Bundles your source directory into a developer bundle

Options:
  -h, --help  Show this message and exit."""


def __getattr__(name: str) -> object:
    if name == "bundleFiles":
        from .build import bundleFiles

        return bundleFiles
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def dist() -> None:
    """Bundles your source directory into a production bundle"""
    from . import build

    build.main()


def dev() -> None:
    """Bundles your source directory into a developer bundle"""
    from . import developer

    developer.main()


def main() -> None:
    args: list[str] = sys.argv[1:]

    if not args or args[0] in ("-h", "--help"):
        print(USAGE)
        return

    command: str = args[0]
    extraArgs: list[str] = args[1:]

    if command == "dist":
        if extraArgs in (["-h"], ["--help"]):
            print(DIST_HELP)
            return
        if extraArgs:
            print(
                f"Error: Got unexpected extra argument ({' '.join(extraArgs)}).",
                file=sys.stderr,
            )
            sys.exit(2)
        dist()
    elif command == "dev":
        if extraArgs in (["-h"], ["--help"]):
            print(DEV_HELP)
            return
        if extraArgs:
            print(
                f"Error: Got unexpected extra argument ({' '.join(extraArgs)}).",
                file=sys.stderr,
            )
            sys.exit(2)
        dev()
    else:
        print(f"Error: No such command '{command}'.\n\n{USAGE}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
