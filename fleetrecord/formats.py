"""The format of each kind of data file, and which file has which format.

A format says what a file must hold. The validator has a format only for the
kinds of file that the build steps done so far have built. A file with no
format is refused: the validator cannot say that it passes.

Step E2 built two formats: the record file and a register's file. Each follows
its table in `SPEC.md`, under "The record format" and under "Registers".

Step E3 built two more: a count file and the fetch log. Each follows its table
under "Fetching and counts". It also gave the record file its `fetch_agent`
field.

The correction after step E3 gave a line of the fetch log one more field,
`robots_absent`.

The correction after step E4 gave a register's file one optional field,
`items_key`, and lifted the run rule of CK-10 in the three fields of the
fetch log that name hosts.

The correction after step E5 gave a count file a second form of name, for a
later fetch of one register on the same day.

Step E6 built three more: a chart file and a comparison file, each following
its table under "Charts and the page where the registers disagree", and a
fixed page text, following "Fixed page texts". The build reads all three.

The correction after step E6 gave a register's file one optional field,
`note`.

Step E7 built one more: the list of updates, `data/updates.toml`, following
its table under "The email".

Step E8 gave the record file one optional field, `site_url`, the site's
address, and made it the record file's one address field.

Written by an AI builder session (Claude) in step E2, and in step E3, and for
the corrections after steps E3, E4 and E5, and in step E6, and for the
correction after step E6, and in step E7, and in step E8.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass

from fleetrecord.fields import ANY, FieldPattern
from fleetrecord.schema import (
    Day,
    Field,
    Flag,
    ListOf,
    Moment,
    Named,
    Table,
    Text,
    Whole,
    Written,
)


@dataclass(frozen=True)
class Format:
    """What one kind of file holds.

    `id_field` is the top-level field that must equal the file's name without
    `.toml`. A kind of file with one fixed name has none.

    `address_fields` are the fields that exist to hold a web address, each
    named by its path from the top of the file. CK-11 lets an address stand in
    such a field, or in an item of it, and nowhere else. CK-10 does not apply
    its run rule there, because an address cannot be reworded.

    `run_rule_lifted` are the other fields in which CK-10 does not apply its
    run rule: the study's own hashes, and the path of a count file. `SPEC.md`
    names each of them in its definition of a credential-shaped string.
    """

    name: str
    table: Table
    id_field: str = ""
    address_fields: tuple[FieldPattern, ...] = ()
    run_rule_lifted: tuple[FieldPattern, ...] = ()


# How a source, a licence or a set of terms was read.
READING_KINDS = ("full_text", "extracts", "tool_summary")

# `data/record.toml`. `owner` is the owner's handle. The spec gave that field
# its name on 2026-11-22, after step E2.
#
# `fetch_agent` is the user agent the fetch command sends. "Fetching and
# counts" names the field and does not say whether a record file must have it.
# So the format takes it and does not ask for it, and the fetch command
# refuses to run without it.
#
# `site_url` is the site's address. Step E8 added it, after the owner chose
# the host on 2026-11-28. It is an address field, so CK-11 lets the address
# stand there. The format takes it and does not ask for it, as it does
# `fetch_agent`: an invented record may leave it out, and the email then gives
# each page as its path on the site.
RECORD = Format(
    name="the record file",
    address_fields=(("site_url",),),
    table=Table(
        {
            "name": Field(Text()),
            "owner": Field(Text()),
            "fetch_agent": Field(Text(), needed=False),
            "site_url": Field(Text(), needed=False, filled=True),
            "compiled_with": Field(Table({"system": Field(Text()), "maker": Field(Text())})),
            "readers": Field(
                ListOf(
                    Table(
                        {
                            "key": Field(Text()),
                            "kind": Field(Text(one_of=("person", "ai"))),
                            "label": Field(Text()),
                        }
                    )
                )
            ),
        }
    ),
)


def _written_down(value: Text) -> Field:
    """A field that CK-39 asks every register's file to give, and not leave empty."""
    return Field(value, owner="CK-39", filled=True)


# The key of the list that holds a register's items, in a JSON copy whose top
# level is a table. It is a plain key, as TOML writes a bare key.
PLAIN_KEY = Written(r"[A-Za-z0-9_-]+", "a plain key: letters, digits, hyphens and underscores")

# `data/registers/<key>.toml`. CK-39 names eight fields as its own, so their
# absence is refused once, under CK-39, and not a second time under CK-27.
# `credit` may be empty, because a register that is only linked has no credit
# to give. An empty credit on a register used for data is CK-42's.
#
# `items_key` was added by the correction after step E4. It is optional, and a
# file may give it only beside `format = "json"`.
#
# `note` was added by the correction after step E6: a line in the study's own
# words that every page naming the register shows beside its name. It is
# optional. A file that gives it may not leave it empty, and CK-27 refuses an
# empty one.
REGISTER = Format(
    name="a register's file",
    id_field="key",
    address_fields=(("url",), ("licence_url",), ("terms_url",), ("data_urls",)),
    table=Table(
        {
            "key": Field(Text()),
            "kind": Field(Text(one_of=("register",))),
            "name": _written_down(Text()),
            "publisher": _written_down(Text()),
            "url": _written_down(Text()),
            "records": Field(Text()),
            "use": Field(Text(one_of=("data", "linked_only", "left_out")), owner="CK-39"),
            "left_out_on": Field(Day(), needed=("use", "left_out"), owner="CK-39"),
            "licence": _written_down(Text()),
            "licence_url": _written_down(Text()),
            "open_licence": Field(Flag()),
            "terms_url": _written_down(Text()),
            "credit": Field(Text(), owner="CK-39"),
            "note": Field(Text(), needed=False, filled=True),
            "fetch_allowed": Field(Flag(), needed=("use", "data")),
            "data_urls": Field(ListOf(Text()), needed=("use", "data")),
            "format": Field(Text(one_of=("csv", "json")), needed=("use", "data")),
            "items_key": Field(Text(written=PLAIN_KEY), needed=False, only=("format", "json")),
            "readings": Field(
                ListOf(
                    Table(
                        {
                            "key": Field(Text()),
                            "of": Field(Text(one_of=("licence", "terms"))),
                            "by": Field(Text(refers_to="reader")),
                            "on": Field(Day()),
                            "how": Field(Text(one_of=READING_KINDS)),
                            "covered": Field(Text()),
                        }
                    )
                )
            ),
            "series": Field(
                ListOf(
                    Table(
                        {
                            "key": Field(Text()),
                            "label": Field(Text()),
                            "definition": Field(Text()),
                            "date_field": Field(Text()),
                            "where": Field(
                                ListOf(Table({"field": Field(Text()), "equals": Field(Text())}))
                            ),
                        }
                    )
                ),
                needed=("use", "data"),
            ),
        }
    ),
)

# The period each count covers. The owner decided open question 18 on
# 2026-11-23: it is the calendar month.
BUCKETS = ("month",)
PERIOD = Written(r"\d{4}-(?:0[1-9]|1[0-2])", "a period written `YYYY-MM`")
DIGEST = Written(r"[0-9a-f]{64}", "a SHA-256 digest, written as 64 hexadecimal digits in lower case")

# `data/counts/<register>/<date>.toml`. The fetch command writes it. The file's
# name is the date of the fetch. Since the correction after step E5, a later
# fetch of the same register on the same day writes `<date>-2.toml`, then
# `<date>-3.toml`, and so on. `counts_name` and `counts_order` say how.
#
# CK-42 owns `register`, because that check refuses a count file that names no
# register. CK-47 owns each count, because that check refuses a count that is
# not a whole number. Each name under `series` is the key of a series of the
# file's register, and CK-28 refuses one that the register does not define.
COUNTS = Format(
    name="a count file",
    id_field="fetched",
    run_rule_lifted=(("copy_sha256",),),
    table=Table(
        {
            "register": Field(Text(), owner="CK-42", filled=True),
            "fetched": Field(Day()),
            "bucket": Field(Text(one_of=BUCKETS)),
            "complete_through": Field(Text(written=PERIOD)),
            "copy_bytes": Field(Whole()),
            "copy_sha256": Field(Text(written=DIGEST)),
            "series": Field(
                Named(Named(Whole(owner="CK-47"), written=PERIOD), refers_to="series")
            ),
        }
    ),
)

# `data/fetches.toml`. The fetch command appends one line for each fetch.
#
# CK-42 owns `register`, as in a count file. CK-45 owns the five fields that
# record the robots check, because that check refuses a line with no robots
# check. The last four fields are absent when nothing was fetched.
#
# `robots_absent` is the fifth of those five. The spec added it on 2026-11-23,
# after step E3: the hosts whose server answered that it has no robots file.
FETCH_LOG = Format(
    name="the fetch log",
    address_fields=(("fetch", ANY, "addresses"),),
    run_rule_lifted=(
        ("fetch", ANY, "copy_sha256"),
        ("fetch", ANY, "counts_sha256"),
        ("fetch", ANY, "counts_file"),
        # Since the correction after step E4: a host cannot be reworded.
        ("fetch", ANY, "robots_hosts"),
        ("fetch", ANY, "robots_unread"),
        ("fetch", ANY, "robots_absent"),
    ),
    table=Table(
        {
            "fetch": Field(
                ListOf(
                    Table(
                        {
                            "n": Field(Whole(least=1)),
                            "register": Field(Text(), owner="CK-42", filled=True),
                            "at": Field(Moment()),
                            "robots_at": Field(Moment(), owner="CK-45"),
                            "robots_hosts": Field(ListOf(Text()), owner="CK-45"),
                            "robots_unread": Field(ListOf(Text()), owner="CK-45"),
                            "robots_absent": Field(ListOf(Text()), owner="CK-45"),
                            "robots_allows": Field(Flag(), owner="CK-45"),
                            "addresses": Field(ListOf(Text())),
                            "copy_bytes": Field(Whole(), needed=False),
                            "copy_sha256": Field(Text(written=DIGEST), needed=False),
                            "counts_file": Field(Text(), needed=False),
                            "counts_sha256": Field(Text(written=DIGEST), needed=False),
                        }
                    )
                )
            )
        }
    ),
)

# The two forms a chart may take. Both are flat: time runs across and the
# count runs up. CK-55 refuses any other form, and owns the field's absence.
FORMS = ("line", "bars")

# `data/charts/<key>.toml`. A chart draws on one register.
#
# CK-28 refuses a `register` that has no file. CK-53 refuses one that names
# more than one register, one that is not used for data, and a series that
# the register does not define. So the chart's series are not marked as
# references here: CK-53 owns them, and one fault gives one refusal.
CHART = Format(
    name="a chart file",
    id_field="key",
    table=Table(
        {
            "key": Field(Text()),
            "kind": Field(Text(one_of=("chart",))),
            "form": Field(Text(one_of=FORMS, owner="CK-55"), owner="CK-55"),
            "title": Field(Text(), filled=True),
            "register": Field(Text(refers_to="register", many="CK-53")),
            "series": Field(ListOf(Text(), least=1)),
            "note": Field(Text(), needed=False, filled=True),
        }
    ),
)

# `data/comparisons/<key>.toml`. CK-51 refuses a comparison with fewer than
# two series or with no note, so it owns both fields' absence. CK-28 refuses a
# `register` that has no file. CK-51 refuses the rest: two series from one
# register, a register not used for data, and a series it does not define.
COMPARISON = Format(
    name="a comparison file",
    id_field="key",
    table=Table(
        {
            "key": Field(Text()),
            "kind": Field(Text(one_of=("comparison",))),
            "title": Field(Text(), filled=True),
            "note": Field(Text(), owner="CK-51", filled=True),
            "series": Field(
                ListOf(
                    Table(
                        {
                            "register": Field(Text(refers_to="register")),
                            "series": Field(Text()),
                        }
                    )
                ),
                owner="CK-51",
            ),
        }
    ),
)

# `pages/<name>.toml`: "a `title`, then a list of `sections`, each with an
# `id`, a `heading` and a list of `paragraphs`". Step E7 built the checks of
# what two page texts must hold: CK-16 for `pages/notices.toml` and CK-21 for
# `pages/about.toml`. It also built the link that a paragraph may hold: CK-11
# lets the address inside a link written `[words](address)` stand in a text of
# a file under `pages/`, and nowhere else.
PAGE = Format(
    name="a fixed page text",
    table=Table(
        {
            "title": Field(Text()),
            "sections": Field(
                ListOf(
                    Table(
                        {
                            "id": Field(Text()),
                            "heading": Field(Text()),
                            "paragraphs": Field(ListOf(Text())),
                        }
                    )
                )
            ),
        }
    ),
)

# `data/updates.toml`: one line for each two-weekly update and its one chart,
# as "The email" gives it. CK-56 refuses an update with no chart or with more
# than one, so it owns the faults of `chart`: its absence, an empty one, a
# list of charts, and a value that is not a chart's key. It also refuses a
# chart that has no file, which CK-28 would refuse as well: the spec names it
# for CK-56, so one fault gives one refusal. `sent` is the date the owner sent
# the email, and is absent until then.
UPDATES = Format(
    name="the list of updates",
    table=Table(
        {
            "update": Field(
                ListOf(
                    Table(
                        {
                            "n": Field(Whole(least=1)),
                            "date": Field(Day()),
                            "chart": Field(
                                Text(owner="CK-56", many="CK-56"), owner="CK-56", filled=True
                            ),
                            "sent": Field(Day(), needed=False),
                        }
                    )
                )
            )
        }
    ),
)

FORMATS = (RECORD, REGISTER, COUNTS, FETCH_LOG, CHART, COMPARISON, PAGE, UPDATES)

RECORD_PATH = "data/record.toml"
FETCH_LOG_PATH = "data/fetches.toml"
UPDATES_PATH = "data/updates.toml"
NOTICES_PATH = "pages/notices.toml"
ABOUT_PATH = "pages/about.toml"
REGISTERS = ("data", "registers")
COUNT_FILES = ("data", "counts")
CHARTS = ("data", "charts")
COMPARISONS = ("data", "comparisons")
PAGES = ("pages",)


def register_path(key: str) -> str:
    """Where the file of the register with a key is, under the root."""
    return "/".join((*REGISTERS, f"{key}.toml"))


def counts_path(key: str, name: str) -> str:
    """Where a count file of a register is, under the root."""
    return "/".join((*COUNT_FILES, key, name))


# The name of a count file, without `.toml`: the date of the fetch, and, for a
# later fetch of the same register on the same day, a hyphen and the fetch's
# number on that day, from 2. The number has no leading zero. The first fetch
# of a day has no number, so the count files written before the correction
# after step E5 keep their names.
_COUNTS_NAME = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(?:-([2-9]|[1-9][0-9]+))?")


def counts_name(day: datetime.date, number: int = 1) -> str:
    """The name of the count file that a register's fetch number `number` on
    a day writes. The first fetch of a day is number 1."""
    if type(number) is not int or number < 1:
        raise ValueError("a fetch's number on its day is a whole number from 1")
    return f"{day.isoformat()}.toml" if number == 1 else f"{day.isoformat()}-{number}.toml"


def counts_order(name: str) -> tuple[str, int] | None:
    """Where a count file's name puts it among its register's count files: the
    date of its fetch, written `YYYY-MM-DD`, and the fetch's number on that
    day. `None` for a name that is not written as a count file's name.

    Sorting a register's count files by this puts them in the order they were
    written, and the last is the latest. Sorting their names as text does
    not: `2031-05-02-2.toml` sorts before `2031-05-02.toml`.
    """
    named = _COUNTS_NAME.fullmatch(name.removesuffix(".toml")) if name.endswith(".toml") else None
    if named is None:
        return None
    return named.group(1), int(named.group(2) or 1)


def format_of(path: str) -> Format | None:
    """The format of the file at a path under the root, or `None` if it has none."""
    if path == RECORD_PATH:
        return RECORD
    if path == FETCH_LOG_PATH:
        return FETCH_LOG
    if path == UPDATES_PATH:
        return UPDATES
    parts = tuple(path.split("/"))
    if not parts[-1].endswith(".toml"):
        return None
    if parts[:2] == REGISTERS and len(parts) == 3:
        return REGISTER
    if parts[:2] == COUNT_FILES and len(parts) == 4:
        return COUNTS
    if parts[:2] == CHARTS and len(parts) == 3:
        return CHART
    if parts[:2] == COMPARISONS and len(parts) == 3:
        return COMPARISON
    if parts[:1] == PAGES and len(parts) == 2:
        return PAGE
    return None
