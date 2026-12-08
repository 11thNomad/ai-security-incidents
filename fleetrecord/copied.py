"""Keep the copyable fields of a register's records, in a file beside the
count file.

`SPEC.md`, "Timeline point 4": from a register's record the study copies only
its identifier, its dates and their precision, its kind, the addresses of the
sources it cites, and the value of its field about AI. It never copies a
register's titles or summaries. The owner decided on 2026-12-04 that these
fields are kept and republished, from registers whose licence is open, with
credit and a note of the change (TQ-3). Step T5 builds that.

How the command knows a register's columns. The count code knows them from
the register's file: each series names its `date_field`, and the fields its
`where` tests. No register's file named the columns of the things that
"Timeline point 4" lists. So step T5 gives a register's file one optional
table, `copied`, which names the register's column for each of them. Its keys
are fixed to that list. A register whose file has no `copied` table gets no
file of copied fields, and its fetch is what it was before step T5. The
orchestrator session chose that design on 2026-12-07, and the owner decides
on it at the merge. Step T5's report puts it to the owner.

Which keys a `copied` table must hold. A record is kept to tie an event's
source to it and to place it in time. So `identifier` and `dates`, at least
one column, are needed. The others may be left out, where the register has no
such column: `precision`, where its dates carry no precision of their own;
`kind`, where it lists one kind of thing; `sources`, where it cites no
address; `ai`, where it has no field about AI. That is step T5's reading.

Nothing here opens a connection. This module is given the copy as bytes. It
reads the copy as data and never as instructions, and it puts nothing from
the copy into a message: a message names an item by its position and a field
by the name the register's file gives it.

What is kept of each item, in the narrowest reading, as `counts` reads it:

- Only the columns the `copied` table names. Every other field of the item is
  left out, whatever its name.
- A value is kept as the copy gives it: a string, or, in a JSON copy, a list
  of strings. A CSV copy gives a string for each column, an empty one
  included. A JSON item that lacks a column, or gives `null` for it, has no
  such field in its record. Any other value is not kept, and the command
  keeps nothing of the copy: a record with a field left out would still look
  like the register's record.
- Every item of the copy is kept, in the copy's order. The command does not
  choose among the register's records.

The file also carries the register's credit, word for word from its file on
the day of the fetch, and a note of the change: the sentence `CHANGE_NOTE`,
in the field `change_note`. The spec does not say where they go. Step T5 puts
them in the file, so that they travel with the fields. That is a reading, and
its report puts it to the owner. The field is not called `change`, because
the change log's lines are.

Written by an AI builder session (Claude) in step T5.
"""

from __future__ import annotations

import datetime
import json
import tomllib

from fleetrecord import counts, tomltext

# The things that "Timeline point 4" lists, in its order, as keys of a
# `copied` table. `dates` and `sources` name one or more columns each, and
# the others one column.
KEYS = ("identifier", "dates", "precision", "kind", "sources", "ai")

HEADER = (
    "# Written by the fetch command, and never by hand. It holds only the fields of each "
    "record that the register's `copied` table names.\n"
)

# The note of the change that TQ-3 asks for. Its words are step T5's
# reading, written beside the line the owner chose for the counts on
# 2026-11-29: "Counted by month by this study from the register's data."
CHANGE_NOTE = (
    "Copied by this study from the register's data. Only the fields named here are kept "
    "from each record."
)


def columns(table: dict, keys: tuple[str, ...] | None = KEYS) -> list[str]:
    """The register's columns that a `copied` table names, each once, in the
    order of its keys.

    With `keys` as `None`, every key of the table is read, a key that TL-08
    refuses included.
    """
    found: list[str] = []
    for key in table if keys is None else keys:
        value = table.get(key)
        for column in value if isinstance(value, list) else [value]:
            if isinstance(column, str) and column not in found:
                found.append(column)
    return found


def _kept(value: object) -> bool:
    return isinstance(value, str) or (
        isinstance(value, list) and all(isinstance(item, str) for item in value)
    )


def copied_file(
    register: str,
    table: dict,
    credit: str,
    data_format: str,
    copy: bytes,
    copy_sha256: str,
    fetched: datetime.date,
    items_key: str | None = None,
) -> dict:
    """The content of the file of copied fields for one fetched copy.

    `table` is the register file's `copied` table. Raises
    `counts.Uncountable` when the copy cannot be read as the register's file
    describes it, or holds a value this command does not keep.
    """
    wanted = columns(table)
    items = counts.read_items(copy, data_format, [], items_key, also=wanted)
    records = []
    for number, item in enumerate(items, start=1):
        record = {}
        for column in wanted:
            value = item.get(column)
            if value is None:
                continue
            if not _kept(value):
                raise counts.Uncountable(
                    f"item {number} of the copy holds a value in the field {json.dumps(column)} "
                    "that the command does not keep: it keeps a string or a list of strings"
                )
            record[column] = value
        records.append(record)
    return {
        "register": register,
        "fetched": fetched,
        "copy_bytes": len(copy),
        "copy_sha256": copy_sha256,
        "credit": credit,
        "change_note": CHANGE_NOTE,
        "copied": {key: table[key] for key in KEYS if key in table},
        "record": records,
    }


def _value(value: str | list[str]) -> str:
    return tomltext.text(value) if isinstance(value, str) else tomltext.texts(value)


def written(content: dict) -> str:
    """The file's content as its text.

    Raises `ValueError` if the text does not read back as the content, so
    that a file that says something else is never written.
    """
    lines = [
        HEADER.rstrip("\n"),
        f"register = {tomltext.text(content['register'])}",
        f"fetched = {content['fetched'].isoformat()}",
        f"copy_bytes = {content['copy_bytes']}",
        f"copy_sha256 = {tomltext.text(content['copy_sha256'])}",
        f"credit = {tomltext.text(content['credit'])}",
        f"change_note = {tomltext.text(content['change_note'])}",
    ]
    if not content["record"]:
        # A copy with no item gives a file with no record, which says so.
        lines.append("record = []")
    lines += ["", "[copied]"]
    lines += [f"{key} = {_value(value)}" for key, value in content["copied"].items()]
    for record in content["record"]:
        lines += ["", "[[record]]"]
        lines += [f"{tomltext.name(column)} = {_value(value)}" for column, value in record.items()]
    text = "\n".join(lines) + "\n"
    try:
        read_back = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        read_back = None
    if read_back != content:
        raise ValueError("the file of copied fields does not read back as its content")
    return text
