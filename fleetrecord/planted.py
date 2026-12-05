"""Run the validator on every planted bad example.

`SPEC.md` asks for at least one planted bad example for each mechanical check:
a small invented set of files under `tests/planted/` that breaks that check
and no other. Each example is one folder, laid out like a repository.

An example names its check by its folder's name: it starts with the check's
ID, then a hyphen, then a few words in lower case, such as `CK-07-ipv4`. Step
E2 chose that, and the spec has said so since 2026-11-22.

The command passes only if every check the validator builds has an example,
every example is refused, and each is refused by its own check and by no
other. It knows nothing of the checks that later steps will build.

A check that holds only for a release, such as CK-52, refuses nothing unless
the validator is asked for a release. So an example planted for such a check
is validated as a release. Every other example is validated as before. Step
E6 added that.

Since step T3 the validator builds checks of the timeline too, whose IDs
start with `TL-`, such as TL-01. Their examples are named in the same way, as
in `TL-01-no-sentence`.

Written by an AI builder session (Claude) in step E2, and in step E6, and in
step T3.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from fleetrecord.checks import CHECKS
from fleetrecord.validator import validate

FOLDER = ("tests", "planted")
EXAMPLE_NAME = re.compile(r"((?:CK|TL)-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True)
class Outcome:
    """What the command prints, and whether every condition held."""

    lines: list[str]
    passed: bool


def _listed(ids: list[str]) -> str:
    return ids[0] if len(ids) == 1 else ", ".join(ids[:-1]) + " and " + ids[-1]


def run_planted(root: Path) -> Outcome:
    """Validate each folder under `tests/planted/` of a root."""
    built = {check.id: check for check in CHECKS}
    lines: list[str] = []
    failures = 0
    with_example: set[str] = set()

    def note(passed: bool, subject: str, message: str) -> None:
        nonlocal failures
        failures += 0 if passed else 1
        lines.append(f"{'ok    ' if passed else 'FAILED'}  {subject}: {message}")

    folder = root.joinpath(*FOLDER)
    # A file is not an example, so only folders are looked at.
    examples = sorted(
        (path for path in folder.iterdir() if path.is_dir()) if folder.is_dir() else [],
        key=lambda path: path.name,
    )
    if not folder.is_dir():
        note(False, "/".join(FOLDER), "no such folder")
    for example in examples:
        named = EXAMPLE_NAME.fullmatch(example.name)
        if not named:
            note(False, example.name, "its name does not start with a check's ID and a hyphen")
            continue
        wanted = named.group(1)
        if wanted not in built:
            note(False, example.name, f"planted for {wanted}, which the validator does not build")
            continue
        with_example.add(wanted)
        refusals = validate(example, release=built[wanted].release).refusals
        refusing = sorted({refusal.check for refusal in refusals})
        others = [check for check in refusing if check != wanted]
        if not refusing:
            note(False, example.name, "not refused")
        elif wanted not in refusing:
            note(False, example.name, f"refused by {_listed(others)}, and not by {wanted}")
        elif others:
            note(False, example.name, f"refused by {wanted}, and also by {_listed(others)}")
        else:
            note(True, example.name, f"refused by {wanted} and by no other check")
        lines.extend(f"          {refusal.line()}" for refusal in refusals)
    for check in CHECKS:
        if check.id not in with_example:
            note(False, f"{check.id} {check.name}", "no planted example")
    lines.append(
        f"planted: {len(CHECKS)} checks built, {len(examples)} example folders, "
        f"{failures} failed"
    )
    return Outcome(lines, failures == 0)
