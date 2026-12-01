"""The mechanical checks built so far.

Each check has the ID and the name that `SPEC.md` gives it under "The
publishing rules as checks". A check reads the files and yields one refusal
for each thing it refuses. It decides nothing by judgement, and no model
takes part.

Step E2 built seven checks: CK-07, CK-10, CK-11, CK-27, CK-28, CK-39 and
CK-40. Step E3 built six more, for the count files, the fetch log and the
network: CK-42, CK-43, CK-44, CK-45, CK-47 and CK-48. It also taught five of
the first seven what the new files hold: CK-10, CK-11, CK-27, CK-28 and the
second part of CK-40.

Where two checks could refuse the same fault, one of them owns it, so that
one fault gives one refusal. A check that reads a field's meaning leaves a
field of the wrong shape to CK-27.

A refusal never repeats the address, the host or the credential-shaped string
that it refuses. It names the file and the field, so that the text is not
copied into a terminal or a log.

The correction after step E3 added two clauses to CK-45, for the hosts that a
line of the fetch log names as having no robots file.

The correction after step E4 added three more clauses to CK-45, and lifted
the run rule of CK-10 in the three fields of the fetch log that name hosts.

The correction after step E5 withdrew CK-44, which refused two fetches of one
register less than 24 hours apart. The owner removed that limit on
2026-11-23. Its code is gone, and its ID is not given to another check. The
same correction let CK-27 take a second form of a count file's name.

Step E6 built the four checks the spec marks "Required in E6", for the chart
files and the comparison files: CK-51, CK-52, CK-53 and CK-55. CK-52 holds
only for a release, so it runs only when the validator is asked for one. The
step also taught CK-28 the `register` that a chart or a comparison names.

Step E7 built the three checks the spec marks "Required in E7": CK-16 and
CK-21, for what the page texts must hold, and CK-56, for the list of updates.
It also built the part of CK-11 that the page texts need: the address inside
a link written `[words](address)` may stand in a text of a file under
`pages/`, and a link in any other file is refused.

Written by an AI builder session (Claude) in step E2, and in step E3, and for
the corrections after steps E3, E4 and E5, and in step E6 and step E7.
"""

from __future__ import annotations

import datetime
import json
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass

from fleetrecord import detect, fields, formats, imports
from fleetrecord.hashing import content_hash
from fleetrecord.registers import (
    first_read_in_full,
    hosts_of,
    is_written,
    read_in_full,
    texts,
    to_read_in_full,
)
from fleetrecord.schema import Shape, compare, is_moment
from fleetrecord.tree import File, Module


@dataclass(frozen=True, order=True)
class Refusal:
    """One thing one check refuses: the file, the check, the field, a message."""

    file: str
    check: str
    field: str
    message: str

    def line(self) -> str:
        """The one line the validator prints for this refusal."""
        return f"{self.check} {self.file} {self.field}: {self.message}"


class Tree:
    """The files of one root, as the checks see them."""

    def __init__(self, files: list[File], modules: Iterable[Module] = ()) -> None:
        self.files = files
        # The package's own modules under the root. Only CK-48 reads them.
        self.modules = list(modules)
        # Each file that has a format, compared with it.
        self.shapes: dict[str, Shape] = {}
        for file in self.readable():
            file_format = formats.format_of(file.path)
            if file_format is not None:
                self.shapes[file.path] = compare(file_format.table, file.content)
        self.readers = self._readers()
        # A register is known by its file's name. CK-27 holds the `key` field to it.
        self.register_keys = {
            file.path.rsplit("/", 1)[-1].removesuffix(".toml")
            for file in self.files
            if formats.format_of(file.path) is formats.REGISTER
        }

    def readable(self) -> list[File]:
        """The files that could be read as TOML."""
        return [file for file in self.files if file.content is not None]

    def of_format(self, file_format: formats.Format) -> list[File]:
        """The readable files that have one format."""
        return [
            file for file in self.readable() if formats.format_of(file.path) is file_format
        ]

    def _readers(self) -> set[str]:
        """The keys of the readers the record file lists."""
        found = set()
        for file in self.of_format(formats.RECORD):
            readers = file.content.get("readers")
            for reader in readers if isinstance(readers, list) else []:
                if isinstance(reader, dict) and isinstance(reader.get("key"), str):
                    found.add(reader["key"])
        return found

    def register(self, name: object) -> File | None:
        """The readable file of the register a value names, if there is one."""
        if not isinstance(name, str):
            return None
        wanted = formats.register_path(name)
        return next((file for file in self.readable() if file.path == wanted), None)

    def fetch_lines(self) -> list[tuple[int, dict]]:
        """Each line of the fetch log that is a table, with its position."""
        lines = []
        for file in self.of_format(formats.FETCH_LOG):
            listed = file.content.get("fetch")
            for position, line in enumerate(listed if isinstance(listed, list) else []):
                if isinstance(line, dict):
                    lines.append((position, line))
        return lines

    def problems(self, check: str) -> Iterator[Refusal]:
        """The faults of shape that one check owns, in every file with a format."""
        for path, shape in self.shapes.items():
            for problem in shape.problems:
                if problem.check == check:
                    yield Refusal(path, check, fields.show(problem.path), problem.message)


@dataclass(frozen=True)
class Check:
    """One check. `release` is `True` for a check that holds only for a
    release, which runs only when the validator is asked for one."""

    id: str
    name: str
    run: Callable[[Tree], Iterator[Refusal]]
    release: bool = False


def _in_one_of(path: fields.FieldPath, listed: tuple[fields.FieldPattern, ...]) -> bool:
    return any(fields.inside(path, field) for field in listed)


def _in_address_field(file: File, path: fields.FieldPath) -> bool:
    """Whether a path is in one of the address fields of the file's format.

    A file with no format has no address field.
    """
    file_format = formats.format_of(file.path)
    return _in_one_of(path, file_format.address_fields) if file_format else False


def _run_rule_lifted(file: File, path: fields.FieldPath) -> bool:
    """Whether a path is in a field for which the spec lifts the run rule."""
    file_format = formats.format_of(file.path)
    if file_format is None:
        return False
    return _in_one_of(path, file_format.address_fields + file_format.run_rule_lifted)


def _line_field(position: int, *names: str | int) -> str:
    """A field of one line of the fetch log, as a refusal prints it."""
    return fields.show(("fetch", position, *names))


def _moment(value: object) -> datetime.datetime | None:
    """A date and time in UTC as it is, or `None` when the value is not one."""
    return value if is_moment(value) else None


# CK-07


def ip_address(tree: Tree) -> Iterator[Refusal]:
    """An IPv4 or IPv6 address in any field, an address field included."""
    for file in tree.readable():
        for path, text in fields.strings(file.content):
            if detect.ipv4_addresses(text):
                yield Refusal(file.path, "CK-07", fields.show(path), "holds an IPv4 address")
            if detect.ipv6_addresses(text):
                yield Refusal(file.path, "CK-07", fields.show(path), "holds an IPv6 address")


# CK-10


def credential_shaped(tree: Tree) -> Iterator[Refusal]:
    """A credential-shaped string in any field.

    The spec lifts the run rule, and only that rule, for a few fields. An
    address cannot be reworded, so the rule is lifted in the address fields of
    a register's file and of the fetch log. The fetch command writes hashes
    and the path of a count file, so the rule is lifted in the `copy_sha256`,
    `counts_sha256` and `counts_file` fields of a count file and of the fetch
    log. The other three shapes are refused there as everywhere.

    Since 2026-11-23, after step E4, the rule is also lifted in the three
    fields of the fetch log that name hosts: `robots_hosts`, `robots_unread`
    and `robots_absent`. A host cannot be reworded either, and CK-07 still
    refuses an IP address there.

    The spec also lifts the run rule for a source's `url` and for the `hash`
    and `signed_hash` fields. No format built so far has one of those.
    """
    for file in tree.readable():
        for path, text in fields.strings(file.content):
            run_rule = not _run_rule_lifted(file, path)
            for shape in detect.credential_shapes(text, run_rule=run_rule):
                yield Refusal(file.path, "CK-10", fields.show(path), f"holds {shape}")


# CK-11


def address_only_in_sources(tree: Tree) -> Iterator[Refusal]:
    """A web address, or a percent-encoded sequence, outside an address field.

    The address fields are the ones each format lists: four in a register's
    file, and `addresses` in each line of the fetch log. A file with no format
    has none. The spec refuses a percent-encoded sequence "in any text field".
    This check reads an address field as not being a text field, because an
    address cannot be reworded.

    Since 2026-11-22, after step E2, the spec also lets the address inside a
    link stand in a text of a file under `pages/`, and refuses a link in any
    other file. Step E7 built that part, with the page texts. In a file under
    `pages/`, the check reads each text with the address of each link written
    `[words](address)` taken out, so an address outside a link is still
    refused. In any other file, a link is refused, and its address is not
    refused a second time.
    """
    for file in tree.readable():
        in_pages = file.path.startswith(f"{formats.PAGES[0]}/")
        for path, text in fields.strings(file.content):
            if _in_address_field(file, path):
                continue
            if not in_pages and detect.links(text):
                yield Refusal(
                    file.path,
                    "CK-11",
                    fields.show(path),
                    "holds a link written `[words](address)`: a link may stand only in a text "
                    "of a file under `pages/`",
                )
            text = detect.without_link_addresses(text)
            parts = detect.web_address_parts(text)
            if parts:
                yield Refusal(
                    file.path,
                    "CK-11",
                    fields.show(path),
                    f"holds a web address with {' and '.join(parts)}, outside an address field",
                )
            if detect.has_percent_encoding(text):
                yield Refusal(
                    file.path, "CK-11", fields.show(path), "holds a percent-encoded sequence"
                )


# CK-27


def schema(tree: Tree) -> Iterator[Refusal]:
    """A file that cannot be read or has no format; an unknown field, a
    missing required field, a value of the wrong type or outside its fixed
    list; a file whose name is not its ID; a duplicate key inside a file.

    A count file's name is the date of its fetch, so that date is held to the
    name as an ID is. Since the correction after step E5, a count file's name
    may also be that date followed by a hyphen and a number from 2: the name
    of a later fetch of the same register on the same day.
    """
    for file in tree.files:
        if file.unreadable is not None:
            yield Refusal(file.path, "CK-27", "-", file.unreadable)
            continue
        file_format = formats.format_of(file.path)
        if file_format is None:
            yield Refusal(file.path, "CK-27", "-", "the validator has no format for this file")
            continue
        seen = set()
        for key, path in tree.shapes[file.path].keys:
            if key in seen:
                yield Refusal(
                    file.path,
                    "CK-27",
                    fields.show(path),
                    f"duplicate key {json.dumps(key)}: a key is used once in a file",
                )
            seen.add(key)
        if file_format is formats.COUNTS:
            fetched = file.content.get("fetched")
            order = formats.counts_order(file.path.rsplit("/", 1)[-1])
            if type(fetched) is datetime.date and (order is None or order[0] != fetched.isoformat()):
                yield Refusal(
                    file.path,
                    "CK-27",
                    "fetched",
                    "the file's name is not this date followed by `.toml`, or by a hyphen, a "
                    "number from 2 and `.toml`",
                )
        elif file_format.id_field:
            own_id = file.content.get(file_format.id_field)
            name = file.path.rsplit("/", 1)[-1].removesuffix(".toml")
            if isinstance(own_id, str) and own_id != name:
                yield Refusal(
                    file.path,
                    "CK-27",
                    file_format.id_field,
                    "the file's name is not this value followed by `.toml`",
                )
    yield from tree.problems("CK-27")


# CK-28

# What lists each kind of thing a file can point to.
LISTED_BY = {
    "reader": "the record file",
    "series": "the register's file",
    "register": "`data/registers/`",
}


def cross_reference(tree: Tree) -> Iterator[Refusal]:
    """A reference to something that does not exist.

    The formats built so far hold three kinds of reference. The reader of a
    reading must be a reader the record file lists. Each series of a count
    file must be a series that the file's register defines. Since step E6,
    the register that a chart or a comparison names must have a file.

    A count file whose register has no file is CK-42's, and this check then
    says nothing of its series. The series that a chart or a comparison names
    are CK-53's and CK-51's, which the spec names for them. The chart that an
    update names is CK-56's, which the spec names for it since step E7 built
    the list of updates.
    """
    for path, shape in tree.shapes.items():
        series = _series_of_register(tree, path)
        for kind, key, field in shape.references:
            if kind == "reader":
                known = tree.readers
            elif kind == "register":
                known = tree.register_keys
            else:
                known = series
            if known is not None and key not in known:
                yield Refusal(
                    path,
                    "CK-28",
                    fields.show(field),
                    f"names the {kind} {json.dumps(key)}, which {LISTED_BY[kind]} does not list",
                )


def _series_of_register(tree: Tree, path: str) -> set[str] | None:
    """The keys of the series that the register of a count file defines, or
    `None` when the file's register cannot be read."""
    file = next(file for file in tree.readable() if file.path == path)
    register = tree.register(file.content.get("register"))
    listed = register.content.get("series") if register else None
    if not isinstance(listed, list):
        return None
    return {
        series["key"]
        for series in listed
        if isinstance(series, dict) and isinstance(series.get("key"), str)
    }


# CK-39


# What a register's file says when the register states no licence.
NO_LICENCE = "none stated"
NO_LICENCE_ADDRESS = "none"


def register_written_down(tree: Tree) -> Iterator[Refusal]:
    """A register's file without its name, publisher, address, licence,
    licence address, terms address, credit or `use`; one used for data whose
    licence is not marked open; one left out with no date.

    Since 2026-11-22, after step E2, the spec also says which values go
    together when a register states no licence, as a proposal of the session
    that drafted it. `licence` is `none stated` exactly when `licence_url` is
    `none`, and `open_licence` is then `false`. A licence or a licence address
    that is missing, empty or not a string is refused once, above or by CK-27,
    and is not looked at here.
    """
    yield from tree.problems("CK-39")
    for file in tree.of_format(formats.REGISTER):
        content = file.content
        if content.get("use") == "data" and content.get("open_licence") is False:
            yield Refusal(
                file.path,
                "CK-39",
                "open_licence",
                "the register is used for data, and its licence is not marked open",
            )
        licence, address = content.get("licence"), content.get("licence_url")
        if not (is_written(licence) and is_written(address)):
            continue
        if licence == NO_LICENCE:
            if content.get("open_licence") is True:
                yield Refusal(
                    file.path,
                    "CK-39",
                    "open_licence",
                    "the register states no licence, and its licence is marked open",
                )
            if address != NO_LICENCE_ADDRESS:
                yield Refusal(
                    file.path,
                    "CK-39",
                    "licence_url",
                    "the register states no licence, and this is not `none`",
                )
        elif address == NO_LICENCE_ADDRESS:
            yield Refusal(
                file.path,
                "CK-39",
                "licence_url",
                "the register names a licence, and this is `none`",
            )


# CK-40


def licence_read_first(tree: Tree) -> Iterator[Refusal]:
    """A register used for data without a `full_text` reading of its licence,
    or of its terms where it publishes terms, by a reader the record file
    lists; a fetch-log line dated before either reading.

    Step E3 built the second part, with the fetch log. A line is dated before
    a reading when its day is earlier than the day the licence, or the terms,
    were first read in full. A reading and a fetch on one day pass, because a
    reading records a day and no time.
    """
    for file in tree.of_format(formats.REGISTER):
        content = file.content
        if content.get("use") != "data" or not isinstance(content.get("readings"), list):
            continue
        for thing in to_read_in_full(content):
            if not read_in_full(content, thing, tree.readers):
                yield Refusal(
                    file.path,
                    "CK-40",
                    "readings",
                    f"the register is used for data, and no reader the record file lists "
                    f"has read its {thing} in full",
                )
    for position, line in tree.fetch_lines():
        register, at = tree.register(line.get("register")), _moment(line.get("at"))
        if register is None or at is None:
            continue
        for thing in to_read_in_full(register.content):
            first = first_read_in_full(register.content, thing, tree.readers)
            if first is not None and at.date() < first:
                yield Refusal(
                    formats.FETCH_LOG_PATH,
                    "CK-40",
                    _line_field(position, "at"),
                    f"is dated before the register's {thing} was first read in full",
                )


# CK-42


def credit_with_data(tree: Tree) -> Iterator[Refusal]:
    """A count file or a fetch-log line that names no register, or one that
    does not exist; a register used for data with an empty credit.

    A register exists when it has a file under `data/registers/`.
    """
    yield from tree.problems("CK-42")
    named = [(file.path, "register", file.content) for file in tree.of_format(formats.COUNTS)]
    named += [
        (formats.FETCH_LOG_PATH, _line_field(position, "register"), line)
        for position, line in tree.fetch_lines()
    ]
    for path, field, holder in named:
        name = holder.get("register")
        if is_written(name) and name not in tree.register_keys:
            yield Refusal(
                path,
                "CK-42",
                field,
                f"names the register {json.dumps(name)}, which has no file under "
                f"`data/registers/`",
            )
    for file in tree.of_format(formats.REGISTER):
        credit = file.content.get("credit")
        if file.content.get("use") == "data" and isinstance(credit, str) and not credit.strip():
            yield Refusal(
                file.path, "CK-42", "credit", "the register is used for data, and its credit is empty"
            )


# CK-43

NOT_FOR_DATA = ("linked_only", "left_out")


def no_data_from_unused(tree: Tree) -> Iterator[Refusal]:
    """A count file for a register whose `use` is `linked_only` or `left_out`;
    a fetch-log line for such a register, dated on or after the day it was
    left out.

    Only a register that is left out has such a day. So the second part reads
    `left_out_on`, and says nothing of a register that is only linked.
    """
    for file in tree.of_format(formats.COUNTS):
        register = tree.register(file.content.get("register"))
        use = register.content.get("use") if register else None
        if use in NOT_FOR_DATA:
            yield Refusal(
                file.path,
                "CK-43",
                "register",
                f"the register's `use` is `{use}`, and a register that is not used for data "
                f"has no count file",
            )
    for position, line in tree.fetch_lines():
        register, at = tree.register(line.get("register")), _moment(line.get("at"))
        if register is None or at is None or register.content.get("use") != "left_out":
            continue
        left_out_on = register.content.get("left_out_on")
        if type(left_out_on) is datetime.date and at.date() >= left_out_on:
            yield Refusal(
                formats.FETCH_LOG_PATH,
                "CK-43",
                _line_field(position, "at"),
                "is on or after the day the register was left out",
            )


# CK-44 was withdrawn on 2026-11-23, after step E5. It refused two lines of
# the fetch log for one register less than 24 hours apart. The owner removed
# that limit. Its ID is kept, and is not given to another check.


# CK-45

# The fields of a line that say something was fetched.
FETCHED_FIELDS = ("copy_bytes", "copy_sha256", "counts_file", "counts_sha256")


def fetch_allowed(tree: Tree) -> Iterator[Refusal]:
    """A fetch-log line with no robots check; one whose robots check did not
    cover the host of every address in the register's `data_urls`; one that
    fetched an address although its robots check did not allow it; one for a
    register whose file does not say `fetch_allowed = true`; an address that
    is not one of the register's `data_urls`; one that names a host under
    `robots_unread` and does not say `robots_allows = false`, or names one
    there that is not among its `robots_hosts`.

    Since 2026-11-23, after step E3, a line also names the hosts that have no
    robots file, under `robots_absent`. The check holds that list to the
    standard of the other: it refuses a host named there that is not among
    the line's `robots_hosts`, and one that the line also names under
    `robots_unread`. A host cannot both have no robots file and have one that
    could not be read.

    Since 2026-11-23, after step E4, it also refuses three things. A line
    that says `robots_allows = false` although every host it names is under
    `robots_absent`, and none under `robots_unread`: no robots file was read,
    so none could forbid the fetch.
    A line whose `robots_at` is after its `at`: the robots files are read
    before the fetch. And a line whose `n` is not its place in the log: the
    lines are numbered 1, 2, 3, with no gap and no repeat. A number that is
    not a whole number from 1 is CK-27's, and is not looked at here.

    A line has no robots check when it lacks one of the five fields that
    record it. The check reads each line beside the register's file as that
    file stands today.
    """
    yield from tree.problems("CK-45")
    for position, line in tree.fetch_lines():

        def refuse(message: str, *field: str | int) -> Refusal:
            return Refusal(
                formats.FETCH_LOG_PATH, "CK-45", _line_field(position, *field), message
            )

        number = line.get("n")
        if type(number) is int and number >= 1 and number != position + 1:
            yield refuse(
                "is not this line's place in the log: the lines are numbered 1, 2, 3, with no "
                "gap and no repeat",
                "n",
            )
        robots_at, at = _moment(line.get("robots_at")), _moment(line.get("at"))
        if robots_at is not None and at is not None and robots_at > at:
            yield refuse(
                "is after the line's `at`: the robots files are read before the fetch",
                "robots_at",
            )
        hosts, unread = texts(line.get("robots_hosts")), texts(line.get("robots_unread"))
        absent = texts(line.get("robots_absent"))
        addresses, allows = texts(line.get("addresses")), line.get("robots_allows")
        if unread and allows is True:
            yield refuse(
                "says the robots files allowed the fetch, and the line names a host whose "
                "robots file could not be read",
                "robots_allows",
            )
        # A host whose robots file could not be read is reason enough to stop,
        # so this asks that the line names none. A host named both ways is
        # refused below, once.
        if allows is False and hosts and unread == [] and set(hosts) <= set(absent or []):
            yield refuse(
                "says the robots files did not allow the fetch, and every host the line names "
                "has no robots file: no robots file was read, so none could forbid the fetch",
                "robots_allows",
            )
        if hosts is not None:
            for name, listed in (("robots_unread", unread), ("robots_absent", absent)):
                for place, host in enumerate(listed or []):
                    if host not in hosts:
                        yield refuse(
                            "names a host that is not among the line's `robots_hosts`",
                            name,
                            place,
                        )
        if unread is not None:
            for place, host in enumerate(absent or []):
                if host in unread:
                    yield refuse(
                        "names a host that the line also names under `robots_unread`: a host "
                        "cannot both have no robots file and have one that could not be read",
                        "robots_absent",
                        place,
                    )
        if allows is False:
            if addresses:
                yield refuse(
                    "names an address as fetched, and the line's robots check did not allow "
                    "the fetch",
                    "addresses",
                )
            for name in FETCHED_FIELDS:
                if name in line:
                    yield refuse(
                        "is given, and the line's robots check did not allow the fetch", name
                    )
        register = tree.register(line.get("register"))
        if register is None:
            continue
        if register.content.get("fetch_allowed") is not True:
            yield refuse("the register's file does not say `fetch_allowed = true`", "register")
        data_urls = texts(register.content.get("data_urls"))
        if data_urls is None:
            continue
        if hosts is not None and not set(hosts_of(data_urls)) <= set(hosts):
            yield refuse(
                "the robots check did not cover the host of every address in the register's "
                "`data_urls`",
                "robots_hosts",
            )
        for place, address in enumerate(addresses or []):
            if address not in data_urls:
                yield refuse("is not one of the register's `data_urls`", "addresses", place)


# CK-47


def counts_as_fetched(tree: Tree) -> Iterator[Refusal]:
    """A count file with no line in the fetch log; one whose content hash is
    not the hash its line records, which is a count file made or changed by
    hand; a count that is not a whole number; a count file that names more
    than one register.

    A count file names its register in three places: the folder it is in, its
    `register` field, and the line of the fetch log that names the file. It
    names more than one register when two of those differ.
    """
    yield from tree.problems("CK-47")
    lines_for: dict[str, list[dict]] = {}
    for _, line in tree.fetch_lines():
        if isinstance(line.get("counts_file"), str):
            lines_for.setdefault(line["counts_file"], []).append(line)
    for file in tree.of_format(formats.COUNTS):
        named = file.content.get("register")
        if is_written(named) and named != file.path.split("/")[2]:
            yield Refusal(
                file.path,
                "CK-47",
                "register",
                "the file names one register, and the folder it is in names another",
            )
        lines = lines_for.get(file.path.removeprefix("data/"), [])
        if not lines:
            yield Refusal(
                file.path, "CK-47", "-", "no line of the fetch log names this count file"
            )
        own_hash = content_hash(file.content)
        for line in lines:
            if line.get("counts_sha256") != own_hash:
                yield Refusal(
                    file.path,
                    "CK-47",
                    "-",
                    "its content hash is not the one its line of the fetch log records: the "
                    "file was made or changed by hand",
                )
            logged = line.get("register")
            if is_written(named) and is_written(logged) and named != logged:
                yield Refusal(
                    file.path,
                    "CK-47",
                    "register",
                    "the file names one register, and its line of the fetch log names another",
                )


# CK-48


def only_fetch_touches_network(tree: Tree) -> Iterator[Refusal]:
    """A module of the package, other than the fetch command, that imports a
    module that opens network connections.

    The check reads the package's modules under the root as text. A module
    that cannot be read as Python is refused, because its imports cannot be
    checked. The spec gives this check a second part, a test run that opens a
    connection. A validator cannot see a test run, so the tests carry that
    part: they run with the network blocked.
    """
    for module in tree.modules:
        if module.path == imports.FETCH_MODULE:
            continue
        try:
            if module.source is None:
                raise ValueError("not UTF-8")
            found = imports.network_imports(module.source)
        except (SyntaxError, ValueError):
            yield Refusal(
                module.path,
                "CK-48",
                "-",
                "cannot be read as Python, so its imports cannot be checked",
            )
            continue
        for line, name in found:
            yield Refusal(
                module.path,
                "CK-48",
                f"line {line}",
                f"imports `{name}`, a module that opens network connections: only the fetch "
                f"command may",
            )


# CK-51


def _series_keys(register: File) -> set[str]:
    """The keys of the series a register's file defines."""
    listed = register.content.get("series")
    return {
        series["key"]
        for series in (listed if isinstance(listed, list) else [])
        if isinstance(series, dict) and isinstance(series.get("key"), str)
    }


def _not_for_data(register: File) -> str | None:
    """The register's `use`, written for a message, when it is not `data`."""
    use = register.content.get("use")
    if use == "data":
        return None
    return f"`{use}`" if isinstance(use, str) else "not given"


def comparison_has_two(tree: Tree) -> Iterator[Refusal]:
    """A comparison with fewer than two series, with two series from one
    register, or with no note; one that draws on a register not used for
    data, or on a series that register does not define.

    The comparison's format names this check as the owner of the absence of
    its note and of its series, and of an empty note. A register that has no
    file is CK-28's, and a series item that is not a table is CK-27's.
    """
    yield from tree.problems("CK-51")
    for file in tree.of_format(formats.COMPARISON):
        items = file.content.get("series")
        if not isinstance(items, list):
            continue
        if len(items) < 2:
            yield Refusal(
                file.path,
                "CK-51",
                "series",
                f"holds {len(items)} series: a comparison sets two or more side by side",
            )
        seen: set[str] = set()
        for place, item in enumerate(items):
            if not isinstance(item, dict) or not isinstance(item.get("register"), str):
                continue
            name = item["register"]
            if name in seen:
                yield Refusal(
                    file.path,
                    "CK-51",
                    fields.show(("series", place, "register")),
                    "names a register that another series of this comparison names: no two "
                    "series come from one register",
                )
                continue
            seen.add(name)
            register = tree.register(name)
            if register is None:
                continue
            use = _not_for_data(register)
            if use is not None:
                yield Refusal(
                    file.path,
                    "CK-51",
                    fields.show(("series", place, "register")),
                    f"names a register whose `use` is {use}: a comparison draws only on "
                    f"registers used for data",
                )
                continue
            series = item.get("series")
            if isinstance(series, str) and series not in _series_keys(register):
                yield Refusal(
                    file.path,
                    "CK-51",
                    fields.show(("series", place, "series")),
                    f"names the series {json.dumps(series)}, which the register's file does "
                    f"not define",
                )


# CK-52

# Where a refusal of the record as a whole is filed: the folder that lacks
# what a release needs. A name that ends in `/` is a folder.
COUNTS_FOLDER = "data/counts/"
COMPARISONS_FOLDER = "data/comparisons/"


def two_registers_in_use(tree: Tree) -> Iterator[Refusal]:
    """With `--release`: fewer than two registers used for data that have a
    count file, or no comparison at all.

    This check holds only for a release. A refusal names the folder that
    lacks what a release needs, because there is no one file to name. A
    register has a count file when a count file names it as its register.
    """
    used = {
        file.path.rsplit("/", 1)[-1].removesuffix(".toml")
        for file in tree.of_format(formats.REGISTER)
        if file.content.get("use") == "data"
    }
    counted = {file.content.get("register") for file in tree.of_format(formats.COUNTS)}
    in_use = used & {name for name in counted if isinstance(name, str)}
    if len(in_use) < 2:
        verb = "is" if len(in_use) == 1 else "are"
        yield Refusal(
            COUNTS_FOLDER,
            "CK-52",
            "-",
            f"a release needs two or more registers used for data that have a count file, "
            f"and there {verb} {len(in_use)}",
        )
    if not tree.of_format(formats.COMPARISON):
        yield Refusal(
            COMPARISONS_FOLDER,
            "CK-52",
            "-",
            "a release needs at least one comparison, and there is none",
        )


# CK-53


def chart_one_register(tree: Tree) -> Iterator[Refusal]:
    """A chart that draws on more than one register, on a register not used
    for data, or on a series that register does not define.

    A `register` that names more than one register is refused through the
    chart's format, which names this check for it. A register that has no
    file is CK-28's. A chart that draws on a register not used for data is
    refused once, and its series are not looked at then.
    """
    yield from tree.problems("CK-53")
    for file in tree.of_format(formats.CHART):
        register = tree.register(file.content.get("register"))
        if register is None:
            continue
        use = _not_for_data(register)
        if use is not None:
            yield Refusal(
                file.path,
                "CK-53",
                "register",
                f"names a register whose `use` is {use}: a chart draws only on a register "
                f"used for data",
            )
            continue
        listed = file.content.get("series")
        defined = _series_keys(register)
        for place, key in enumerate(listed if isinstance(listed, list) else []):
            if isinstance(key, str) and key not in defined:
                yield Refusal(
                    file.path,
                    "CK-53",
                    fields.show(("series", place)),
                    f"names the series {json.dumps(key)}, which the register's file does not "
                    f"define",
                )


# CK-55


def charts_flat(tree: Tree) -> Iterator[Refusal]:
    """A chart whose `form` is not `line` or `bars`.

    The chart's format gives the form's fixed list, and names this check as
    the owner of its faults and of its absence.
    """
    yield from tree.problems("CK-55")


# The page texts: CK-16 and CK-21


def _sections(tree: Tree, path: str) -> tuple[File, list[tuple[int, str, str]]] | None:
    """A page text's sections, each as its place in the list, its `id` and its
    text: its paragraphs joined by a space. `None` when the file is not there
    or cannot be read. A section that is not a table, or whose `id` is not a
    string, is CK-27's, and is left out here."""
    file = next((file for file in tree.readable() if file.path == path), None)
    if file is None:
        return None
    listed = file.content.get("sections")
    found = []
    for place, section in enumerate(listed if isinstance(listed, list) else []):
        if not isinstance(section, dict) or not isinstance(section.get("id"), str):
            continue
        paragraphs = section.get("paragraphs")
        words = " ".join(
            part.strip()
            for part in (paragraphs if isinstance(paragraphs, list) else [])
            if isinstance(part, str)
        ).strip()
        found.append((place, section["id"], words))
    return file, found


def _required_sections(
    tree: Tree, path: str, wanted: tuple[str, ...], check: str, kind: str
) -> Iterator[Refusal]:
    """A page text that lacks a section, or holds one with no words."""
    read = _sections(tree, path)
    if read is None:
        return
    file, sections = read
    for key in wanted:
        given = [(place, words) for place, one, words in sections if one == key]
        if not given:
            yield Refusal(file.path, check, "sections", f"lacks the {kind} `{key}`")
            continue
        place, words = given[0]
        if not words:
            yield Refusal(
                file.path,
                check,
                fields.show(("sections", place, "paragraphs")),
                f"the {kind} `{key}` is empty",
            )


# CK-16

# The seven lines of `pages/notices.toml`, in the order "Fixed page texts"
# gives them. Each is a section whose `id` is the line's key.
NOTICE_LINES = (
    "not_real_time",
    "not_security_advice",
    "no_attribution",
    "ai_help",
    "untested",
    "maker_named",
    "preview",
)


def standing_lines(tree: Tree) -> Iterator[Refusal]:
    """A `pages/notices.toml` that lacks any of its seven lines, or holds an
    empty one.

    Each line is the section whose `id` is the line's key, and its text is the
    section's paragraphs, joined by a space. A line is empty when that text
    holds nothing but spaces. A root with no `pages/notices.toml` is not
    refused here: the build names each line it lacks, and exits 1.
    """
    yield from _required_sections(tree, formats.NOTICES_PATH, NOTICE_LINES, "CK-16", "line")


# CK-21

# The sections of `pages/about.toml`, in the order "What the about page must
# say" gives them.
ABOUT_SECTIONS = (
    "the-study",
    "what-it-is",
    "not-real-time",
    "not-security-advice",
    "no-attribution",
    "out-of-scope",
    "ai-help",
    "how-sources-are-read",
    "registers",
    "owner-reviews",
    "compiled-with",
    "statuses",
    "corrections",
    "owner",
    "nothing-sold",
)
COMPILED_WITH = "compiled-with"


def about_says(tree: Tree) -> Iterator[Refusal]:
    """An about page without any one of its required sections, or whose
    `compiled-with` section does not contain the `system` and `maker` named
    in the record file.

    A required section that holds no words is refused as if it were not
    there. A root with no `pages/about.toml` is not refused here: the build
    names the text it lacks, and exits 1. A record file without the two
    names is CK-27's.
    """
    yield from _required_sections(tree, formats.ABOUT_PATH, ABOUT_SECTIONS, "CK-21", "section")
    read = _sections(tree, formats.ABOUT_PATH)
    if read is None:
        return
    file, sections = read
    given = [(place, words) for place, one, words in sections if one == COMPILED_WITH]
    if not given or not given[0][1]:
        return
    place, words = given[0]
    for record in tree.of_format(formats.RECORD):
        compiled = record.content.get("compiled_with")
        if not isinstance(compiled, dict):
            continue
        for name, what in (("system", "AI system"), ("maker", "company that makes it")):
            value = compiled.get(name)
            if isinstance(value, str) and value.strip() and value not in words:
                yield Refusal(
                    file.path,
                    "CK-21",
                    fields.show(("sections", place, "paragraphs")),
                    f"the section `{COMPILED_WITH}` does not name the {what}, as "
                    f"`compiled_with.{name}` in the record file gives it",
                )


# CK-56


def _chart_keys(tree: Tree) -> set[str]:
    """The keys of the charts: the names of the files under `data/charts/`."""
    return {
        file.path.rsplit("/", 1)[-1].removesuffix(".toml")
        for file in tree.files
        if formats.format_of(file.path) is formats.CHART
    }


def one_chart_per_email(tree: Tree) -> Iterator[Refusal]:
    """An update with no chart, or with more than one; an update whose chart
    does not exist; updates numbered or dated out of order.

    The format names this check as the owner of the faults of `chart`: its
    absence, an empty one, and a list of charts. A chart exists when it has a
    file under `data/charts/`. Updates are numbered 1, 2, 3, with no gap and
    no repeat. An update is dated out of order when its date is earlier than
    the date of the update before it. A number or a date of the wrong kind is
    CK-27's, and is not looked at here.
    """
    yield from tree.problems("CK-56")
    charts = _chart_keys(tree)
    for file in tree.of_format(formats.UPDATES):
        listed = file.content.get("update")
        before: datetime.date | None = None
        for position, line in enumerate(listed if isinstance(listed, list) else []):
            if not isinstance(line, dict):
                continue

            def refuse(message: str, name: str) -> Refusal:
                return Refusal(file.path, "CK-56", fields.show(("update", position, name)), message)

            number = line.get("n")
            if type(number) is int and number >= 1 and number != position + 1:
                yield refuse(
                    "is not this update's place in the list: the updates are numbered 1, 2, 3, "
                    "with no gap and no repeat",
                    "n",
                )
            day = line.get("date")
            if type(day) is datetime.date:
                if before is not None and day < before:
                    yield refuse("is earlier than the date of the update before it", "date")
                before = day
            chart = line.get("chart")
            if isinstance(chart, str) and chart.strip() and chart not in charts:
                yield refuse(
                    f"names the chart {json.dumps(chart)}, which has no file under `data/charts/`",
                    "chart",
                )


# In the order of their IDs.
CHECKS: tuple[Check, ...] = (
    Check("CK-07", "ip-address", ip_address),
    Check("CK-10", "credential-shaped", credential_shaped),
    Check("CK-11", "address-only-in-sources", address_only_in_sources),
    Check("CK-16", "standing-lines", standing_lines),
    Check("CK-21", "about-says", about_says),
    Check("CK-27", "schema", schema),
    Check("CK-28", "cross-reference", cross_reference),
    Check("CK-39", "register-written-down", register_written_down),
    Check("CK-40", "licence-read-first", licence_read_first),
    Check("CK-42", "credit-with-data", credit_with_data),
    Check("CK-43", "no-data-from-unused", no_data_from_unused),
    Check("CK-45", "fetch-allowed", fetch_allowed),
    Check("CK-47", "counts-as-fetched", counts_as_fetched),
    Check("CK-48", "only-fetch-touches-network", only_fetch_touches_network),
    Check("CK-51", "comparison-has-two", comparison_has_two),
    Check("CK-52", "two-registers-in-use", two_registers_in_use, release=True),
    Check("CK-53", "chart-one-register", chart_one_register),
    Check("CK-55", "charts-flat", charts_flat),
    Check("CK-56", "one-chart-per-email", one_chart_per_email),
)
