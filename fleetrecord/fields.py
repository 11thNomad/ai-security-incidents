"""Name the fields of a parsed file, and walk through them.

A field is named by its path from the top of the file: a tuple of field names
and list positions. `show` writes a path the way a refusal prints it.

Written by an AI builder session (Claude) in step E2. Step E3 added `ANY`, so
that a format can name one field of every item of a list.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator

FieldPath = tuple[str | int, ...]


class _AnyPosition:
    """Stands for any one position in a list, where a format names a field."""

    def __repr__(self) -> str:
        return "ANY"


# `("fetch", ANY, "addresses")` names the `addresses` field of every line.
ANY = _AnyPosition()
FieldPattern = tuple[str | int | _AnyPosition, ...]

_BARE_NAME = re.compile(r"[A-Za-z0-9_-]+")


def show(path: FieldPath) -> str:
    """A field's path as a refusal prints it, such as `readings[3].by`.

    List items are counted from 1, as a person reading the file counts them.
    The file as a whole is `-`. A field name that is not plain letters, digits,
    hyphens and underscores is written in quotes, with anything else escaped.
    """
    if not path:
        return "-"
    shown = ""
    for part in path:
        if isinstance(part, int):
            shown += f"[{part + 1}]"
            continue
        name = part if _BARE_NAME.fullmatch(part) else json.dumps(part)
        shown += f".{name}" if shown else name
    return shown


def inside(path: FieldPath, field: FieldPattern) -> bool:
    """Whether a path is a field's own path, or the path of something in it.

    Where the field's path holds `ANY`, the path may hold any list position.
    """
    if len(path) < len(field):
        return False
    return all(
        isinstance(got, int) if wanted is ANY else wanted == got
        for got, wanted in zip(path, field)
    )


def strings(value: object, path: FieldPath = ()) -> Iterator[tuple[FieldPath, str]]:
    """Every string in a parsed file, with the path of the field it sits in.

    A field's name is a string too, and it is given under the field's own
    path, so that a rule for "any field" also covers what a field is called.
    """
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for name, inner in value.items():
            yield (*path, name), name
            yield from strings(inner, (*path, name))
    elif isinstance(value, list):
        for position, inner in enumerate(value):
            yield from strings(inner, (*path, position))
