import subprocess
from pathlib import Path

from .colors import errorColor


def installRequirements(requirements: str, targetPath: Path) -> None:
    """Installs pinned requirements from uv's cache, falling back to online if needed

    Args:
        requirements (str): Pinned requirements text exported from uv.lock
        targetPath (Path): Directory to install the packages into
    """
    installArgs: list[str] = [
        "uv",
        "pip",
        "install",
        "--requirements",
        "-",
        "--no-deps",
        "--no-compile",
        "--quiet",
        "--no-binary=none",
        "--target",
        str(targetPath),
    ]

    try:
        subprocess.run(
            [*installArgs, "--offline"],
            input=requirements,
            text=True,
            stderr=subprocess.DEVNULL,
            check=True,
        )
    except subprocess.CalledProcessError:
        try:
            subprocess.run(
                installArgs,
                input=requirements,
                text=True,
                check=True,
            )
        except subprocess.CalledProcessError:
            print(errorColor("No internet connection"))


def preparePackages(packages: list[str] | None = None) -> None:
    """Installs locked runtime dependencies without re-resolving against PyPI

    Args:
        packages (list[str] | None): Project dependencies list, or None to load from
            pyproject.toml
    """
    if packages is None:
        from .tomlHash import loadToml

        project: dict[str, object] = loadToml("./pyproject.toml").get("project", {})
        deps = project.get("dependencies", [])
        packages = deps if isinstance(deps, list) else []

    pathToInstallTo = Path("./.effectual_cache/cachedPackages")
    if pathToInstallTo.exists():
        __import__("shutil").rmtree(pathToInstallTo)  # Lazy import

    if not packages:
        return

    try:
        exported = subprocess.run(
            [
                "uv",
                "export",
                "--frozen",
                "--no-dev",
                "--no-hashes",
                "--no-emit-project",
                "--no-header",
                "--no-annotate",
                "--quiet",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError:
        print(errorColor("Failed to export dependencies from uv.lock"))
        return

    requirements: str = exported.stdout.strip()
    if requirements:
        installRequirements(requirements, pathToInstallTo)
