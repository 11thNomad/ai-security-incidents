"""Write the few TOML values that the fetch command writes.

Python's standard library reads TOML and does not write it. `SPEC.md`,
"Stack", says a command that writes TOML does so with plain string formatting.
This module holds that formatting for the values a count file and a line of
the fetch log are made of: a string, a list of strings, a field's name, a
date and time in UTC.

A command that writes a file with these reads its own text back with
`tomllib` before the file is written, and writes nothing if the text does not
give back what was meant.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

import datetime
import re

_BARE_NAME = re.compile(r"[A-Za-z0-9_-]+")


def text(value: str) -> str:
    """A string as a TOML basic string, in double quotes.

    TOML asks for a quotation mark, a backslash and every control character
    to be escaped. Every other character is written as it is.
    """
    written = []
    for char in value:
        if char in ('"', "\\"):
            written.append("\\" + char)
        elif char < " " or char == "\x7f":
            written.append(f"\\u{ord(char):04x}")
        else:
            written.append(char)
    return '"' + "".join(written) + '"'


def texts(values: list[str]) -> str:
    """A list of strings on one line."""
    return "[" + ", ".join(text(value) for value in values) + "]"


def name(value: str) -> str:
    """A field's name: bare when TOML allows it bare, and in quotes otherwise."""
    return value if _BARE_NAME.fullmatch(value) else text(value)


def moment(value: datetime.datetime) -> str:
    """A date and time in UTC, to the second, written `2031-05-02T06:10:00Z`."""
    return value.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
