"""Count a register's items by series and by month, and write a count file.

`SPEC.md`, "Fetching and counts": the fetch command counts by the register
file's `series`, and writes one dated count file. A count is the number of
items one register lists in one period. The period is the calendar month, by
the date the register itself gives each item (open question 18, decided on
2026-11-23).

Nothing here opens a connection. This module is given the copy as bytes. It
reads the copy as data and never as instructions, and it puts nothing from
the copy into a message: a message names an item by its position and a field
by the name the register's file gives it.

The command errs towards refusing. If it cannot read the copy as the
register's file describes it, or cannot read the date of an item it should
count, it counts nothing: a count that leaves items out would still look like
the register's count.

Where the spec is silent, this module takes the narrowest reading, and each
is listed in the report of step E3:

- A CSV copy has one header row, and each later row is one item.
- A JSON copy is one list, and each item of it is a table of fields. Since
  the correction after step E4, a register's file may give `items_key`. The
  copy's top level is then a table, and the list is its value under that
  key. A copy that has no such key, or whose value there is not one list of
  tables, is not counted.
- A date is written `YYYY-MM-DD`, alone or followed by a time. The month is
  taken as written, with no change of time zone.
- A condition is met when the field holds exactly the text it `equals`.

Written by an AI builder session (Claude) in step E3, and for the correction
after step E4.
"""

from __future__ import annotations

import csv
import datetime
import io
import json
import re
import tomllib

from fleetrecord import tomltext

BUCKET = "month"

HEADER = (
    "# Written by the fetch command, and never by hand. "
    "CK-47 refuses this file if its content is changed.\n"
)

_DATED = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?")


class Uncountable(Exception):
    """The copy cannot be counted as the register's file describes it."""


def month_of(value: object) -> str | None:
    """The month of a date as a register writes it, or `None` when the value
    is not a date this command can read."""
    if not isinstance(value, str):
        return None
    match = _DATED.fullmatch(value.strip())
    if not match:
        return None
    year, month, day = match.groups()
    try:
        datetime.date(int(year), int(month), int(day))
    except ValueError:
        return None
    return f"{year}-{month}"


def month_before(month: str) -> str:
    year, number = int(month[:4]), int(month[5:])
    return f"{year - 1:04d}-12" if number == 1 else f"{year:04d}-{number - 1:02d}"


def months_from(first: str, last: str) -> list[str]:
    """Every month from one to another, both included, in order."""
    year, number = int(first[:4]), int(first[5:])
    months = []
    while f"{year:04d}-{number:02d}" <= last:
        months.append(f"{year:04d}-{number:02d}")
        year, number = (year + 1, 1) if number == 12 else (year, number + 1)
    return months


def _decoded(copy: bytes) -> str:
    try:
        # A byte-order mark at the start is not part of the text.
        return copy.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Uncountable("the copy is not UTF-8") from None


def _csv_items(copy: bytes) -> tuple[list[str], list[dict[str, object]]]:
    try:
        rows = list(csv.reader(io.StringIO(_decoded(copy), newline=""), strict=True))
    except csv.Error:
        raise Uncountable("the copy cannot be read as CSV") from None
    if not rows or not rows[0]:
        raise Uncountable("the copy has no header row")
    header = rows[0]
    if len(set(header)) != len(header):
        raise Uncountable("the copy's header row names one field twice")
    items: list[dict[str, object]] = []
    for number, row in enumerate(rows[1:], start=2):
        if not row:
            # A line with nothing on it is no item.
            continue
        if len(row) != len(header):
            raise Uncountable(
                f"row {number} of the copy has {len(row)} fields, and the header row has "
                f"{len(header)}"
            )
        items.append(dict(zip(header, row)))
    return header, items


def _json_items(copy: bytes, items_key: str | None) -> list[dict[str, object]]:
    """The items of a JSON copy.

    Without `items_key`, the copy is one list. With it, the copy is a table,
    and the list is its value under that key. The key comes from the
    register's file, so a message may name it.
    """
    try:
        data = json.loads(_decoded(copy))
    except (ValueError, RecursionError):
        raise Uncountable("the copy cannot be read as JSON") from None
    if items_key is None:
        if not isinstance(data, list):
            raise Uncountable("the copy is not one list of items")
    else:
        shown = json.dumps(items_key)
        if not isinstance(data, dict):
            raise Uncountable(f"the copy is not a table that holds its items under the key {shown}")
        if items_key not in data:
            raise Uncountable(f"the copy has no key {shown} at its top level")
        data = data[items_key]
        if not isinstance(data, list):
            raise Uncountable(f"what the copy holds under the key {shown} is not one list of items")
    for number, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise Uncountable(f"item {number} of the copy is not a table of fields")
    return data


def read_items(
    copy: bytes,
    data_format: str,
    series: list[dict],
    items_key: str | None = None,
    also: list[str] | tuple[str, ...] = (),
) -> list[dict[str, object]]:
    """The items a copy holds, each as a table of its fields.

    `items_key` is the register file's `items_key`, or `None` when it gives
    none. Only a JSON copy may have one. `also` names more fields that a CSV
    copy's header row must give, beside those of the series. Step T5 added
    it, for the columns that a register's `copied` table names.
    """
    if data_format == "json":
        return _json_items(copy, items_key)
    if data_format != "csv":
        raise Uncountable(f"the command cannot read the format `{data_format}`")
    if items_key is not None:
        # The validator refuses such a register's file before any fetch.
        raise Uncountable("a CSV copy holds no key, so the register's `items_key` cannot be read")
    header, items = _csv_items(copy)
    # In a table every item has every field, so a field the register's file
    # names and the header row lacks is a fault in one of the two.
    wanted = [
        field
        for one in series
        for field in [one["date_field"]] + [condition["field"] for condition in one["where"]]
    ]
    for field in [*wanted, *also]:
        if field not in header:
            raise Uncountable(f"the copy has no field named {json.dumps(field)}")
    return items


def _meets(item: dict[str, object], conditions: list[dict]) -> bool:
    return all(item.get(condition["field"]) == condition["equals"] for condition in conditions)


def tally(
    items: list[dict[str, object]], series: list[dict], fetched: datetime.date
) -> tuple[dict[str, dict[str, int]], str]:
    """The count of each series in each month, and the last complete month.

    Every series is written over the same months: from the earliest month in
    which any series counts an item, or the last complete month if that is
    earlier, to the month of the fetch, or a later month if an item is dated
    later. A month in which a series counts nothing is written as 0.
    """
    open_month = f"{fetched.year:04d}-{fetched.month:02d}"
    complete_through = month_before(open_month)
    counted: dict[str, dict[str, int]] = {}
    for one in series:
        by_month: dict[str, int] = {}
        for number, item in enumerate(items, start=1):
            if not _meets(item, one["where"]):
                continue
            month = month_of(item.get(one["date_field"]))
            if month is None:
                raise Uncountable(
                    f"item {number} of the copy has no date the command can read in the "
                    f"field {json.dumps(one['date_field'])}"
                )
            by_month[month] = by_month.get(month, 0) + 1
        counted[one["key"]] = by_month
    seen = [month for by_month in counted.values() for month in by_month]
    months = months_from(min([complete_through, *seen]), max([open_month, *seen]))
    return (
        {key: {month: by_month.get(month, 0) for month in months} for key, by_month in counted.items()},
        complete_through,
    )


def count_file(
    register: str,
    series: list[dict],
    data_format: str,
    copy: bytes,
    copy_sha256: str,
    fetched: datetime.date,
    items_key: str | None = None,
) -> dict:
    """The content of the count file for one fetched copy.

    `items_key` is the register file's `items_key`, or `None` when it gives
    none.
    """
    items = read_items(copy, data_format, series, items_key)
    by_series, complete_through = tally(items, series, fetched)
    return {
        "register": register,
        "fetched": fetched,
        "bucket": BUCKET,
        "complete_through": complete_through,
        "copy_bytes": len(copy),
        "copy_sha256": copy_sha256,
        "series": by_series,
    }


def written(content: dict) -> str:
    """A count file's content as the text of the file.

    Raises `ValueError` if the text does not read back as the content, so
    that a file that says something else is never written.
    """
    lines = [
        HEADER.rstrip("\n"),
        f"register = {tomltext.text(content['register'])}",
        f"fetched = {content['fetched'].isoformat()}",
        f"bucket = {tomltext.text(content['bucket'])}",
        f"complete_through = {tomltext.text(content['complete_through'])}",
        f"copy_bytes = {content['copy_bytes']}",
        f"copy_sha256 = {tomltext.text(content['copy_sha256'])}",
    ]
    if not content["series"]:
        lines += ["", "[series]"]
    for key, by_month in content["series"].items():
        lines += ["", f"[series.{tomltext.name(key)}]"]
        lines += [f"{tomltext.text(month)} = {count}" for month, count in by_month.items()]
    text = "\n".join(lines) + "\n"
    try:
        read_back = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        read_back = None
    if read_back != content:
        raise ValueError("the count file's text does not read back as its content")
    return text
