from io import TextIOWrapper
from pathlib import Path
from typing import Any
from zlib import crc32

import rtoml

DEFAULT_CONFIG: dict[str, Any] = {
    "sourceDirectory": "./src/",
    "outputDirectory": "./dist/",
    "outputFileName": "bundle.pyz",
    "minification": True,
    "compressionLevel": 5,
}


def loadToml(tomlFile: str | Path) -> dict[str, Any]:
    """Loads a toml file from a specific path to a dictionary

    Args:
        pathToToml (str): Path of a toml file

    Raises:
        RuntimeError: Toml file is incorrectly configured
        RuntimeError: Toml file is can't be located

    Returns:
        dict[Any, Any]: Dictionary of toml file contents
    """
    try:
        with open(tomlFile, "r", encoding="utf-8") as file:
            return rtoml.load(file)
    except ValueError as e:
        raise RuntimeError(f"Invalid TOML in {tomlFile}: {e}")
    except FileNotFoundError:
        raise RuntimeError(f"TOML file {tomlFile} not found.")


def extractConfig(pyprojectData: dict[str, Any]) -> dict[str, Any]:
    """Extracts effectual config from parsed pyproject data

    Args:
        pyprojectData (dict[str, Any]): Parsed pyproject.toml dictionary

    Returns:
        dict[str, Any]: Dictionary containing effectual config
    """
    try:
        return pyprojectData["tool"]["effectual"]
    except KeyError:
        # TODO: Add Printed Warning here that defaults are being used
        return DEFAULT_CONFIG.copy()


def loadConfig(configPath: str = "./pyproject.toml") -> dict[str, Any]:
    """Loads effectual config from a file

    Args:
        configPath (str): Path to the config file

    Returns:
        dict[str, Any]: Dictionary containing effectual config
    """
    return extractConfig(loadToml(configPath))


def dumpHashes(hashesToDump: dict[str, dict[str, str]], file: TextIOWrapper) -> None:
    """Dumps hashes in a specific format to a toml file

    Args:
        hashesToDump (dict[str, dict[str, str]]): Dictionary of hashes to dump as toml
        file (TextIOWrapper): File object
    """
    rtoml.dump(hashesToDump, file, pretty=False)


def getHash(filePath: Path) -> str:
    """Creates a CRC32 hash with file size from a file

    Args:
        filePath (Path): Path to the file

    Returns:
        str: String of the hash
    """
    data: bytes = filePath.read_bytes()
    return f"{crc32(data):08x}-{len(data)}"
