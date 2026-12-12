import os
import zipfile
from pathlib import Path
from time import perf_counter
from typing import Any

from .colors import completeColor, fileColor, folderColor, tagColor
from .tomlHash import dumpHashes, extractConfig, getHash, loadToml


def bundleFiles(
    sourceDirectory: Path = Path("./src/"),
    outputDirectory: Path = Path("./out"),
    outputFileName: str = "bundle.pyz",
    compressionLevel: int = 5,
    minification: bool = True,
    freshHash: bool = False,
) -> None:
    """Bundles dependencies and scripts into a single .pyz archive

    Args:
        sourceDirectory (Path): Source directory which must contain a __main__.py script
        outputDirectory (Path): Output directory for the bundle
        outputFileName (str): Name of the output bundle
        compressionLevel (int): Compression level for the bundle from 0-9
        minification (bool): If the scripts should be minified
        freshHash (bool): Is the pyproject hash different then previously?
    """
    Path(outputDirectory).mkdir(parents=True, exist_ok=True)
    outputPath: Path = Path(outputDirectory / outputFileName)
    # TODO check for trailing slash

    totalSize: int = int(0)
    SKIP = frozenset({".pyc", ".pyd", ".pyi", ".exe", ".typed", ".so", ".lock"})

    if minification:
        from .minification import minifyFile, minifyToString

    compression: int = (
        zipfile.ZIP_STORED if compressionLevel == 0 else zipfile.ZIP_DEFLATED
    )
    compressLevel: int | None = None if compressionLevel == 0 else compressionLevel

    with zipfile.ZipFile(
        outputPath,
        "w",
        compresslevel=compressLevel,
        compression=compression,  # Other forms of compression aren't supported
    ) as bundler:
        cachePath: Path = Path("./.effectual_cache/cachedPackages")
        if cachePath.exists():
            if any(Path.iterdir(cachePath)):
                print(f"{tagColor('bundling')}   || uv dependencies")
                for root, dirs, files in os.walk(cachePath):
                    dirs[:] = [
                        dir
                        for dir in dirs
                        if dir != "__pycache__" and not dir.endswith(".dist-info")
                    ]
                    rootPath = Path(root)
                    for name in files:
                        filePath = rootPath / name
                        totalSize += filePath.stat().st_size
                        if filePath.suffix in SKIP:
                            continue
                        elif filePath.suffix == ".py" and minification and freshHash:
                            minifyFile(filePath)
                        arcName: str = str(filePath.relative_to(cachePath))
                        bundler.write(filePath, arcname=arcName)

        for pyFile in Path(sourceDirectory).rglob("*.py"):
            print(f"{tagColor('bundling')}   || {pyFile.name} {fileColor(pyFile)}")
            if minification:
                fileContents = minifyToString(pyFile)
                bundler.writestr(zinfo_or_arcname=pyFile.name, data=fileContents)
            else:
                bundler.write(pyFile, arcname=pyFile.name)

    print(f"{tagColor('OUTPUT')}     || {outputFileName}")
    print(f"{folderColor(totalSize)} -> {fileColor(outputPath)}")


def main() -> None:
    """Entrypoint

    Raises:
        RuntimeError: In the event there is no source directory
    """

    pyprojectData: dict[str, Any] = loadToml("./pyproject.toml")
    configData: dict[str, Any] = extractConfig(pyprojectData)

    sourceDirectory: Path = Path(configData.get("sourceDirectory", "src/"))
    outputDirectory: Path = Path(configData.get("outputDirectory", "out/"))
    outputFileName: str = configData.get("outputFileName", "bundle.pyz")
    compressionLevel: int = max(
        0, min(9, configData.get("compressionLevel", 5))
    )  # Default level if not set
    minification: bool = configData.get("minification", True)

    if not sourceDirectory.is_dir():
        raise RuntimeError(
            f"Source directory {sourceDirectory} does not exist or is not a directory."
        )

    uvHashPath: Path = Path("./.effectual_cache/pyprojectHash.toml")
    currentHash: dict[str, dict[str, str]] = dict()

    startTime = perf_counter()

    Path("./.effectual_cache/").mkdir(parents=True, exist_ok=True)
    try:
        with open(Path("./.effectual_cache/CACHEDIR.TAG"), "x") as file:
            file.write("Signature: 8a477f597d28d172789f06886806bc55")
    except FileExistsError:
        pass
    currentHash["hashes"] = dict()
    currentHash["hashes"]["pyproject"] = getHash(Path("./pyproject.toml"))
    currentHash["hashes"]["lock"] = getHash(Path("./uv.lock"))

    freshHash: bool = True  # Whether or not to re-optimise deps

    if uvHashPath.exists():
        lastHash: dict[str, Any] | None = loadToml(uvHashPath).get("hashes")
        if currentHash["hashes"] == lastHash:
            freshHash = False

    if freshHash:
        with open(uvHashPath, "w", encoding="utf-8") as file:
            dumpHashes(currentHash, file)
        from .prebundle import preparePackages

        dependencies: list[str] = pyprojectData.get("project", {}).get("dependencies", [])
        preparePackages(dependencies)

    bundleFiles(
        sourceDirectory,
        outputDirectory,
        outputFileName,
        compressionLevel,
        minification,
        freshHash,
    )
    endTime = perf_counter()

    print(completeColor(f"Completed in {endTime - startTime:.4f}s"))


if "__main__" == __name__:
    main()
