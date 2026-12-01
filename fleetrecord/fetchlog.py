"""Read the fetch log, and write one more line of it.

`SPEC.md`, "Fetching and counts": `data/fetches.toml` has one line for each
fetch, appended by the fetch command. The command reads the log before it
sends anything, to number its line and to find out whether the log can take
it. It writes a line for every run that asked a server for anything, whether
or not an address was fetched.

Nothing here opens a connection.

Written by an AI builder session (Claude) in step E3. The correction after
step E3 added the field `robots_absent`. The correction after step E5 took
out `last_fetch`, which told the command when a register was last fetched.
The command no longer asks, because the owner removed the limit of one fetch
of a register a day.
"""

from __future__ import annotations

import datetime
import tomllib

from fleetrecord import tomltext

HEADER = "# Written by the fetch command, one line for each fetch, and never by hand.\n"

# The fields of a line, in the order the spec gives them. The last four are
# written only when the line has them.
FIELDS = (
    "n",
    "register",
    "at",
    "robots_at",
    "robots_hosts",
    "robots_unread",
    "robots_absent",
    "robots_allows",
    "addresses",
    "copy_bytes",
    "copy_sha256",
    "counts_file",
    "counts_sha256",
)


def lines_of(content: dict | None) -> list[dict]:
    """The lines of a parsed fetch log. A log that does not exist has none."""
    listed = content.get("fetch") if content else None
    return [line for line in listed if isinstance(line, dict)] if isinstance(listed, list) else []


def next_number(lines: list[dict]) -> int:
    """The running number of the next line."""
    numbers = [line["n"] for line in lines if type(line.get("n")) is int]
    return max(numbers, default=0) + 1


def _value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, datetime.datetime):
        return tomltext.moment(value)
    if isinstance(value, list):
        return tomltext.texts(value)
    return tomltext.text(value)


def line_text(line: dict) -> str:
    """One line of the log as the text that is appended."""
    unknown = set(line) - set(FIELDS)
    if unknown:
        raise ValueError(f"not a field of a line of the fetch log: {sorted(unknown)}")
    written = [f"{field} = {_value(line[field])}" for field in FIELDS if field in line]
    return "[[fetch]]\n" + "\n".join(written) + "\n"


def with_line(existing: str | None, line: dict) -> tuple[str, str]:
    """The text to append to the log for one more line, and the whole log after it.

    `existing` is the log's text as it stands, or `None` when there is no log
    yet. Raises `ValueError` if the log with the new line does not read back
    as the lines it had and the new one after them. So a log that cannot take
    another line is found out before anything is sent, and a line that says
    something else is never written.
    """
    block = line_text(line)
    if existing is None:
        addition, before = HEADER + block, []
    else:
        try:
            before = lines_of(tomllib.loads(existing))
        except tomllib.TOMLDecodeError:
            raise ValueError("the fetch log cannot be read as TOML") from None
        addition = ("" if existing.endswith("\n") or not existing else "\n") + "\n" + block
    whole = (existing or "") + addition
    try:
        after = tomllib.loads(whole).get("fetch")
    except tomllib.TOMLDecodeError:
        raise ValueError("the fetch log cannot take another line as it is written") from None
    if after != [*before, line]:
        raise ValueError("the fetch log does not read back as its lines and the new one")
    return addition, whole
