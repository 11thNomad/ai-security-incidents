"""Check the file of copied fields that step T5 added, and the fetch that
writes it, against local stand-ins and nothing else.

`SPEC.md`, "Timeline point 4": from a register's record the study copies only
its identifier, its dates and their precision, its kind, the addresses of the
sources it cites, and the value of its field about AI. It never copies a
title or a summary. Since step T5 the fetch writes those fields, in a file
beside the count file, for a register whose file gives a `copied` table. A
register without the table is fetched as it was before step T5, byte for
byte.

No address is fetched here. Every test passes the stand-in from
`tests/standins.py`, which answers from memory, and the network is blocked for
the whole run besides. Every register, host, record and copy is invented, and
set in 2031. Every host is under `.example`. The tests make no model calls.

Written by an AI builder session (Claude) in step T5.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import tomllib
from pathlib import Path

import pytest

from fleetrecord import build as site
from fleetrecord import copied, counts, fetch, formats
from fleetrecord.schema import compare as schema_compare
from fleetrecord.validator import validate
from support import (
    GOOD,
    INCIDENT_COUNTS,
    INCIDENTS,
    LOG,
    OBSERVATORY,
    REPO_ROOT,
    V4,
    WATCH,
    change,
    copy_good,
    copy_registers,
    refused,
    write,
)
from test_fetch import (
    ALLOWS,
    CSV_ADDRESS,
    CSV_ANSWERS,
    CSV_ROBOTS,
    JSON_ADDRESS,
    JSON_ROBOTS,
    fetch_once,
    incidents_csv,
    log_lines,
    snapshot,
)
from test_spec import POSITIONS, backticked, examples, position_body, tables
from test_spec import content_hash as spec_content_hash

# The day of the spec's first count file, and the names of the two files a
# fetch of the first register writes on it.
START = "2031-05-02T06:09:57"
COPIED_FILE = "data/counts/example-incidents/2031-05-02.copied.toml"
OBSERVATORY_COPIED = "data/counts/example-observatory/2031-05-02.copied.toml"

CREDIT = tomllib.loads((GOOD / INCIDENTS).read_text(encoding="utf-8"))["credit"]

# The `copied` table that the tests give the first register. It names a
# column for each of the six things "Timeline point 4" lists.
INCIDENTS_TABLE = (
    "\n[copied]\n"
    'identifier = "id"\n'
    'dates = ["reported", "updated"]\n'
    'precision = "precision"\n'
    'kind = "kind"\n'
    'sources = ["links"]\n'
    'ai = "ai"\n'
)

# The second register's: it has no column for a kind.
OBSERVATORY_TABLE = (
    "\n[copied]\n"
    'identifier = "ref"\n'
    'dates = ["confirmed_on"]\n'
    'precision = "precision"\n'
    'sources = ["links"]\n'
    'ai = "ai_part"\n'
)

# Marks put in the columns that are never copied. No file may hold one.
TITLE_MARK = "MARK-OF-A-TITLE"
SUMMARY_MARK = "MARK-OF-A-SUMMARY"


def give_table(root: Path, name: str, table: str) -> None:
    """Add a `copied` table at the end of a register's file."""
    path = root / name
    path.write_text(path.read_text(encoding="utf-8") + table, encoding="utf-8", newline="\n")


def incidents_with_fields(*rows: str) -> bytes:
    """An invented CSV copy of the first register, with a column for each
    thing "Timeline point 4" lists, and a title and a summary besides."""
    header = "id,reported,updated,precision,kind,links,ai,tags,title,summary"
    if not rows:
        rows = (
            f"EX-0001,2031-04-03,2031-04-05,day,intrusion,https://news.example/2031/04/one,yes,"
            f"AI agent,{TITLE_MARK} one,{SUMMARY_MARK} one",
            f"EX-0002,2031-04-17,,month,outage,https://news.example/2031/04/two,no,other,"
            f"{TITLE_MARK} two,{SUMMARY_MARK} two",
            f"EX-0003,2031-05-01,2031-05-01,day,fraud,,unknown,other,{TITLE_MARK} three,"
            f"{SUMMARY_MARK} three",
        )
    return ("\n".join([header, *rows]) + "\n").encode("utf-8")


def observatory_with_fields(*items: dict) -> bytes:
    """An invented JSON copy of the second register, with a headline and a
    summary besides the fields its `copied` table names."""
    if not items:
        items = (
            {
                "ref": "OB-1",
                "confirmed_on": "2031-04-02",
                "category": "agent-led",
                "precision": "day",
                "links": ["https://alerts.example/2031/1", "https://alerts.example/2031/1b"],
                "ai_part": "agent-led",
                "headline": f"{TITLE_MARK} one",
                "summary": f"{SUMMARY_MARK} one",
            },
            {
                "ref": "OB-2",
                "confirmed_on": "2031-04-09",
                "category": "other",
                "links": [],
                "ai_part": None,
                "headline": f"{TITLE_MARK} two",
                "summary": f"{SUMMARY_MARK} two",
            },
        )
    return json.dumps(list(items)).encode("utf-8")


def csv_answers(copy: bytes) -> dict:
    return {CSV_ROBOTS: (200, ALLOWS), CSV_ADDRESS: (200, copy)}


def json_answers(copy: bytes) -> dict:
    return {JSON_ROBOTS: (200, ALLOWS), JSON_ADDRESS: (200, copy)}


def with_table(folder: Path) -> Path:
    """The record file and the two registers used for data, the first with
    its `copied` table, and nothing else."""
    root = copy_registers(folder)
    give_table(root, INCIDENTS, INCIDENTS_TABLE)
    return root


def written_files(root: Path) -> list[str]:
    """The files of copied fields under a root."""
    return sorted(
        path.relative_to(root).as_posix() for path in root.rglob(f"*{formats.COPIED_SUFFIX}")
    )


# A register without the table: what it was before step T5


def test_a_register_without_a_copied_table_writes_the_bytes_it_wrote_before_step_t5(
    tmp_path: Path,
) -> None:
    # The texts are those that the fetch of `main` at 5d88123, before step T5,
    # wrote for this fetch from this stand-in. Step T5's report shows the
    # command that compared them. Only the two hashes are worked out here.
    root = copy_registers(tmp_path)
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS, START)
    assert outcome == fetch.Outcome(
        0, ["fetch: wrote `counts/example-incidents/2031-05-02.toml` and line 1 of the fetch log"]
    )
    copy_sha256 = hashlib.sha256(incidents_csv()).hexdigest()
    counts_text = (root / INCIDENT_COUNTS).read_text(encoding="utf-8")
    assert counts_text == (
        "# Written by the fetch command, and never by hand. CK-47 refuses this file if its "
        "content is changed.\n"
        'register = "example-incidents"\n'
        "fetched = 2031-05-02\n"
        'bucket = "month"\n'
        'complete_through = "2031-04"\n'
        "copy_bytes = 2196\n"
        f'copy_sha256 = "{copy_sha256}"\n'
        "\n"
        "[series.all]\n"
        '"2031-01" = 14\n"2031-02" = 9\n"2031-03" = 17\n"2031-04" = 12\n"2031-05" = 1\n'
        "\n"
        "[series.ai-agent]\n"
        '"2031-01" = 0\n"2031-02" = 2\n"2031-03" = 1\n"2031-04" = 3\n"2031-05" = 0\n'
    )
    counts_sha256 = spec_content_hash(tomllib.loads(counts_text))
    assert (root / LOG).read_text(encoding="utf-8") == (
        "# Written by the fetch command, one line for each fetch, and never by hand.\n"
        "[[fetch]]\n"
        "n = 1\n"
        'register = "example-incidents"\n'
        "at = 2031-05-02T06:09:59Z\n"
        "robots_at = 2031-05-02T06:09:58Z\n"
        'robots_hosts = ["register.example"]\n'
        "robots_unread = []\n"
        "robots_absent = []\n"
        "robots_allows = true\n"
        f'addresses = ["{CSV_ADDRESS}"]\n'
        "copy_bytes = 2196\n"
        f'copy_sha256 = "{copy_sha256}"\n'
        'counts_file = "counts/example-incidents/2031-05-02.toml"\n'
        f'counts_sha256 = "{counts_sha256}"\n'
    )
    assert written_files(root) == []


def test_a_register_without_the_table_writes_no_file_of_copied_fields_whatever_its_copy_holds(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    outcome, _ = fetch_once(root, "example-incidents", csv_answers(incidents_with_fields()), START)
    assert outcome.code == 0, outcome.lines
    assert written_files(root) == []
    for name, content in snapshot(tmp_path).items():
        assert b"EX-0001" not in content and TITLE_MARK.encode() not in content, name


# A register with the table


def test_a_csv_register_with_a_copied_table_writes_its_fields_beside_the_count_file(
    tmp_path: Path,
) -> None:
    copy = incidents_with_fields()
    root = with_table(tmp_path / "with")
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, "example-incidents", csv_answers(copy), START)
    assert outcome == fetch.Outcome(
        0,
        [
            "fetch: wrote `counts/example-incidents/2031-05-02.toml`, "
            "`counts/example-incidents/2031-05-02.copied.toml` and line 1 of the fetch log"
        ],
    )
    # It asked for the robots file and the one address, each once, as before.
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    after = snapshot(root)
    assert set(after) - set(before) == {LOG, INCIDENT_COUNTS, COPIED_FILE}
    assert after[COPIED_FILE].decode("utf-8") == (
        "# Written by the fetch command, and never by hand. It holds only the fields of each "
        "record that the register's `copied` table names.\n"
        'register = "example-incidents"\n'
        "fetched = 2031-05-02\n"
        f"copy_bytes = {len(copy)}\n"
        f'copy_sha256 = "{hashlib.sha256(copy).hexdigest()}"\n'
        f'credit = "{CREDIT}"\n'
        "change_note = \"Copied by this study from the register's data. Only the fields named here "
        'are kept from each record."\n'
        "\n"
        "[copied]\n"
        'identifier = "id"\n'
        'dates = ["reported", "updated"]\n'
        'precision = "precision"\n'
        'kind = "kind"\n'
        'sources = ["links"]\n'
        'ai = "ai"\n'
        "\n"
        "[[record]]\n"
        'id = "EX-0001"\n'
        'reported = "2031-04-03"\n'
        'updated = "2031-04-05"\n'
        'precision = "day"\n'
        'kind = "intrusion"\n'
        'links = "https://news.example/2031/04/one"\n'
        'ai = "yes"\n'
        "\n"
        "[[record]]\n"
        'id = "EX-0002"\n'
        'reported = "2031-04-17"\n'
        'updated = ""\n'
        'precision = "month"\n'
        'kind = "outage"\n'
        'links = "https://news.example/2031/04/two"\n'
        'ai = "no"\n'
        "\n"
        "[[record]]\n"
        'id = "EX-0003"\n'
        'reported = "2031-05-01"\n'
        'updated = "2031-05-01"\n'
        'precision = "day"\n'
        'kind = "fraud"\n'
        'links = ""\n'
        'ai = "unknown"\n'
    )
    assert validate(root).refusals == []
    # The count file and the line of the log are those that the same fetch
    # writes for the register without the table.
    plain = copy_registers(tmp_path / "without")
    assert fetch_once(plain, "example-incidents", csv_answers(copy), START)[0].code == 0
    without = snapshot(plain)
    assert (after[INCIDENT_COUNTS], after[LOG]) == (without[INCIDENT_COUNTS], without[LOG])


def test_a_json_register_keeps_lists_of_strings_and_leaves_out_null_and_absent_values(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    give_table(root, OBSERVATORY, OBSERVATORY_TABLE)
    outcome, _ = fetch_once(root, "example-observatory", json_answers(observatory_with_fields()), START)
    assert outcome.code == 0, outcome.lines
    assert written_files(root) == [OBSERVATORY_COPIED]
    kept = tomllib.loads((root / OBSERVATORY_COPIED).read_text(encoding="utf-8"))
    assert kept["copied"] == {
        "identifier": "ref",
        "dates": ["confirmed_on"],
        "precision": "precision",
        "sources": ["links"],
        "ai": "ai_part",
    }
    # The second item gives no precision and `null` for its AI field, so its
    # record has neither. Its empty list of links is kept as it is.
    assert kept["record"] == [
        {
            "ref": "OB-1",
            "confirmed_on": "2031-04-02",
            "precision": "day",
            "links": ["https://alerts.example/2031/1", "https://alerts.example/2031/1b"],
            "ai_part": "agent-led",
        },
        {"ref": "OB-2", "confirmed_on": "2031-04-09", "links": []},
    ]
    assert validate(root).refusals == []


@pytest.mark.parametrize("form", ["csv", "json"])
def test_no_title_or_summary_and_no_column_the_table_does_not_name_ever_reaches_the_file(
    tmp_path: Path, form: str
) -> None:
    root = copy_registers(tmp_path)
    if form == "csv":
        give_table(root, INCIDENTS, INCIDENTS_TABLE)
        key, answers, name = "example-incidents", csv_answers(incidents_with_fields()), COPIED_FILE
    else:
        give_table(root, OBSERVATORY, OBSERVATORY_TABLE)
        key, answers = "example-observatory", json_answers(observatory_with_fields())
        name = OBSERVATORY_COPIED
    outcome, _ = fetch_once(root, key, answers, START)
    assert outcome.code == 0, outcome.lines
    # No file anywhere holds a title or a summary, or the name of a column
    # the table does not name.
    for path, content in snapshot(tmp_path).items():
        assert TITLE_MARK.encode() not in content, path
        assert SUMMARY_MARK.encode() not in content, path
    kept = tomllib.loads((root / name).read_text(encoding="utf-8"))
    named = set(copied.columns(kept["copied"]))
    assert all(set(record) <= named for record in kept["record"])
    unnamed = {"title", "summary", "headline", "tags", "category"}
    assert not unnamed & {column for record in kept["record"] for column in record}
    # The command printed nothing from the copy.
    assert "EX-0001" not in "\n".join(outcome.lines) and "OB-1" not in "\n".join(outcome.lines)


def test_every_item_of_the_copy_is_kept_in_the_copys_order(tmp_path: Path) -> None:
    rows = [f"EX-{number:04d},2031-04-{number:02d},,day,kind,,no,other,t,s" for number in (9, 3, 7)]
    root = with_table(tmp_path)
    outcome, _ = fetch_once(root, "example-incidents", csv_answers(incidents_with_fields(*rows)), START)
    assert outcome.code == 0, outcome.lines
    kept = tomllib.loads((root / COPIED_FILE).read_text(encoding="utf-8"))
    assert [record["id"] for record in kept["record"]] == ["EX-0009", "EX-0003", "EX-0007"]


def test_a_copy_with_no_item_gives_a_file_with_no_record(tmp_path: Path) -> None:
    root = with_table(tmp_path)
    header_only = incidents_with_fields("").rstrip(b"\n") + b"\n"
    outcome, _ = fetch_once(root, "example-incidents", csv_answers(header_only), START)
    assert outcome.code == 0, outcome.lines
    text = (root / COPIED_FILE).read_text(encoding="utf-8")
    assert "\nrecord = []\n" in text and "[[record]]" not in text
    assert tomllib.loads(text)["record"] == []
    assert validate(root).refusals == []


def test_a_later_fetch_on_the_same_day_writes_its_fields_under_the_name_of_its_count_file(
    tmp_path: Path,
) -> None:
    root = with_table(tmp_path)
    answers = csv_answers(incidents_with_fields())
    assert fetch_once(root, "example-incidents", answers, START)[0].code == 0
    outcome, _ = fetch_once(root, "example-incidents", answers, "2031-05-02T09:00:00")
    assert outcome.lines == [
        "fetch: wrote `counts/example-incidents/2031-05-02-2.toml`, "
        "`counts/example-incidents/2031-05-02-2.copied.toml` and line 2 of the fetch log"
    ]
    assert written_files(root) == [
        "data/counts/example-incidents/2031-05-02-2.copied.toml",
        COPIED_FILE,
    ]
    assert validate(root).refusals == []


# Both files or neither


def assert_only_the_log_was_added(before: dict, root: Path) -> None:
    """The fetch wrote one line of the log, which names no count file, and
    nothing else."""
    after = snapshot(root)
    assert set(after) - set(before) == {LOG}
    assert {name for name in before if before[name] != after[name]} == set()
    (line,) = log_lines(root)
    assert "counts_file" not in line and line["addresses"] == [CSV_ADDRESS]


@pytest.mark.parametrize(
    "item",
    [
        {"ref": 7},
        {"ref": {"inner": "OB-1"}},
        {"links": [{"url": "https://alerts.example/2031/1"}]},
        {"ai_part": True},
    ],
    ids=["number", "table", "list-of-tables", "flag"],
)
def test_a_value_that_is_not_a_string_or_a_list_of_strings_copies_and_counts_nothing(
    tmp_path: Path, item: dict
) -> None:
    root = copy_registers(tmp_path)
    give_table(root, OBSERVATORY, OBSERVATORY_TABLE)
    before = snapshot(root)
    good = {"ref": "OB-1", "confirmed_on": "2031-04-02", "category": "agent-led"}
    copy = observatory_with_fields(good, {**good, "ref": "OB-2", **item})
    outcome, _ = fetch_once(root, "example-observatory", json_answers(copy), START)
    field = next(iter(item))
    assert outcome == fetch.Outcome(
        1,
        [
            "fetch: failed: the register's fields could not be copied: item 2 of the copy holds "
            f'a value in the field "{field}" that the command does not keep: it keeps a string or '
            "a list of strings",
            "fetch: no count file was written. Line 1 of the fetch log records the try.",
        ],
    )
    after = snapshot(root)
    assert set(after) - set(before) == {LOG}
    (line,) = log_lines(root)
    assert "counts_file" not in line


def test_a_csv_copy_without_a_column_the_table_names_copies_and_counts_nothing(
    tmp_path: Path,
) -> None:
    root = with_table(tmp_path)
    before = snapshot(root)
    copy = b"id,reported,updated,precision,kind,ai,tags\nEX-0001,2031-04-03,,day,k,no,other\n"
    outcome, _ = fetch_once(root, "example-incidents", csv_answers(copy), START)
    assert outcome == fetch.Outcome(
        1,
        [
            'fetch: failed: the register\'s fields could not be copied: the copy has no field '
            'named "links"',
            "fetch: no count file was written. Line 1 of the fetch log records the try.",
        ],
    )
    assert_only_the_log_was_added(before, root)


# Each value is put together here, so that this file holds none of them.
LONG_RUN = "EX" + "A1" * 16
REFUSED_RECORDS = {
    "ip-address": (V4, "CK-07", "record[1].id", "holds an IPv4 address"),
    "long-run": (
        LONG_RUN,
        "CK-10",
        "record[1].id",
        "holds an unbroken run of 32 or more characters that holds a letter and a digit",
    ),
    "address-outside-sources": (
        "https" + "://news.example/2031/04/kinds",
        "CK-11",
        "record[1].kind",
        "holds a web address with a scheme and a path, outside an address field",
    ),
}


@pytest.mark.parametrize("case", sorted(REFUSED_RECORDS))
def test_a_record_that_the_validator_would_refuse_is_never_written(
    tmp_path: Path, case: str
) -> None:
    value, check, field, message = REFUSED_RECORDS[case]
    if check == "CK-11":
        row = f"EX-0001,2031-04-03,,day,{value},,no,other,t,s"
    else:
        row = f"{value},2031-04-03,,day,intrusion,,no,other,t,s"
    root = with_table(tmp_path)
    before = snapshot(root)
    outcome, _ = fetch_once(root, "example-incidents", csv_answers(incidents_with_fields(row)), START)
    assert outcome == fetch.Outcome(
        1,
        [
            "fetch: failed: the validator refuses the register's fields as copied",
            f"{check} {COPIED_FILE} {field}: {message}",
            "fetch: no count file was written. Line 1 of the fetch log records the try.",
        ],
    )
    assert value not in "\n".join(outcome.lines)
    assert_only_the_log_was_added(before, root)


def test_an_address_in_a_column_the_table_names_under_sources_is_kept(tmp_path: Path) -> None:
    # The run rule of CK-10 is lifted there, as in any address field.
    address = "https" + "://news.example/" + "a1" * 20
    row = f"EX-0001,2031-04-03,,day,intrusion,{address},no,other,t,s"
    root = with_table(tmp_path)
    outcome, _ = fetch_once(root, "example-incidents", csv_answers(incidents_with_fields(row)), START)
    assert outcome.code == 0, outcome.lines
    assert tomllib.loads((root / COPIED_FILE).read_text(encoding="utf-8"))["record"][0][
        "links"
    ] == address


# A register that is not used for data, or whose licence is not open


NOT_FOR_DATA = {
    "linked-only": [('use = "data"', 'use = "linked_only"')],
    "left-out": [('use = "data"', 'use = "left_out"\nleft_out_on = 2031-05-01')],
    "licence-not-open": [("open_licence = true", "open_licence = false")],
}


@pytest.mark.parametrize("case", sorted(NOT_FOR_DATA))
def test_a_register_not_used_for_data_or_without_an_open_licence_gets_no_file(
    tmp_path: Path, case: str
) -> None:
    root = with_table(tmp_path)
    for old, new in NOT_FOR_DATA[case]:
        change(root, INCIDENTS, old, new)
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, "example-incidents", csv_answers(incidents_with_fields()), START)
    assert outcome.code == 1 and outcome.lines[0].startswith("fetch: refused: ")
    # Nothing was asked for, and nothing was written: no count file, no file
    # of copied fields, and no line of the log.
    assert stand_in.addresses == []
    assert snapshot(root) == before
    assert written_files(root) == []
    # The validator refuses the register's file, by TL-08 for its `use` and
    # by CK-39 for its licence.
    expected = "CK-39" if case == "licence-not-open" else "TL-08"
    assert {refusal.check for refusal in validate(root).refusals} == {expected}


# The file's format, in the validator


def copied_content(
    register: str = "example-incidents", fetched: datetime.date = datetime.date(2031, 5, 2)
) -> dict:
    """The content of a good file of copied fields beside the good fixture's
    first count file."""
    counted = tomllib.loads((GOOD / INCIDENT_COUNTS).read_text(encoding="utf-8"))
    return {
        "register": register,
        "fetched": fetched,
        "copy_bytes": counted["copy_bytes"],
        "copy_sha256": counted["copy_sha256"],
        "credit": CREDIT,
        "change_note": copied.CHANGE_NOTE,
        "copied": {"identifier": "id", "dates": ["reported"], "kind": "kind", "sources": ["links"]},
        "record": [
            {
                "id": "EX-0001",
                "reported": "2031-04-03",
                "kind": "intrusion",
                "links": "https://news.example/2031/04/one",
            },
            {"id": "EX-0002", "reported": "2031-04-17", "kind": "outage", "links": ""},
        ],
    }


def with_copied_file(folder: Path, name: str = COPIED_FILE, **changes: object) -> Path:
    root = copy_good(folder)
    content = {**copied_content(), **changes}
    write(root, name, copied.written(content))
    return root


def test_a_good_file_of_copied_fields_passes_beside_the_good_fixture(tmp_path: Path) -> None:
    root = with_copied_file(tmp_path)
    assert validate(root).refusals == []
    assert formats.format_of(COPIED_FILE) is formats.COPIED
    assert formats.format_of(INCIDENT_COUNTS) is formats.COUNTS


def test_a_file_of_copied_fields_changes_no_page_of_the_build(tmp_path: Path) -> None:
    root = with_copied_file(tmp_path / "root")
    for folder, source in (("plain", GOOD), ("with", root)):
        outcome = site.build(source, tmp_path / folder, preview=True)
        assert outcome.code == 0, outcome.lines

    def files_of(folder: Path) -> dict[str, bytes]:
        return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}

    assert files_of(tmp_path / "plain") == files_of(tmp_path / "with")


SHAPE_CASES = {
    "name-not-its-date": (
        {"fetched": datetime.date(2031, 5, 3)},
        {("CK-27", COPIED_FILE, "fetched")},
    ),
    "a-number-in-a-record": (
        {"record": [{"id": "EX-0001", "reported": "2031-04-03"}, {"id": 2}]},
        {("CK-27", COPIED_FILE, "record[2].id")},
    ),
    "a-record-that-is-not-a-table": (
        {"record": [{"id": "EX-0001", "reported": "2031-04-03"}, "EX-0002"]},
        {("CK-27", COPIED_FILE, "record[2]")},
    ),
    "no-dates-column": (
        {"copied": {"identifier": "id", "dates": []}, "record": [{"id": "EX-0001"}]},
        {("CK-27", COPIED_FILE, "copied.dates")},
    ),
    "no-identifier-column": (
        {"copied": {"dates": ["reported"]}, "record": [{"reported": "2031-04-03"}]},
        {("CK-27", COPIED_FILE, "copied.identifier")},
    ),
    "empty-change-note": ({"change_note": " "}, {("CK-27", COPIED_FILE, "change_note")}),
    "a-field-not-named": (
        {"record": [{"id": "EX-0001", "reported": "2031-04-03", "title": "t"}]},
        {("TL-08", COPIED_FILE, "record[1].title")},
    ),
    "a-key-not-listed": (
        {
            "copied": {"identifier": "id", "dates": ["reported"], "summary": "summary"},
            "record": [{"id": "EX-0001", "reported": "2031-04-03"}],
        },
        {("TL-08", COPIED_FILE, "copied.summary")},
    ),
}


@pytest.mark.parametrize("case", sorted(SHAPE_CASES))
def test_a_file_of_copied_fields_of_the_wrong_shape_is_refused_once(
    tmp_path: Path, case: str
) -> None:
    changes, expected = SHAPE_CASES[case]
    root = copy_good(tmp_path)
    content = {**copied_content(), **changes}
    # Some of these cannot be written by the command, which reads its own
    # text back. They are written here as a person might write them.
    lines = [
        f'register = "{content["register"]}"',
        f"fetched = {content['fetched'].isoformat()}",
        f"copy_bytes = {content['copy_bytes']}",
        f'copy_sha256 = "{content["copy_sha256"]}"',
        f"credit = {json.dumps(content['credit'])}",
        f"change_note = {json.dumps(content['change_note'])}",
        f"copied = {toml_inline(content['copied'])}",
        f"record = [{', '.join(toml_inline(record) for record in content['record'])}]",
    ]
    write(root, COPIED_FILE, "\n".join(lines) + "\n")
    assert tomllib.loads((root / COPIED_FILE).read_text(encoding="utf-8")) == content
    assert refused(validate(root)) == expected


def toml_inline(value: object) -> str:
    """A value as TOML writes it on one line. Only strings, numbers, lists
    and tables are needed here."""
    if isinstance(value, dict):
        return "{" + ", ".join(f"{json.dumps(k)} = {toml_inline(v)}" for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(toml_inline(item) for item in value) + "]"
    return json.dumps(value)


def test_a_column_named_by_a_key_that_is_refused_is_not_refused_again_in_the_records(
    tmp_path: Path,
) -> None:
    table = {"identifier": "id", "dates": ["reported"], "title": "title"}
    records = [{"id": "EX-0001", "reported": "2031-04-03", "title": "t"}]
    root = with_copied_file(tmp_path, copied=table, record=records)
    assert refused(validate(root)) == {("TL-08", COPIED_FILE, "copied.title")}


def test_the_folder_and_the_register_of_a_file_of_copied_fields_are_one(tmp_path: Path) -> None:
    root = with_copied_file(tmp_path, name=OBSERVATORY_COPIED)
    assert refused(validate(root)) == {("CK-27", OBSERVATORY_COPIED, "register")}
    root = with_copied_file(
        tmp_path / "nowhere", name="data/counts/example-nowhere/2031-05-02.copied.toml",
        register="example-nowhere",
    )
    assert refused(validate(root)) == {
        ("CK-28", "data/counts/example-nowhere/2031-05-02.copied.toml", "register")
    }


def test_a_file_of_copied_fields_of_a_register_left_out_is_refused(tmp_path: Path) -> None:
    name = "data/counts/example-watch/2031-05-02.copied.toml"
    root = with_copied_file(tmp_path, name=name, register="example-watch")
    assert refused(validate(root)) == {("TL-08", name, "register")}


def test_a_copied_table_on_a_register_not_used_for_data_is_refused_once(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    give_table(root, WATCH, '\n[copied]\nidentifier = "id"\ndates = ["reported"]\n')
    assert refused(validate(root)) == {("TL-08", WATCH, "copied")}


def test_a_copied_table_of_a_register_used_for_data_passes_and_is_held_to_its_keys(
    tmp_path: Path,
) -> None:
    root = copy_good(tmp_path)
    give_table(root, INCIDENTS, INCIDENTS_TABLE)
    give_table(root, OBSERVATORY, OBSERVATORY_TABLE)
    assert validate(root).refusals == []
    change(root, INCIDENTS, 'ai = "ai"\n', 'ai = "ai"\ntitle = "title"\nsummary = "summary"\n')
    assert refused(validate(root)) == {
        ("TL-08", INCIDENTS, "copied.title"),
        ("TL-08", INCIDENTS, "copied.summary"),
    }


@pytest.mark.parametrize(
    "where",
    ["sources", "kind"],
)
def test_an_ip_address_is_refused_in_every_column_and_an_address_only_under_sources(
    tmp_path: Path, where: str
) -> None:
    records = [
        {"id": "EX-0001", "reported": "2031-04-03", "kind": "intrusion", "links": ""},
    ]
    address = "https" + "://news.example/2031/04/one"
    if where == "sources":
        records[0]["links"] = address
        root = with_copied_file(tmp_path, record=records)
        assert validate(root).refusals == []
        records[0]["links"] = "https" + "://" + V4 + "/one"
        root = with_copied_file(tmp_path / "ip", record=records)
        assert refused(validate(root)) == {("CK-07", COPIED_FILE, "record[1].links")}
    else:
        records[0]["kind"] = address
        root = with_copied_file(tmp_path, record=records)
        assert refused(validate(root)) == {("CK-11", COPIED_FILE, "record[1].kind")}


# The spec's words on the file


def test_the_spec_gives_the_files_format_and_an_invented_example_that_passes_it() -> None:
    body = position_body(POSITIONS["fetching and counts"])
    # The third table of the section, after the count file's and the fetch
    # log's, is the file's.
    header, rows = tables(body)[2]
    assert header == ["Field", "Meaning"]
    named = [field for row in rows for field in backticked(row[0])]
    assert named == list(formats.COPIED.table.fields)
    assert "Step T5's reading of 2026-12-07." in body
    (example,) = [one for one in examples() if "record" in one and "copied" in one]
    shape = schema_compare(formats.COPIED.table, example)
    assert shape.problems == []
    assert example["change_note"] == copied.CHANGE_NOTE
    assert set(example["copied"]) <= set(copied.KEYS)
    named_columns = set(copied.columns(example["copied"]))
    assert all(set(record) <= named_columns for record in example["record"])
    # Its credit is the spec's invented register's, and its date and copy
    # are those of the spec's invented count file.
    count = next(
        one for one in examples() if one.get("bucket") and one["register"] == example["register"]
    )
    assert (example["fetched"], example["copy_bytes"], example["copy_sha256"]) == (
        count["fetched"],
        count["copy_bytes"],
        count["copy_sha256"],
    )
    register = next(one for one in examples() if one.get("key") == example["register"])
    assert example["credit"] == register["credit"]
    # The spec's register's file has no `copied` table, as no real one has yet.
    assert "copied" not in register
    for path in (REPO_ROOT / "data" / "registers").glob("*.toml"):
        assert "copied" not in tomllib.loads(path.read_text(encoding="utf-8")), path.name
    assert not list((REPO_ROOT / "data").rglob(f"*{formats.COPIED_SUFFIX}"))


def test_the_spec_gives_a_registers_copied_table_its_row() -> None:
    body = position_body(POSITIONS["registers"])
    rows = {
        backticked(row[0])[0]: row[1]
        for header, found in tables(body)
        if header == ["Field", "Meaning"]
        for row in found
    }
    words = rows["copied"]
    for key in copied.KEYS:
        assert f"`{key}`" in words, key
    assert "TL-08 refuses any other key" in words
    assert "The owner decides on it at the merge of step T5" in words
    assert list(formats.REGISTER.table.fields)[-1] == "copied"


# The module's own pieces


def test_the_columns_of_a_copied_table_are_named_once_in_the_order_of_its_keys() -> None:
    table = {"ai": "ai", "dates": ["a", "b"], "identifier": "id", "sources": ["b", "c"]}
    assert copied.columns(table) == ["id", "a", "b", "c", "ai"]
    assert copied.columns({**table, "title": "t"}) == ["id", "a", "b", "c", "ai"]
    assert copied.columns({**table, "title": "t"}, keys=None) == ["ai", "a", "b", "id", "c", "t"]
    assert copied.KEYS == ("identifier", "dates", "precision", "kind", "sources", "ai")


def test_the_file_is_named_for_the_count_file_beside_it() -> None:
    assert formats.copied_name("2031-05-02.toml") == "2031-05-02.copied.toml"
    assert formats.copied_name("2031-05-02-3.toml") == "2031-05-02-3.copied.toml"
    assert formats.copied_order("2031-05-02-3.copied.toml") == ("2031-05-02", 3)
    assert formats.copied_order("2031-05-02.toml") is None
    # A count file's order says nothing of a file of copied fields, so the
    # build and the fetch's naming of count files pass it by.
    assert formats.counts_order("2031-05-02.copied.toml") is None


def test_a_column_name_that_toml_does_not_take_bare_is_written_in_quotes() -> None:
    content = {
        **copied_content(),
        "copied": {"identifier": "Case ID", "dates": ["date.reported"]},
        "record": [{"Case ID": 'EX "1"', "date.reported": "2031-04-03"}],
    }
    text = copied.written(content)
    assert '\n"Case ID" = "EX \\"1\\""\n' in text and '\n"date.reported" = "2031-04-03"\n' in text
    assert tomllib.loads(text) == content


def test_a_csv_copy_reads_the_same_items_for_the_count_and_for_the_fields() -> None:
    copy = incidents_with_fields()
    series = [{"key": "all", "date_field": "reported", "where": []}]
    assert counts.read_items(copy, "csv", series) == counts.read_items(
        copy, "csv", series, also=["id", "links"]
    )
    with pytest.raises(counts.Uncountable, match='no field named "nowhere"'):
        counts.read_items(copy, "csv", series, also=["nowhere"])
