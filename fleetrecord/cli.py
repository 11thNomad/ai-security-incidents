"""The command line: `python -m fleetrecord <command>`.

`SPEC.md` names every command under "What done looks like". This module holds
the ones built so far. Each works on the folder it is run in unless `--root`
names another.

Exit codes: 0 when the command's condition holds, 1 when it does not, and 2
when the command line itself is wrong.

The `fetch` command is the only part of the project that touches the network.
Its module is loaded only when that command is run, so that no other command
loads a module that opens connections.

Written by an AI builder session (Claude) in step E2. Step E3 added `fetch`.
The correction after step E5 took the limit of once in 24 hours out of the
help text of `fetch`. Step E6 added `validate --release`, `build` and
`sitecheck`. Step E7 added `email`. Step E8 added `export`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from fleetrecord.planted import run_planted
from fleetrecord.tree import FOLDERS
from fleetrecord.validator import validate


def one_line(text: str) -> str:
    """A text as one line of plain ASCII, with anything else escaped.

    A refusal is one line, whatever a file's name or a field's name holds, and
    it prints on a terminal of any encoding.
    """
    return "".join(
        char if " " <= char <= "~" else char.encode("unicode_escape").decode("ascii")
        for char in text
    )


def counted(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def run_validate(root: Path, folder: str | None, release: bool = False) -> int:
    """Print one line for each refusal. Exit 0 only when there is none."""
    result = validate(root, folder, release=release)
    for refusal in result.refusals:
        print(one_line(refusal.line()))
    # The count goes to the error stream, so that the output holds refusals
    # and nothing else.
    print(
        f"validate: {counted(result.files, 'file')} checked, "
        f"{counted(len(result.refusals), 'refusal')}",
        file=sys.stderr,
    )
    return 0 if result.passed else 1


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(
        prog="python -m fleetrecord",
        description="The validator of the study. SPEC.md says what each command decides.",
    )
    commands = top.add_subparsers(dest="command", required=True, metavar="command")

    validate_command = commands.add_parser(
        "validate",
        help="check every file under data/ and pages/ against the mechanical checks built so far",
        description=(
            "Check every file under data/ and pages/. Print one line for each refusal: the "
            "check's ID, the file, the field and a message. In a field's name, list items are "
            "counted from 1. Exit 0 only when nothing is refused. One check, CK-48, reads the "
            "modules under fleetrecord/ as well, unless one folder is named."
        ),
    )
    validate_command.add_argument(
        "folder", nargs="?", choices=FOLDERS, help="check this one folder alone"
    )
    validate_command.add_argument(
        "--root", type=Path, help="the folder to work on, in place of the current one"
    )
    validate_command.add_argument(
        "--release",
        action="store_true",
        help=(
            "run as well the checks that hold only for a release: two registers used for data "
            "that have a count file, and at least one comparison"
        ),
    )

    planted_command = commands.add_parser(
        "planted",
        help="run the validator on every planted bad example under tests/planted/",
        description=(
            "Run the validator on each folder under tests/planted/. Exit 0 only when every "
            "check built so far has an example, every example is refused, and each is refused "
            "by the check it was planted for and by no other. An example's folder is named "
            "for its check, such as CK-07-ipv4."
        ),
    )
    planted_command.add_argument(
        "--root", type=Path, help="the folder to work on, in place of the current one"
    )

    fetch_command = commands.add_parser(
        "fetch",
        help="fetch one register once, and write its dated counts. It touches the network",
        description=(
            "Fetch one register once. Read the robots file of each host first, and stop if one "
            "cannot be read or does not allow the fetch. Go on for a host whose server answers "
            "404 or 410, which says it has no robots file. Count by the register's series, write "
            "one dated count file under data/counts/, and append one line to data/fetches.toml. "
            "A later fetch on the same day writes a count file of its own, and never writes "
            "over one. Where the register's file gives a copied table, write beside the count "
            "file the fields of each record that the table names, and no other. Keep no "
            "copy. This is the only command that touches "
            "the network. A builder session runs it only when its step says to. Exit 0 only "
            "when a count file was written."
        ),
    )
    fetch_command.add_argument(
        "register", help="the key of the register, which names its file under data/registers/"
    )
    fetch_command.add_argument(
        "--root", type=Path, help="the folder to work on, in place of the current one"
    )

    build_command = commands.add_parser(
        "build",
        help="build the static site from data/ and pages/ into a folder",
        description=(
            "Build the site from data/ and pages/ alone, into an empty folder outside them. "
            "Open no connection and read no clock. A release build runs `validate --release` "
            "first, and a preview build runs `validate`. Where a page needs a fixed page text "
            "that does not exist, write the page with a line that names the missing text. Exit "
            "0 only when every page was written with every text it needs."
        ),
    )
    build_command.add_argument("--out", type=Path, required=True, help="the empty folder to write")
    build_command.add_argument(
        "--preview",
        action="store_true",
        help="a preview build: every page carries the preview banner from pages/notices.toml",
    )
    build_command.add_argument(
        "--check",
        action="store_true",
        help="build a second time into a folder of its own, and exit 0 only if the bytes are the same",
    )
    build_command.add_argument(
        "--root", type=Path, help="the folder to build from, in place of the current one"
    )

    sitecheck_command = commands.add_parser(
        "sitecheck",
        help="run the site checks on a built folder",
        description=(
            "Run the site checks of SPEC.md that are built so far on a folder that `build` "
            "wrote, beside the files under the root it was built from. Print one line for "
            "each refusal. Exit 0 only when there is none."
        ),
    )
    sitecheck_command.add_argument("folder", type=Path, help="the folder that `build` wrote")
    sitecheck_command.add_argument(
        "--root", type=Path, help="the folder the site was built from, in place of the current one"
    )

    email_command = commands.add_parser(
        "email",
        help="write the email of one update into a folder. It sends nothing",
        description=(
            "Write the email of one update of data/updates.toml into an empty folder outside "
            "the root, as one message file: a plain text part with a table of the numbers, and "
            "the chart's SVG image as an attachment. Send nothing, open no connection and read "
            "no clock. Run `validate` first, and write nothing if it refuses anything. Where a "
            "fixed word from pages/email.toml is missing, name it in its place. Exit 0 only "
            "when the email was written with every fixed word it needs."
        ),
    )
    email_command.add_argument("n", type=int, help="the number of the update, its `n`")
    email_command.add_argument(
        "--out", type=Path, required=True, help="the empty folder outside the root to write"
    )
    email_command.add_argument(
        "--root", type=Path, help="the folder to read, in place of the current one"
    )

    export_command = commands.add_parser(
        "export",
        help="write the public tree into a folder. It publishes nothing",
        description=(
            "Write the public tree into an empty folder outside the root: every file git "
            "tracks for the root, as it stands, except that an entry or guide section in the "
            "state `draft` is written as a stub that holds its ID or key, its kind and its "
            "state, and nothing of its text. The root is the top folder of its own git work "
            "tree. Publish nothing, open no connection and read no clock. Exit 0 only when the "
            "tree passes `validate` and holds no text of a draft."
        ),
    )
    export_command.add_argument(
        "--out", type=Path, required=True, help="the empty folder outside the root to write"
    )
    export_command.add_argument(
        "--root", type=Path, help="the folder to export, in place of the current one"
    )
    return top


def run_planted_command(root: Path) -> int:
    """Print one line for each example and for each check with none."""
    outcome = run_planted(root)
    for line in outcome.lines:
        print(one_line(line))
    return 0 if outcome.passed else 1


def run_fetch_command(root: Path, register: str) -> int:
    """Fetch one register, and print what the fetch did."""
    # Loaded here and nowhere else: see the note at the top of this file.
    from fleetrecord import fetch

    outcome = fetch.run(root, register)
    for line in outcome.lines:
        print(one_line(line))
    return outcome.code


def run_build_command(root: Path, out: Path, preview: bool, check: bool) -> int:
    """Build the site, and print what the build did."""
    from fleetrecord.build import build

    outcome = build(root, out, preview=preview, check=check)
    for line in outcome.lines:
        print(one_line(line))
    return outcome.code


def run_sitecheck_command(root: Path, folder: Path) -> int:
    """Check a built site, and print one line for each refusal."""
    from fleetrecord.sitecheck import sitecheck

    outcome = sitecheck(folder, root)
    for line in outcome.lines:
        print(one_line(line))
    return outcome.code


def run_email_command(root: Path, number: int, out: Path) -> int:
    """Write the email of one update, and print what was written."""
    from fleetrecord.mail import write_email

    outcome = write_email(root, number, out)
    for line in outcome.lines:
        print(one_line(line))
    return outcome.code


def run_export_command(root: Path, out: Path) -> int:
    """Write the public tree, and print what was written."""
    from fleetrecord.export import export

    outcome = export(root, out)
    for line in outcome.lines:
        print(one_line(line))
    return outcome.code


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = args.root if args.root is not None else Path.cwd()
    if not root.is_dir():
        print(f"{one_line(str(root))}: no such folder", file=sys.stderr)
        return 2
    if args.command == "planted":
        return run_planted_command(root)
    if args.command == "fetch":
        return run_fetch_command(root, args.register)
    if args.command == "build":
        return run_build_command(root, args.out, args.preview, args.check)
    if args.command == "sitecheck":
        return run_sitecheck_command(root, args.folder)
    if args.command == "email":
        return run_email_command(root, args.n, args.out)
    if args.command == "export":
        return run_export_command(root, args.out)
    return run_validate(root, args.folder, args.release)
