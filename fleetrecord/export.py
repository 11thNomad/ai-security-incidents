"""Write the public tree: `python -m fleetrecord export --out <folder>`.

`SPEC.md`, "The public tree", says what the tree is: every tracked file of
the working repository as it stands, except that an entry or guide section
still in the state `draft` is written as a stub that holds its `id` or `key`,
its `kind` and its state, and nothing of its text. Exit criterion 8 says when
the command passes: it exits 0 only if the tree it wrote passes `validate
--root <folder>` and holds no text of a `draft` entry or guide section.

The command publishes nothing. It opens no connection and reads no clock.
Publishing the tree is the owner's act, and the README gives the owner's
steps.

Where the spec left a point open, the command takes a reading. Step E8's
report lists each:

- A tracked file is one that git lists for the root, with `git ls-files`. The
  root must be the top folder of its own git work tree. Otherwise git would
  list the files of another repository, or none.
- "As it stands" is the file's bytes in the working tree, as they are when
  the command runs. A change that is not committed goes into the tree. A
  tracked file that is missing from the working tree, or is not a plain file,
  stops the command before it writes anything.
- An entry or a guide section is any file under `data/fleets/`,
  `data/adjacent/`, `data/attacks/`, `data/methods/` or `data/guide/`, the
  folders "Repository layout" names. If the state of one cannot be read, the
  command cannot tell whether it is a draft. So it writes nothing, and says
  which file it is. A missing answer is never read as "no".
- A stub holds the draft's `id` or `key` where its file gives one, its `kind`,
  and a `publication` table with its state, and a comment that says it is a
  stub. `data/guide/overview.toml` has no key, so its stub has none.
- A text of a draft is a string in it, outside its `publication` table, of
  four words or more. Shorter strings are keys, values from fixed lists,
  names and short labels, which other files may hold by right. A text that a
  draft shares with an entry that is not a draft is not counted: that entry's
  text goes into the tree whole. The command looks for each text in every
  other file of the tree, with runs of white space read as one space, and in
  the strings of each TOML file as TOML reads them. It names the file and the
  draft, and never prints the text.
- The folder to write is empty, or does not exist, and is outside the root,
  so that the tree is never tracked by the repository it comes from.

Until step E9 the validator has no format for an entry. So a tree that holds
the stub of a draft entry does not pass `validate`, and the command exits 1
for it. This repository has no entry yet.

Written by an AI builder session (Claude) in step E8.
"""

from __future__ import annotations

import os
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from fleetrecord import tomltext
from fleetrecord.validator import validate

# The folders that hold entries and guide sections, as "Repository layout"
# gives them.
ENTRY_FOLDERS = ("data/fleets", "data/adjacent", "data/attacks", "data/methods", "data/guide")

DRAFT = "draft"

# The fewest words a string holds to count as a text of a draft.
TEXT_WORDS = 4

STUB_NOTE = (
    "# A stub, written by `python -m fleetrecord export`. The entry or guide section is in the "
    "state `draft`, so the public tree holds its ID or key, its kind and its state, and nothing "
    'of its text (SPEC.md, "The public tree").\n'
)


@dataclass
class Outcome:
    """What the command prints, and its exit code."""

    lines: list[str]
    code: int


@dataclass
class Planned:
    """One file of the tree before it is written: its path, its bytes, and
    whether it is the stub of a draft."""

    path: str
    data: bytes
    stub: bool = False


@dataclass
class Plan:
    """Every file of the tree, the texts of the drafts, and what stops the
    command before anything is written."""

    files: list[Planned] = field(default_factory=list)
    # Each text of a draft, with the drafts that hold it.
    texts: dict[str, set[str]] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)


class NotARepository(Exception):
    """The root is not the top folder of a git work tree, or git cannot be run."""


def is_entry(path: str) -> bool:
    """Whether a path under the root is in a folder that holds entries or
    guide sections."""
    return any(path.startswith(folder + "/") for folder in ENTRY_FOLDERS)


def _git(root: Path, *args: str) -> bytes:
    try:
        ran = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    except OSError as error:
        raise NotARepository(f"git could not be run: {error.strerror or error}") from None
    if ran.returncode != 0:
        raise NotARepository("git does not take the root as a work tree")
    return ran.stdout


def _same(one: Path, other: Path) -> bool:
    return os.path.normcase(str(one.resolve())) == os.path.normcase(str(other.resolve()))


def tracked(root: Path) -> list[str]:
    """Every file git tracks for a root, as paths under it written with `/`,
    in a fixed order. The root must be the top folder of its work tree."""
    top = _git(root, "rev-parse", "--show-toplevel").decode("utf-8").strip()
    if not top or not _same(Path(top), root):
        raise NotARepository("the root is not the top folder of its own git work tree")
    listed = _git(root, "ls-files", "-z").decode("utf-8").split("\0")
    return sorted(path for path in listed if path)


def words(text: str) -> str:
    """A text with each run of white space written as one space."""
    return " ".join(text.split())


def strings(value: object) -> list[str]:
    """Every string in a parsed TOML value, in the order of the file."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [found for item in value.values() for found in strings(item)]
    if isinstance(value, list):
        return [found for item in value for found in strings(item)]
    return []


def texts_of(content: dict) -> set[str]:
    """The texts of an entry or guide section: each string outside its
    `publication` table that holds four words or more, with its white space
    read as single spaces."""
    found = set()
    for name, value in content.items():
        if name == "publication":
            continue
        for text in strings(value):
            text = words(text)
            if len(text.split(" ")) >= TEXT_WORDS:
                found.add(text)
    return found


def stub(content: dict) -> str:
    """The stub of a draft: its `id` or `key`, its `kind` and its state."""
    lines = [STUB_NOTE]
    for name in ("id", "key"):
        if name in content:
            lines.append(f"{name} = {tomltext.text(content[name])}\n")
    lines.append(f"kind = {tomltext.text(content['kind'])}\n")
    lines.append(f"\n[publication]\nstate = {tomltext.text(DRAFT)}\n")
    text = "".join(lines)
    wanted = {name: content[name] for name in ("id", "key", "kind") if name in content}
    wanted["publication"] = {"state": DRAFT}
    if tomllib.loads(text) != wanted:
        raise ValueError("the stub does not read back as what it was meant to hold")
    return text


def _state(path: str, data: bytes) -> tuple[dict | None, str | None, str]:
    """An entry's content and state, or `None` and the reason the state
    cannot be read."""
    try:
        content = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError):
        return None, None, f"{path} is not a TOML file in UTF-8"
    publication = content.get("publication")
    state = publication.get("state") if isinstance(publication, dict) else None
    if not isinstance(state, str):
        return None, None, f"{path} gives no state in its `publication` table"
    if state == DRAFT:
        if not isinstance(content.get("kind"), str):
            return None, None, f"{path} is a draft that gives no `kind`"
        for name in ("id", "key"):
            if name in content and not isinstance(content[name], str):
                return None, None, f"{path} is a draft whose `{name}` is not a string"
    return content, state, ""


def plan(root: Path) -> Plan:
    """Every file of the public tree of a root, before any is written."""
    planned = Plan()
    drafts: dict[str, set[str]] = {}
    shown: set[str] = set()
    for path in tracked(root):
        source = root / path
        if source.is_symlink() or not source.is_file():
            planned.problems.append(f"{path} is tracked, and is not a plain file in the working tree")
            continue
        data = source.read_bytes()
        if not is_entry(path):
            planned.files.append(Planned(path, data))
            continue
        content, state, why = _state(path, data)
        if content is None:
            planned.problems.append(
                f"{why}, so the command cannot tell whether it is a draft"
            )
            continue
        if state == DRAFT:
            planned.files.append(Planned(path, stub(content).encode("utf-8"), stub=True))
            for text in texts_of(content):
                drafts.setdefault(text, set()).add(path)
        else:
            planned.files.append(Planned(path, data))
            shown |= texts_of(content)
    planned.texts = {text: paths for text, paths in drafts.items() if text not in shown}
    return planned


def _haystacks(path: str, data: bytes) -> list[str]:
    """What a file of the tree is searched in: its text, with white space
    read as single spaces, and, for a TOML file, its strings as TOML reads
    them."""
    text = data.decode("utf-8", errors="replace")
    found = [words(text)]
    if path.endswith(".toml"):
        try:
            found.append("\n".join(words(one) for one in strings(tomllib.loads(text))))
        except tomllib.TOMLDecodeError:
            pass
    return found


def draft_text_found(planned: Plan) -> list[tuple[str, str]]:
    """Each file of the tree that holds a text of a draft, with the draft:
    pairs of the file's path and the draft's path, in a fixed order."""
    found = set()
    for one in planned.files:
        if one.stub:
            continue
        searched = _haystacks(one.path, one.data)
        for text, paths in planned.texts.items():
            if any(text in haystack for haystack in searched):
                found |= {(one.path, draft) for draft in paths}
    return sorted(found)


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
    except ValueError:
        return False
    return True


def export(root: Path, out: Path) -> Outcome:
    """Write the public tree of a root into a folder outside it."""
    if _inside(out, root):
        return Outcome(
            ["export: the folder to write is inside the root, and the tree is written outside it"], 2
        )
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        return Outcome(
            ["export: the folder to write is not an empty folder, and the export writes over nothing"],
            2,
        )
    try:
        planned = plan(root)
    except NotARepository as error:
        return Outcome([f"export: {error}, so nothing was written"], 2)
    if planned.problems:
        return Outcome(
            [f"export: {problem}" for problem in planned.problems]
            + ["export: nothing was written"],
            1,
        )
    out.mkdir(parents=True, exist_ok=True)
    for one in planned.files:
        target = out / one.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(one.data)
    stubs = sum(1 for one in planned.files if one.stub)
    lines = [
        f"export: wrote {len(planned.files)} files, {stubs} of them "
        f"{'a stub' if stubs == 1 else 'stubs'} of drafts. Nothing was published"
    ]
    result = validate(out)
    lines += [refusal.line() for refusal in result.refusals]
    if not result.passed:
        lines.append("export: the tree does not pass `validate`")
    leaks = draft_text_found(planned)
    lines += [f"export: {path} holds a text of the draft {draft}" for path, draft in leaks]
    if result.passed and not leaks:
        lines.append("export: the tree passes `validate` and holds no text of a draft")
        return Outcome(lines, 0)
    return Outcome(lines, 1)
