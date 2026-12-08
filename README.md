# effectual

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=fff)](#) [![MIT License](https://img.shields.io/badge/MIT%20License-FFFFFF)](#) [![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

*/ɪˈfek.tʃu.əl/ meaning effective and successful*

## Why?

To create portable Python executable file without having to make a platform specific executable (with tools such as [pyinstaller](https://pyinstaller.org/en/stable/) or [nuitka](https://nuitka.net/)) or a .pyz archive without dependencies

## When not to use this

- Environment specific code, for example something that won't run on a slightly different Python version or operating system
- The output bundle needs to include packages that aren't mostly written in python (such as packages written with [maturin](https://github.com/pyo3/maturin)) and packages which ship C code

# Setup

## Template

If you want minimal setup then you can use the [effectual-template](https://github.com/effectualpy/effectual-template) (this will be revamped soon)

## DIY

First make sure you have uv [installed](https://docs.astral.sh/uv/getting-started/installation/#installation-methods) and [updated](https://docs.astral.sh/uv/getting-started/installation/#upgrading-uv)

If you haven't already created a project run:

    uv init

Then to install effectual run:

    uv add effectual --dev

Finally add the following lines to your pyproject.toml

```TOML
[tool.effectual]

sourceDirectory = "./src/"
outputDirectory =  "./dist/"
outputFileName = "bundle.pyz"
minification = true
compressionLevel = 5
```

Note you must have a \_\_main\_\_.py file in the source directory as .pyz archives need one as an entrypoint

# Bundling

## For distribution

To build a distributable .pyz file run:

    uv run efec dist

This is like what what [Rollup](https://rollupjs.org/) does for Vite

## Development

To bundle in dev mode with reload:

    uv run efec dev

This is like what [esBuild](https://esbuild.github.io/) does for Vite

# Building from source

### Requirements

To build effectual from source you need two cli tools:

1) [uv](https://docs.astral.sh/uv/#getting-started)
2) [justfile](https://just.systems/man/en/installation.html)

### Process

1) cd to the project root directory and run:

        just setup


2) Then to build a distributable tar.gz and wheel:

        just build

Alternatively you can use the included rust-just by prepending `uv run` e.g.

```
uv run just <command>
```
