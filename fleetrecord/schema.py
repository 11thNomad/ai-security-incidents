"""Say what a data file holds, and compare a parsed file with that.

A format is written as data: a table of fields, each with the kind of value it
takes. `compare` walks a parsed file beside its format and notes three things:
what is wrong with the file's shape, each key the file gives to an item, and
each key the file points to.

`SPEC.md`, "Conventions for every data file", gives the rules this follows:
an unknown field is refused, and so is a missing required one. A list that may
be empty must still be present.

Written by an AI builder session (Claude) in step E2. Step E3 added four kinds
of value for the count files and the fetch log: a whole number, a date and
time in UTC, a string written in a fixed way, and a table whose field names
are not fixed. The correction after step E4 added a field that a file may give
only beside one value of another field. Step E6 let a check other than the
schema check own a string's faults, and let a list name the fewest items it
holds.

Step T3 added three things, for the format of a timeline event: a check
other than the schema check may own a list's fault of holding too few items;
a whole number may have a largest value; and a field may be refused beside
one value of another field of the same table, where until then only a
top-level field could decide that.

Step T5 added three more: a field that a table gives exactly when another
field of the same table has one value, for a source of role `register`, which
names its register's key where no other source does; a check other than the
schema check may own a table's unknown fields; and a value that is a string or
a list of strings, for the fields that the fetch copies from a register.
"""

from __future__ import annotations

import datetime
import re
from collections.abc import Mapping
from dataclasses import dataclass, field

from fleetrecord.fields import FieldPath


@dataclass(frozen=True)
class Written:
    """A fixed way of writing a string: the pattern it matches in full, and
    the words a refusal uses for it, such as "a period written `YYYY-MM`"."""

    pattern: str
    words: str


@dataclass(frozen=True)
class Text:
    """A string. `one_of` is its fixed list of values, when it has one.
    `written` is the fixed way it is written, when it has one. `refers_to`
    says what kind of thing the string must be the key of.

    `owner` is the check that refuses a value that is not a string, is not
    one of its fixed list, or is not written in its fixed way. It is the
    schema check unless another check names the value as its own. Step E6
    added it, for a chart's `form`, which CK-55 owns.

    `many` is the check that refuses a list of two or more strings where one
    string is wanted, when a check names that fault as its own. Step E6 added
    it, for a chart's `register`: CK-53 refuses a chart that draws on more
    than one register.
    """

    one_of: tuple[str, ...] = ()
    refers_to: str = ""
    written: Written | None = None
    owner: str = "CK-27"
    many: str = ""


@dataclass(frozen=True)
class Flag:
    """`true` or `false`."""


@dataclass(frozen=True)
class Day:
    """A TOML date, written `2031-04-10`."""


@dataclass(frozen=True)
class Moment:
    """A TOML date and time in UTC, written `2031-05-02T06:10:00Z`."""


@dataclass(frozen=True)
class Whole:
    """A whole number: an integer that is not less than `least`, and, when
    `most` is given, not more than `most`.

    `owner` is the check that refuses any other value. It is the schema check
    unless another check names the value as its own. Step T3 added `most`, for
    the numbers of the inclusion rules that an event meets.
    """

    least: int = 0
    owner: str = "CK-27"
    most: int | None = None


@dataclass(frozen=True)
class ListOf:
    """A list whose items all take one kind of value. `least` is the fewest
    items it may hold. Step E6 added it, for a chart's `series`, which holds
    one or more.

    `owner` is the check that refuses a list that holds fewer than `least`
    items. It is the schema check unless another check names the fault as its
    own. Step T3 added it: TL-01 refuses an event without a source, an `ai`
    item or an inclusion rule.
    """

    item: Value
    least: int = 0
    owner: str = "CK-27"


@dataclass(frozen=True)
class Table:
    """A table with a fixed set of fields.

    `unknown` is the check that refuses a field the table does not name, and
    `unknown_words` what the refusal says. The check is the schema check
    unless another check names that fault as its own. Step T5 added both:
    TL-08 refuses "a copied field that "Timeline point 4" does not list", and
    a `copied` table names those fields.
    """

    fields: Mapping[str, Field]
    unknown: str = "CK-27"
    unknown_words: str = "unknown field"


@dataclass(frozen=True)
class Named:
    """A table whose fields are not fixed: each field's name is a key, and
    every field takes one kind of value.

    `written` is the fixed way a name is written, when it has one. `refers_to`
    says what kind of thing a name must be the key of.
    """

    item: Value
    written: Written | None = None
    refers_to: str = ""


@dataclass(frozen=True)
class TextOrTexts:
    """A string, or a list of strings. Step T5 added it, for a field that the
    fetch copies from a register's record as the register gives it."""


Value = Text | Flag | Day | Moment | Whole | ListOf | Table | Named | TextOrTexts


@dataclass(frozen=True)
class Field:
    """One field of a table.

    `needed` is `True` for a field that is always required and `False` for an
    optional one. A pair, such as `("use", "data")`, makes the field required
    only when the file's top-level field of that name has that value.

    `owner` is the check that refuses the field's absence. It is the schema
    check unless another check names the field as its own. `filled` means an
    empty string, or one of spaces alone, is refused as absence is.

    `only` is a pair, such as `("format", "json")`, for a field that a file
    may give only when its top-level field of that name has that value. The
    schema check refuses the field anywhere else. The correction after step
    E4 added it, for a register's `items_key`.

    `not_beside` is a pair, such as `("says", "not_mentioned")`, for a field
    that a table may not give when another field of the same table has that
    value. The schema check refuses it there. Step T3 added it: an `ai` item
    that says a source does not mention AI "has no quote".

    `beside` is a pair, such as `("role", "register")`, for a field that a
    table gives exactly when another field of the same table has that value.
    There it is required, and `owner` refuses its absence. Where that other
    field has another value, the schema check refuses it. Where that other
    field is absent, or holds a value outside its fixed list, nothing is said
    of it: that is another fault, and one fault gives one refusal. Step T5
    added it: a source of role `register` names its register's key.
    """

    value: Value
    needed: bool | tuple[str, str] = True
    owner: str = "CK-27"
    filled: bool = False
    only: tuple[str, str] | None = None
    not_beside: tuple[str, str] | None = None
    beside: tuple[str, str] | None = None


@dataclass(frozen=True)
class Problem:
    """One thing wrong with a file's shape, and the check that refuses it."""

    check: str
    path: FieldPath
    message: str


@dataclass
class Shape:
    """What `compare` found in one file."""

    problems: list[Problem] = field(default_factory=list)
    # Each key the file gives to an item of a list, with the field that holds it.
    keys: list[tuple[str, FieldPath]] = field(default_factory=list)
    # Each key the file points to: the kind of thing, the key, and the field.
    references: list[tuple[str, str, FieldPath]] = field(default_factory=list)


def is_moment(value: object) -> bool:
    """Whether a parsed value is a date and time in UTC."""
    return type(value) is datetime.datetime and value.utcoffset() == datetime.timedelta(0)


def compare(table: Table, content: dict) -> Shape:
    """Compare a parsed file with its format."""
    shape = Shape()
    _compare_table(table, content, (), content, shape)
    return shape


def _given_and_allowed(table: Table, value: dict, name: str) -> bool:
    """Whether a table gives a field, with a value its format allows.

    Only a string's fixed list is looked at. A value outside it is the fault
    of that field alone, and a field that depends on it says nothing more.
    """
    if name not in value:
        return False
    spec = table.fields.get(name)
    if spec is None or not isinstance(spec.value, Text) or not spec.value.one_of:
        return True
    return value[name] in spec.value.one_of


def _compare_table(table: Table, value: dict, path: FieldPath, top: dict, shape: Shape) -> None:
    for name in value:
        if name not in table.fields:
            shape.problems.append(Problem(table.unknown, (*path, name), table.unknown_words))
    for name, spec in table.fields.items():
        here = (*path, name)
        if spec.beside is not None and _given_and_allowed(table, value, spec.beside[0]):
            other, wanted = spec.beside
            if name not in value and value[other] == wanted:
                shape.problems.append(
                    Problem(
                        spec.owner,
                        here,
                        f"required field is missing: it is required beside `{other} = "
                        f"\"{wanted}\"`",
                    )
                )
                continue
            if name in value and value[other] != wanted:
                shape.problems.append(
                    Problem(
                        "CK-27",
                        here,
                        f"is not allowed here: it is allowed only beside `{other} = \"{wanted}\"`",
                    )
                )
                continue
        if name not in value:
            if spec.needed is True:
                shape.problems.append(Problem(spec.owner, here, "required field is missing"))
            elif spec.needed is not False:
                other, wanted = spec.needed
                if top.get(other) == wanted:
                    shape.problems.append(
                        Problem(
                            spec.owner,
                            here,
                            f"required field is missing: it is required when `{other}` "
                            f"is `{wanted}`",
                        )
                    )
            continue
        if spec.only is not None and top.get(spec.only[0]) != spec.only[1]:
            other, wanted = spec.only
            shape.problems.append(
                Problem(
                    "CK-27",
                    here,
                    f"is not allowed here: it is allowed only when `{other}` is `{wanted}`",
                )
            )
            continue
        if spec.not_beside is not None and value.get(spec.not_beside[0]) == spec.not_beside[1]:
            other, unwanted = spec.not_beside
            shape.problems.append(
                Problem(
                    "CK-27",
                    here,
                    f"is not allowed here: it is not allowed beside `{other} = \"{unwanted}\"`",
                )
            )
            continue
        if spec.filled and isinstance(value[name], str) and not value[name].strip():
            shape.problems.append(Problem(spec.owner, here, "is empty"))
            continue
        _compare_value(spec.value, value[name], here, top, shape)


def _compare_value(spec: Value, value: object, path: FieldPath, top: dict, shape: Shape) -> None:
    if isinstance(spec, Text):
        if (
            spec.many
            and isinstance(value, list)
            and len(value) >= 2
            and all(isinstance(item, str) for item in value)
        ):
            shape.problems.append(
                Problem(spec.many, path, f"names {len(value)} where one is wanted")
            )
        elif not isinstance(value, str):
            shape.problems.append(Problem(spec.owner, path, "is not a string"))
        elif spec.one_of and value not in spec.one_of:
            allowed = ", ".join(f"`{word}`" for word in spec.one_of)
            shape.problems.append(Problem(spec.owner, path, f"is not one of {allowed}"))
        elif spec.written and not re.fullmatch(spec.written.pattern, value):
            shape.problems.append(Problem(spec.owner, path, f"is not {spec.written.words}"))
        elif spec.refers_to:
            shape.references.append((spec.refers_to, value, path))
    elif isinstance(spec, TextOrTexts):
        if not isinstance(value, str) and not (
            isinstance(value, list) and all(isinstance(item, str) for item in value)
        ):
            shape.problems.append(Problem("CK-27", path, "is not a string or a list of strings"))
    elif isinstance(spec, Flag):
        if not isinstance(value, bool):
            shape.problems.append(Problem("CK-27", path, "is not `true` or `false`"))
    elif isinstance(spec, Day):
        # A date with a time is a `datetime`, which is also a `date`. It is refused.
        if type(value) is not datetime.date:
            shape.problems.append(Problem("CK-27", path, "is not a date written `YYYY-MM-DD`"))
    elif isinstance(spec, Moment):
        # A date and time with no offset says nothing of UTC. It is refused.
        if not is_moment(value):
            shape.problems.append(
                Problem(
                    "CK-27", path, "is not a date and time in UTC, written `YYYY-MM-DDTHH:MM:SSZ`"
                )
            )
    elif isinstance(spec, Whole):
        # `true` is an `int` to Python, and it is not a number here.
        if (
            type(value) is not int
            or value < spec.least
            or (spec.most is not None and value > spec.most)
        ):
            if spec.most is not None:
                words = f"a whole number from {spec.least} to {spec.most}"
            elif spec.least == 0:
                words = "a whole number"
            else:
                words = f"a whole number from {spec.least}"
            shape.problems.append(Problem(spec.owner, path, f"is not {words}"))
    elif isinstance(spec, ListOf):
        if not isinstance(value, list):
            shape.problems.append(Problem("CK-27", path, "is not a list"))
            return
        if len(value) < spec.least:
            shape.problems.append(
                Problem(
                    spec.owner, path, f"holds {len(value)} items, and it holds {spec.least} or more"
                )
            )
        for position, item in enumerate(value):
            _compare_value(spec.item, item, (*path, position), top, shape)
    elif isinstance(spec, Named):
        if not isinstance(value, dict):
            shape.problems.append(Problem("CK-27", path, "is not a table"))
            return
        for name, item in value.items():
            here = (*path, name)
            if spec.written and not re.fullmatch(spec.written.pattern, name):
                shape.problems.append(
                    Problem("CK-27", here, f"is not named as {spec.written.words}")
                )
                continue
            if spec.refers_to:
                shape.references.append((spec.refers_to, name, here))
            _compare_value(spec.item, item, here, top, shape)
    else:
        if not isinstance(value, dict):
            shape.problems.append(Problem("CK-27", path, "is not a table"))
            return
        _compare_table(spec, value, path, top, shape)
        # A table with a `key` field, anywhere below the top of the file, is
        # an item that the file gives a key to.
        if path and "key" in spec.fields and isinstance(value.get("key"), str):
            shape.keys.append((value["key"], (*path, "key")))
