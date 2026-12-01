"""The export command: `python -m fleetrecord export --out <folder>`.

`SPEC.md`, "The public tree", says what the tree is, and exit criterion 8
says when the command passes. These tests export invented roots, each made
a git repository of its own in a test's folder, and this repository. They
read the trees written, and open no network connection.

The repository has no entry, so its tree holds no stub. The stub rule is
tested on invented entries, set in 2031, with addresses reserved for
examples. The validator has no format for an entry until step E9, so a tree
that holds an entry's stub does not pass `validate`, and the tests say so.

Written by an AI builder session (Claude) in step E8.
"""

from __future__ import annotations

import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest

from fleetrecord import export
from support import GOOD, REPO_ROOT, run_command, write

# An invented draft fleet record, in the format of `SPEC.md`. Its ID is the
# one the spec reserves for invented examples. Its texts are made up.
DRAFT_SUMMARY = (
    'The Invented Collective reports that automated agents posted "about 4,000" questions '
    "to a hobby forum over three weeks in 2031."
)
DRAFT_CLAIM = "The Invented Collective says automated agents posted questions to the forum."
SHARED_TITLE = "Automated questions on an invented hobby forum"
DRAFT_FLEET = f"""\
# Invented example. Every party, source and event here is made up.
id = "F-000"
kind = "fleet"
name = "Automated questions on an invented forum"
summary = {export.tomltext.text(DRAFT_SUMMARY)}
found_by = ["the forum's public post listings"]
status = "reported"

[[sources]]
key = "s1"
publisher = "The Invented Collective"
title = "{SHARED_TITLE}"
url = "https://collective.example/reports/forum-questions"
published = 2031-04-02
kind = "first_report"
readings = []
not_opened = "not_tried"

[[claims]]
key = "c1"
core = true
claim = "{DRAFT_CLAIM}"
sources = ["s1"]
shows = "The report links the forum's public post listings, which show when each post was made."
rests_on = []
status = "reported"

[publication]
state = "draft"
last_checked = 2031-04-10
last_checked_by = "ai-compiler"
replies = []
"""

# An invented attack entry that is not a draft. It cites the same source
# title as the draft, so that title is no text of a draft alone.
PUBLISHABLE_TITLE_LINE = f'title = "{SHARED_TITLE}"'
PUBLISHABLE_ATTACK = f"""\
# Invented example. Every party, source and event here is made up.
id = "X-000"
kind = "attack"
name = "Claimed agent attack on an invented mail sign-in"
summary = "The Invented Research Group reports that an agent got into its own test accounts in 2031."

[[sources]]
key = "s1"
publisher = "The Invented Collective"
{PUBLISHABLE_TITLE_LINE}
url = "https://collective.example/reports/forum-questions"
published = 2031-04-02
kind = "first_report"
readings = []
not_opened = "not_tried"

[publication]
state = "publishable"
last_checked = 2031-06-25
last_checked_by = "ai-compiler"
replies = []
"""

DRAFT_SECTION = """\
# Invented example. The signs are made up.
key = "forums"
kind = "guide_section"
audience = "If you run a public forum in 2031"
order = 1
methods = ["M-00"]
unverified = []

[[signs]]
text = "Many new accounts in one invented day that each post a single question."
basis = "reported"

[publication]
state = "draft"
last_checked = 2031-04-10
last_checked_by = "ai-compiler"
replies = []
"""

DRAFT_OVERVIEW = """\
# Invented example. The cautions are made up.
kind = "guide_overview"

[[cautions]]
text = "No sign in this invented guide has been tested against real traffic."

[publication]
state = "draft"
last_checked = 2031-04-10
last_checked_by = "ai-compiler"
replies = []
"""

FLEET = "data/fleets/F-000.toml"
ATTACK = "data/attacks/X-000.toml"
SECTION = "data/guide/forums.toml"
OVERVIEW = "data/guide/overview.toml"


def git(root: Path, *args: str) -> str:
    ran = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=True
    )
    return ran.stdout


def repository(folder: Path, extra: dict[str, str] | None = None, source: Path = GOOD) -> Path:
    """A copy of an invented root, with more files, made a git repository of
    its own whose every file is tracked. Nothing is committed: git tracks a
    file once it is added."""
    root = folder / "repository"
    shutil.copytree(source, root)
    for name, text in (extra or {}).items():
        write(root, name, text)
    git(root, "init", "-q")
    git(root, "add", "--all")
    return root


def with_entries(folder: Path) -> Path:
    return repository(
        folder,
        {FLEET: DRAFT_FLEET, ATTACK: PUBLISHABLE_ATTACK, SECTION: DRAFT_SECTION, OVERVIEW: DRAFT_OVERVIEW},
    )


def files_under(folder: Path) -> dict[str, bytes]:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


# A root with no entry


def test_the_tree_of_the_good_fixture_is_every_tracked_file_byte_for_byte(tmp_path: Path) -> None:
    root = repository(tmp_path, {".gitignore": "*.log\n"})
    # A file git does not track, and one it ignores, stay out.
    write(root, "notes.txt", "Invented notes, never added.\n")
    write(root, "run.log", "Invented log, ignored.\n")
    out = tmp_path / "tree"
    outcome = export.export(root, out)
    assert outcome.code == 0, outcome.lines
    tracked = git(root, "ls-files").split()
    written = files_under(out)
    assert sorted(written) == sorted(tracked)
    assert "notes.txt" not in written and "run.log" not in written
    for name, data in written.items():
        assert data == (root / name).read_bytes(), name
    assert outcome.lines == [
        f"export: wrote {len(tracked)} files, 0 of them stubs of drafts. Nothing was published",
        "export: the tree passes `validate` and holds no text of a draft",
    ]


def test_a_change_that_is_not_committed_goes_into_the_tree_as_it_stands(tmp_path: Path) -> None:
    # The file is tracked, and then changed. The change is in neither git's
    # index nor a commit, and the tree holds it.
    root = repository(tmp_path)
    notices = root / "pages" / "notices.toml"
    notices.write_bytes(notices.read_bytes().replace(b"Invented standing line", b"Invented changed line"))
    out = tmp_path / "tree"
    assert export.export(root, out).code == 0
    assert (out / "pages" / "notices.toml").read_bytes() == notices.read_bytes()


def test_the_command_line_writes_the_tree_of_the_folder_it_is_run_in(tmp_path: Path) -> None:
    root = repository(tmp_path)
    out = tmp_path / "tree"
    ran = run_command("export", "--out", str(out), cwd=root)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert ran.stdout.splitlines()[-1] == "export: the tree passes `validate` and holds no text of a draft"
    assert sorted(files_under(out)) == sorted(git(root, "ls-files").split())


# The stub rule, on invented entries


def test_a_draft_is_written_as_a_stub_that_holds_nothing_of_its_text(tmp_path: Path) -> None:
    root = with_entries(tmp_path)
    before = (root / FLEET).read_bytes()
    out = tmp_path / "tree"
    outcome = export.export(root, out)
    assert outcome.lines[0].endswith("3 of them stubs of drafts. Nothing was published")
    stubs = {
        FLEET: {"id": "F-000", "kind": "fleet", "publication": {"state": "draft"}},
        SECTION: {"key": "forums", "kind": "guide_section", "publication": {"state": "draft"}},
        OVERVIEW: {"kind": "guide_overview", "publication": {"state": "draft"}},
    }
    for name, wanted in stubs.items():
        text = (out / name).read_text(encoding="utf-8")
        assert tomllib.loads(text) == wanted, name
        assert text.startswith("# A stub, written by `python -m fleetrecord export`."), name
    # The draft's own file is as it was.
    assert (root / FLEET).read_bytes() == before
    # No text of any draft is anywhere in the tree.
    everything = "\n".join(data.decode("utf-8") for data in files_under(out).values())
    for text in (DRAFT_SUMMARY, DRAFT_CLAIM, "Many new accounts in one invented day", "No sign in this invented guide"):
        assert text not in everything, text
    assert "collective.example" not in (out / FLEET).read_text(encoding="utf-8")


def test_an_entry_that_is_not_a_draft_goes_into_the_tree_whole(tmp_path: Path) -> None:
    root = with_entries(tmp_path)
    out = tmp_path / "tree"
    export.export(root, out)
    assert (out / ATTACK).read_bytes() == (root / ATTACK).read_bytes()


def test_until_step_e9_a_tree_with_entries_does_not_pass_validate(tmp_path: Path) -> None:
    # The validator has no format for an entry yet. So it refuses each entry
    # file, the stubs among them, under CK-27. Knowing no address field of an
    # entry, it refuses the source's address of the entry that is not a draft
    # under CK-11. It refuses nothing else.
    root = with_entries(tmp_path)
    outcome = export.export(root, tmp_path / "tree")
    assert outcome.code == 1
    refusals = [line for line in outcome.lines if line.startswith("CK-")]
    assert sorted(refusals) == sorted(
        [
            f"CK-27 {name} -: the validator has no format for this file"
            for name in (ATTACK, FLEET, SECTION, OVERVIEW)
        ]
        + [
            f"CK-11 {ATTACK} sources[1].url: holds a web address with a scheme and a path, "
            "outside an address field"
        ]
    )
    assert outcome.lines[-1] == "export: the tree does not pass `validate`"


def test_text_a_draft_shares_with_an_entry_that_is_not_a_draft_is_not_counted(tmp_path: Path) -> None:
    root = with_entries(tmp_path)
    planned = export.plan(root)
    assert SHARED_TITLE not in planned.texts
    assert export.words(DRAFT_SUMMARY) in planned.texts
    assert planned.texts[DRAFT_CLAIM] == {FLEET}
    # The tree holds that title in the attack entry, and nothing is refused for it.
    outcome = export.export(root, tmp_path / "tree")
    assert not [line for line in outcome.lines if "holds a text of the draft" in line]


def test_short_strings_are_not_texts_of_a_draft() -> None:
    content = tomllib.loads(DRAFT_FLEET)
    texts = export.texts_of(content)
    # Keys, values from fixed lists, a three-word list item and the state are
    # not texts. A name of four words or more is.
    for short in ("F-000", "fleet", "s1", "first_report", "not_tried", "draft", "ai-compiler"):
        assert short not in texts, short
    assert "Automated questions on an invented forum" in texts
    assert export.words(DRAFT_SUMMARY) in texts
    assert all(len(text.split(" ")) >= export.TEXT_WORDS for text in texts)


@pytest.mark.parametrize(
    ("name", "text"),
    [
        # The text as it stands in the draft.
        ("notes/copy.md", f"Invented notes.\n\n{DRAFT_CLAIM}\n"),
        # The text wrapped over two lines, as in a README.
        ("notes/wrapped.md", "Invented notes. " + DRAFT_CLAIM.replace(" posted ", "\n  posted ") + "\n"),
        # The text in a TOML file, where its quotation marks are escaped.
        ("notes/copy.toml", f"text = {export.tomltext.text(DRAFT_SUMMARY)}\n"),
    ],
)
def test_text_of_a_draft_in_another_file_of_the_tree_is_refused(tmp_path: Path, name: str, text: str) -> None:
    root = repository(tmp_path, {FLEET: DRAFT_FLEET, name: text})
    outcome = export.export(root, tmp_path / "tree")
    assert outcome.code == 1
    leaks = [line for line in outcome.lines if "holds a text of the draft" in line]
    assert leaks == [f"export: {name} holds a text of the draft {FLEET}"]
    # The line names the file and the draft, and never repeats the text.
    for line in outcome.lines:
        assert "posted" not in line and "Invented Collective" not in line, line


# What stops the command before it writes anything


@pytest.mark.parametrize(
    ("text", "why"),
    [
        ("not = [valid TOML\n", "is not a TOML file in UTF-8"),
        ('id = "F-000"\nkind = "fleet"\n', "gives no state in its `publication` table"),
        ('id = "F-000"\nkind = "fleet"\n[publication]\nstate = 3\n', "gives no state in its `publication` table"),
        ('id = "F-000"\n[publication]\nstate = "draft"\n', "is a draft that gives no `kind`"),
        ('id = 7\nkind = "fleet"\n[publication]\nstate = "draft"\n', "is a draft whose `id` is not a string"),
    ],
)
def test_an_entry_whose_state_cannot_be_read_stops_the_export(tmp_path: Path, text: str, why: str) -> None:
    root = repository(tmp_path, {FLEET: text})
    out = tmp_path / "tree"
    outcome = export.export(root, out)
    assert outcome.code == 1
    assert outcome.lines == [
        f"export: {FLEET} {why}, so the command cannot tell whether it is a draft",
        "export: nothing was written",
    ]
    assert not out.exists()


def test_a_tracked_file_missing_from_the_working_tree_stops_the_export(tmp_path: Path) -> None:
    root = repository(tmp_path)
    (root / "pages" / "updates.toml").unlink()
    out = tmp_path / "tree"
    outcome = export.export(root, out)
    assert outcome.code == 1
    assert outcome.lines[0] == "export: pages/updates.toml is tracked, and is not a plain file in the working tree"
    assert not out.exists()


def test_a_folder_inside_the_root_is_refused_and_nothing_is_written(tmp_path: Path) -> None:
    root = repository(tmp_path)
    before = files_under(root)
    outcome = export.export(root, root / "tree")
    assert outcome.code == 2
    assert outcome.lines == ["export: the folder to write is inside the root, and the tree is written outside it"]
    assert files_under(root) == before


def test_a_folder_that_is_not_empty_is_refused(tmp_path: Path) -> None:
    root = repository(tmp_path)
    out = tmp_path / "tree"
    write(out, "kept.txt", "Invented.\n")
    assert export.export(root, out).code == 2
    assert files_under(out) == {"kept.txt": b"Invented.\n"}
    (tmp_path / "a-file").write_text("Invented.\n", encoding="utf-8")
    assert export.export(root, tmp_path / "a-file").code == 2


def test_a_root_that_is_not_the_top_of_its_own_work_tree_is_refused(tmp_path: Path) -> None:
    root = repository(tmp_path)
    for inner in (root / "pages", GOOD):
        outcome = export.export(inner, tmp_path / "tree")
        assert outcome.code == 2
        assert outcome.lines == [
            "export: the root is not the top folder of its own git work tree, so nothing was written"
        ]
    plain = tmp_path / "plain"
    shutil.copytree(GOOD, plain)
    outcome = export.export(plain, tmp_path / "tree")
    assert outcome.code == 2
    assert not (tmp_path / "tree").exists()


# This repository


def test_the_tree_of_this_repository_is_its_tracked_files_and_passes_every_check(tmp_path: Path) -> None:
    out = tmp_path / "tree"
    outcome = export.export(REPO_ROOT, out)
    assert outcome.code == 0, outcome.lines
    written = files_under(out)
    assert sorted(written) == export.tracked(REPO_ROOT)
    assert "export: wrote" in outcome.lines[0] and "0 of them stubs of drafts" in outcome.lines[0]
    # The tree carries the workflow that deploys it, and no entry yet.
    assert ".github/workflows/pages.yml" in written
    assert not [name for name in written if export.is_entry(name)]
    from fleetrecord.validator import validate

    assert validate(out, release=True).refusals == []
