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

Step T3 built two more: a timeline event, `data/events/EV-nnnn.toml`, and a
wave, `data/waves/W-nnn.toml`, each following "Timeline point 1". Where that
point gives a field of an event "as for an entry", the event takes the
entry's fields as "The record format" gives them: its sources with their
readings, its parties, its attributions and its `publication` table. Step E9
has not built the entry's format or its checks. So those parts get the
checks that are built, CK-27 and CK-28 among them, and none of step E9's.

Step T5 built one more: a file of copied fields,
`data/counts/<register>/<name>.copied.toml`, which the fetch writes beside a
count file of the name `<name>.toml`. It also gave a register's file one
optional table, `copied`, which names the register's column for each thing
that "Timeline point 4" lists, and gave a source of an event its field
`register`. `SPEC.md` gives the file's format under "Fetching and counts", as
step T5's reading of 2026-12-07.

Written by an AI builder session (Claude) in step E2, and in step E3, and for
the corrections after steps E3, E4 and E5, and in step E6, and for the
correction after step E6, and in step E7, and in step E8, and in step T3, and
in step T5.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass

from fleetrecord import timeline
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
    TextOrTexts,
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
#
# `copied` was added by step T5. The orchestrator session chose it on
# 2026-12-07, and the owner decides on it at the merge. It names the
# register's column for each thing that "Timeline point 4" lists, and the
# fetch copies those columns and no other. Its keys are fixed. TL-08 refuses
# any other key, as "a copied field that "Timeline point 4" does not list".
# `identifier` and `dates` are needed; a register may lack a column for each
# of the others. That is step T5's reading. TL-08 refuses the table on a
# register that is not used for data. A register used for data whose licence
# is not marked open is CK-39's, as it is without the table.
COPIED_COLUMNS = Table(
    {
        "identifier": Field(Text(), filled=True),
        "dates": Field(ListOf(Text(), least=1)),
        "precision": Field(Text(), needed=False, filled=True),
        "kind": Field(Text(), needed=False, filled=True),
        "sources": Field(ListOf(Text(), least=1), needed=False),
        "ai": Field(Text(), needed=False, filled=True),
    },
    unknown="TL-08",
    unknown_words=(
        "is not one of the things that \"Timeline point 4\" lists, and no other field is copied: "
        "the keys are `identifier`, `dates`, `precision`, `kind`, `sources` and `ai`"
    ),
)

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
            "copied": Field(COPIED_COLUMNS, needed=False),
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

# `data/counts/<register>/<name>.copied.toml`: a file of copied fields. Step
# T5 added it. The fetch writes it from the same copy as the count file
# `<name>.toml` beside it, when the register's file gives a `copied` table.
# Its `fetched`, `copy_bytes` and `copy_sha256` are those of the count file.
# `credit` is the register's credit as its file gave it on the day of the
# fetch, and `change_note` is the note of the change that TQ-3 asks for. `copied`
# is the register's `copied` table as its file gave it then. Each `record` is
# one item of the copy, with the columns that table names and no other.
#
# CK-27 holds the file's name to its `fetched` and its folder to its
# `register`, as a name to an ID. CK-28 refuses a `register` that has no file.
# TL-08 refuses a field of a record that the file's `copied` table does not
# name. The columns that its `sources` names are the file's address fields,
# and `address_fields` below adds them.
COPIED = Format(
    name="a file of copied fields",
    id_field="fetched",
    run_rule_lifted=(("copy_sha256",),),
    table=Table(
        {
            "register": Field(Text(refers_to="register"), filled=True),
            "fetched": Field(Day()),
            "copy_bytes": Field(Whole()),
            "copy_sha256": Field(Text(written=DIGEST)),
            "credit": Field(Text(), filled=True),
            "change_note": Field(Text(), filled=True),
            "copied": Field(COPIED_COLUMNS),
            "record": Field(ListOf(Named(TextOrTexts()))),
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

# The parts of an entry that a timeline event takes "as for an entry". Each
# follows its table under "The record format". Step T3 wrote them for the
# event. Step E9 builds the entry's own format and its checks.
#
# A field that "The record format" asks for only beside another field's value
# is optional here: a source's `url`, `published` and `published_text`, its
# `not_opened`, a party's `author_of`, an attribution's `party`, `model`,
# `confirmed_by`, `quote`, `text` and `read`. The checks that ask for them,
# CK-03, CK-05, CK-08 and CK-13 among them, are step E9's.
#
# A source's `revised` is left out. "The record format" gives it as "a list of
# dates ... each with a `note`", and names no field for the date. Step T3's
# report puts that to the owner. A source that gives it is refused as having
# an unknown field.
SOURCE_KINDS = (
    "first_report",
    "follow_up",
    "attribution_report",
    "operator_statement",
    "platform_statement",
    "government_statement",
    "review",
    "press",
    "aggregator",
    "dataset",
    "public_log",
    "reply",
    "vendor_advisory",
)
NOT_OPENED = ("search_summaries_only", "refused", "unreadable", "not_tried")
PARTY_KINDS = ("organisation", "author", "office")
PARTY_ROLES = (
    "operator",
    "model_maker",
    "venue",
    "infrastructure",
    "finder",
    "reviewer",
    "responder",
    "vendor",
)
ATTRIBUTION_KINDS = ("operator", "model")
BASES = ("operator_confirmation", "finders_hedged_words", "not_named")
READ = ("first_hand", "second_hand", "unread")
EVIDENCE = (
    "operator_statement",
    "platform_statement",
    "self_identification",
    "content",
    "hosting",
    "naming_artefact",
    "shared_addresses",
    "shared_targets",
    "shared_tactics",
    "timing",
    "detector",
    "benchmark_match",
    "other",
)
STATES = ("draft", "publishable", "suspended", "withdrawn")
REPLY_STATES = ("not_sent", "sent", "replied")

# A reading of a source: one reader reading one source on one day in one way.
SOURCE_READING = Table(
    {
        "key": Field(Text()),
        "by": Field(Text(refers_to="reader")),
        "on": Field(Day()),
        "how": Field(Text(one_of=READING_KINDS)),
        "covered": Field(Text()),
    }
)

# A source's fields "as for an entry". A key in `known_through` is the key of
# another source of the same file, and CK-28 refuses one that is not.
SOURCE_FIELDS = {
    "key": Field(Text()),
    "publisher": Field(Text()),
    "authors": Field(ListOf(Text()), needed=False),
    "title": Field(Text(), needed=False),
    "url": Field(Text(), needed=False),
    "published": Field(Day(), needed=False),
    "published_text": Field(Text(), needed=False),
    "kind": Field(Text(one_of=SOURCE_KINDS)),
    "readings": Field(ListOf(SOURCE_READING)),
    "not_opened": Field(Text(one_of=NOT_OPENED), needed=False),
    "not_opened_note": Field(Text(), needed=False),
    "known_through": Field(ListOf(Text(refers_to="source")), needed=False),
}

PARTY = Table(
    {
        "key": Field(Text()),
        "name": Field(Text()),
        "kind": Field(Text(one_of=PARTY_KINDS)),
        "roles": Field(ListOf(Text(one_of=PARTY_ROLES), least=1)),
        "author_of": Field(ListOf(Text(refers_to="source")), needed=False),
    }
)

# An attribution's `confirmed_by` names responses. An event has no
# `responses`, so CK-28 refuses any key there. Step T3's report puts that to
# the owner.
ATTRIBUTION = Table(
    {
        "key": Field(Text()),
        "kind": Field(Text(one_of=ATTRIBUTION_KINDS)),
        "named": Field(Flag()),
        "party": Field(Text(refers_to="party"), needed=False),
        "model": Field(Text(), needed=False),
        "basis": Field(Text(one_of=BASES)),
        "confirmed_by": Field(ListOf(Text(refers_to="response")), needed=False),
        "quote": Field(Text(), needed=False),
        "text": Field(Text(), needed=False),
        "scope": Field(Text(), needed=False),
        "sources": Field(ListOf(Text(refers_to="source"))),
        "rests_on": Field(ListOf(Text(refers_to="reading"))),
        "read": Field(Text(one_of=READ), needed=False),
        "evidence": Field(ListOf(Text(one_of=EVIDENCE), least=1)),
        "hosting_only": Field(Flag()),
        "note": Field(Text(), needed=False),
    }
)

PUBLICATION = Table(
    {
        "state": Field(Text(one_of=STATES)),
        "last_checked": Field(Day()),
        "last_checked_by": Field(Text(refers_to="reader")),
        "legal_view": Field(Day(), needed=False),
        "owner_signoff": Field(Day(), needed=False),
        "signed_hash": Field(Text(written=DIGEST), needed=False),
        "replies": Field(
            ListOf(
                Table(
                    {
                        "party": Field(Text(refers_to="party")),
                        "state": Field(Text(one_of=REPLY_STATES)),
                        "notice_sent": Field(Day(), needed=False),
                        "reply_received": Field(Day(), needed=False),
                    }
                )
            )
        ),
        "notice": Field(Table({"date": Field(Day()), "text": Field(Text())}), needed=False),
    }
)

EVENT_ID = Written(r"EV-[0-9]{4}", "an event's ID: `EV` and a hyphen, then four digits")
WAVE_ID = Written(r"W-[0-9]{3}", "a wave's ID: `W` and a hyphen, then three digits")


def _event_value(value: Text) -> Field:
    """A field of an event that TL-01 asks for: its absence, and a value
    outside its fixed list, are TL-01's."""
    return Field(value, owner="TL-01")


# `data/events/EV-nnnn.toml`: one event, as "Timeline point 1" gives it, with
# the `ai` items of "Timeline point 2" and the `responds_to` items of
# "Timeline point 3".
#
# TL-01 owns the absence of the ten things its row names: the ID, the kind,
# the title, the sentence, the date, `date_is`, the precision, a source, an
# `ai` item and an inclusion rule. It owns a value outside the fixed list of
# a field that the timeline adds: `kind`, `date_is`, `precision`, a source's
# `role`, an item's `says` and each inclusion rule's number. The fixed lists of
# the parts "as for an entry" stay CK-27's, as they will be for an entry.
#
# TL-02 owns the absence of an `ai` item's `source`, because it refuses an
# item whose source is not in its event. A quote beside `says =
# "not_mentioned"` is CK-27's: that item "has no quote", so the field is not
# allowed there.
#
# TL-05 owns every fault of a `responds_to` item's `event`, `source`, `quote`
# and `rests_on`, and of each name in `wave`: their absence, an empty one, and
# one that points to nothing. So none of those is marked as a reference here.
#
# A `same_as` item is "another event that may be the same act, with the reason
# in the sources' words". The spec names no field for it. Step T3 reads it as
# taking the four fields of a `responds_to` item: the event, the source of
# this event whose words give the reason, the words as a quote, and the
# readings they rest on. No mechanical check of the timeline reads it, so its
# references are CK-28's. Step T3's report puts that to the owner.
EVENT = Format(
    name="a timeline event",
    id_field="id",
    address_fields=(("sources", ANY, "url"),),
    run_rule_lifted=(("publication", "signed_hash"),),
    table=Table(
        {
            "id": Field(Text(written=EVENT_ID), owner="TL-01"),
            "kind": _event_value(Text(one_of=timeline.KINDS, owner="TL-01")),
            "title": Field(Text(), owner="TL-01", filled=True),
            "sentence": Field(Text(), owner="TL-01", filled=True),
            "date": Field(Day(), owner="TL-01"),
            "date_is": _event_value(Text(one_of=timeline.DATE_IS, owner="TL-01")),
            "precision": _event_value(Text(one_of=timeline.PRECISIONS, owner="TL-01")),
            "date_text": Field(Text(), needed=False, filled=True),
            "sources": Field(
                ListOf(
                    Table(
                        {
                            **SOURCE_FIELDS,
                            "role": Field(Text(one_of=timeline.ROLES, owner="TL-01")),
                            "register": Field(
                                Text(),
                                needed=False,
                                owner="TL-08",
                                filled=True,
                                beside=("role", timeline.REGISTER_ROLE),
                            ),
                        }
                    ),
                    least=1,
                    owner="TL-01",
                ),
                owner="TL-01",
            ),
            "ai": Field(
                ListOf(
                    Table(
                        {
                            "source": Field(Text(), owner="TL-02"),
                            "says": Field(Text(one_of=timeline.SAYS, owner="TL-01")),
                            "quote": Field(
                                Text(), needed=False, not_beside=("says", timeline.NOT_MENTIONED)
                            ),
                            "hedged": Field(Flag()),
                            "rests_on": Field(ListOf(Text(refers_to="reading"))),
                        }
                    ),
                    least=1,
                    owner="TL-01",
                ),
                owner="TL-01",
            ),
            "ai_line": Field(Text()),
            "responds_to": Field(
                ListOf(
                    Table(
                        {
                            "event": Field(Text(), owner="TL-05", filled=True),
                            "source": Field(Text(), owner="TL-05", filled=True),
                            "quote": Field(Text(), owner="TL-05", filled=True),
                            "rests_on": Field(ListOf(Text(refers_to="reading")), owner="TL-05"),
                        }
                    )
                )
            ),
            "same_as": Field(
                ListOf(
                    Table(
                        {
                            "event": Field(Text(refers_to="event")),
                            "source": Field(Text(refers_to="source")),
                            "quote": Field(Text(), filled=True),
                            "rests_on": Field(ListOf(Text(refers_to="reading"))),
                        }
                    )
                )
            ),
            "wave": Field(ListOf(Text()), needed=False),
            "included_by": Field(
                ListOf(
                    Whole(least=timeline.FIRST_RULE, most=timeline.LAST_RULE, owner="TL-01"),
                    least=1,
                    owner="TL-01",
                ),
                owner="TL-01",
            ),
            "parties": Field(ListOf(PARTY)),
            "attributions": Field(ListOf(ATTRIBUTION)),
            "publication": Field(PUBLICATION),
        }
    ),
)

# `data/waves/W-nnn.toml`: a set of events whose own sources each name the
# same campaign, tool or actor, by the same name. "Timeline point 1" gives
# its five fields. No mechanical check of the timeline names a wave's own
# fields, so its format is CK-27's, as every other file's is.
WAVE = Format(
    name="a wave",
    id_field="id",
    table=Table(
        {
            "id": Field(Text(written=WAVE_ID)),
            "kind": Field(Text(one_of=("wave",))),
            "title": Field(Text(), filled=True),
            "sentence": Field(Text(), filled=True),
            "named_as": Field(Text(), filled=True),
        }
    ),
)

FORMATS = (
    RECORD,
    REGISTER,
    COUNTS,
    COPIED,
    FETCH_LOG,
    CHART,
    COMPARISON,
    PAGE,
    UPDATES,
    EVENT,
    WAVE,
)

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
# Since step T3: the timeline's events and waves.
EVENTS = ("data", "events")
WAVES = ("data", "waves")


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


# The end of the name of a file of copied fields, in place of a count file's
# `.toml`. Step T5 added it.
COPIED_SUFFIX = ".copied.toml"


def copied_name(counts_file_name: str) -> str:
    """The name of the file of copied fields beside a count file of a name."""
    return counts_file_name.removesuffix(".toml") + COPIED_SUFFIX


def copied_order(name: str) -> tuple[str, int] | None:
    """What `counts_order` gives for the count file beside a file of copied
    fields of a name. `None` for a name that is not written as such a file's
    name."""
    if not name.endswith(COPIED_SUFFIX):
        return None
    return counts_order(name.removesuffix(COPIED_SUFFIX) + ".toml")


def address_fields(path: str, content: object) -> tuple[FieldPattern, ...]:
    """The address fields of the file at a path, with its content.

    They are the format's own. A file of copied fields adds one for each
    column that its `copied` table names under `sources`: that column of
    every record holds the addresses of the sources the record cites. Step T5
    added this. A file with no format has no address field.
    """
    file_format = format_of(path)
    if file_format is None:
        return ()
    found = file_format.address_fields
    if file_format is COPIED and isinstance(content, dict):
        table = content.get("copied")
        sources = table.get("sources") if isinstance(table, dict) else None
        if isinstance(sources, list):
            found += tuple(
                ("record", ANY, column) for column in sources if isinstance(column, str)
            )
    return found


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
        # Since step T5, a file of copied fields stands beside a count file.
        return COPIED if parts[-1].endswith(COPIED_SUFFIX) else COUNTS
    if parts[:2] == CHARTS and len(parts) == 3:
        return CHART
    if parts[:2] == COMPARISONS and len(parts) == 3:
        return COMPARISON
    if parts[:1] == PAGES and len(parts) == 2:
        return PAGE
    if parts[:2] == EVENTS and len(parts) == 3:
        return EVENT
    if parts[:2] == WAVES and len(parts) == 3:
        return WAVE
    return None
