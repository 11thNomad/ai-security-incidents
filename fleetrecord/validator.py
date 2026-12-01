"""Run every check on the files of one root.

Written by an AI builder session (Claude) in step E2. Step E3 added the
package's own modules, which CK-48 reads. Step E6 added a release, which runs
the checks that hold only for a release as well, and let the build check the
data without reading the package's modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fleetrecord.checks import CHECKS, Refusal, Tree
from fleetrecord.tree import FOLDERS, read_modules, read_tree


@dataclass(frozen=True)
class Result:
    """What one run of the validator found: how many files it checked, and
    every refusal, in a fixed order. The files pass only when there is none."""

    files: int
    refusals: list[Refusal]

    @property
    def passed(self) -> bool:
        return not self.refusals


def _given(refusal: Refusal, chosen: set[str], folder: str | None) -> bool:
    """Whether a refusal is about a file, or a folder, that the run covers.

    A refusal of the record as a whole names a folder, written with a `/` at
    its end, such as `data/comparisons/`. It is given when no folder is named,
    or when the folder named holds it.
    """
    if refusal.file.endswith("/"):
        return folder is None or refusal.file.startswith(f"{folder}/")
    return refusal.file in chosen


def validate(
    root: Path, folder: str | None = None, release: bool = False, modules: bool = True
) -> Result:
    """Check every file under `data/` and `pages/` of a root, or under one of
    the two when `folder` names it.

    The checks always read both folders, because a file in one may point to a
    file in the other. `folder` only limits which files' refusals are given.

    One check, CK-48, reads the modules of the package under the root. Their
    refusals are given when no folder is named, and they count as files
    checked then. With `modules` false the modules are not read: the build
    reads nothing but `data/` and `pages/`.

    With `release` true, the checks that hold only for a release run as well.
    """
    if folder is not None and folder not in FOLDERS:
        raise ValueError(f"not a checked folder: {folder!r}")
    tree = Tree(read_tree(root), read_modules(root) if modules else [])
    chosen = {
        file.path for file in tree.files if folder is None or file.path.startswith(f"{folder}/")
    }
    if folder is None:
        chosen |= {module.path for module in tree.modules}
    refusals = {
        refusal
        for check in CHECKS
        if release or not check.release
        for refusal in check.run(tree)
    }
    return Result(
        len(chosen), sorted(refusal for refusal in refusals if _given(refusal, chosen, folder))
    )
