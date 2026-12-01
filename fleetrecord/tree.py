"""Find and read the files the validator checks.

The validator checks every file under `data/` and `pages/` of one root folder.
The root is the repository, or any folder laid out like it, such as a fixture
or a planted bad example.

One check, CK-48, reads something else: the modules of the package itself,
under `fleetrecord/` of the same root. They are read as text and never run.

Written by an AI builder session (Claude) in step E2. Step E3 added the
reading of the package's modules.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

# The two folders `SPEC.md` asks the validator to check.
FOLDERS = ("data", "pages")

# The folder of the package, which `SPEC.md` names `fleetrecord`.
PACKAGE = "fleetrecord"


@dataclass(frozen=True)
class File:
    """One file under a checked folder.

    `path` is relative to the root and is written with `/` on every system.
    `content` is the parsed TOML. It is `None` when the file could not be read
    as TOML, and `unreadable` then says why.
    """

    path: str
    content: dict | None
    unreadable: str | None = None


def read_file(root: Path, path: Path) -> File:
    name = path.relative_to(root).as_posix()
    if path.suffix != ".toml":
        return File(name, None, "not a TOML file")
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return File(name, None, "not UTF-8")
    try:
        return File(name, tomllib.loads(text))
    except tomllib.TOMLDecodeError as error:
        return File(name, None, f"not valid TOML: {error}")


def read_tree(root: Path) -> list[File]:
    """Every file under the checked folders of a root, in a fixed order.

    A folder that does not exist holds no file. That is not an error here: the
    repository has no `data/` folder until a step writes the first data file.
    """
    files = []
    for folder in FOLDERS:
        top = root / folder
        if not top.is_dir():
            continue
        found = [path for path in top.rglob("*") if path.is_file()]
        files.extend(read_file(root, path) for path in found)
    return sorted(files, key=lambda file: file.path)


@dataclass(frozen=True)
class Module:
    """One Python file of the package under a root.

    `path` is relative to the root and is written with `/` on every system.
    `source` is the file's text. It is `None` when the file is not UTF-8.
    """

    path: str
    source: str | None


def read_modules(root: Path) -> list[Module]:
    """Every Python file under the package's folder of a root, in a fixed order.

    A root with no such folder holds no module. A fixture has none, and so
    does every planted example but the one for CK-48.
    """
    top = root / PACKAGE
    if not top.is_dir():
        return []
    modules = []
    for path in sorted(found for found in top.rglob("*.py") if found.is_file()):
        name = path.relative_to(root).as_posix()
        try:
            modules.append(Module(name, path.read_bytes().decode("utf-8")))
        except UnicodeDecodeError:
            modules.append(Module(name, None))
    return sorted(modules, key=lambda module: module.path)
