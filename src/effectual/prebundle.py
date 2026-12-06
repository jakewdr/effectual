import os
import subprocess
from pathlib import Path

from .colors import errorColor, tagColor
from .tomlHash import loadToml


def preparePackages() -> None:
    """Installs relevant dependencies"""
    try:
        packages: list[str] = (
            loadToml("./pyproject.toml").get("project").get("dependencies")  # ty: ignore[ missing-union-attribute]
        )

        if len(packages) != 0:
            arguments: list[str] = ["--no-compile", "--quiet", "--no-binary=none"]

            pathToInstallTo: str = "./.effectual_cache/cachedPackages"

            if Path(pathToInstallTo).exists():
                __import__("shutil").rmtree(pathToInstallTo)  # Lazy import

            subprocess.run(
                [
                    "uv",
                    "pip",
                    "install",
                    *packages,
                    *arguments,
                    "--target",
                    pathToInstallTo,
                ],
                check=True,
            )

    except ConnectionError:
        print(errorColor("No internet connection"))
