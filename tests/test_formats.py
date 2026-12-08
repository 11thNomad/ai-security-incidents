"""Check the formats of the record file and of a register's file, and the
checks that read them: CK-27, CK-28, CK-39 and CK-40.

Each test copies the record file and the two registers of the good fixture
into a temporary folder, breaks one thing in the copy, and looks at what the
validator refuses. One fault gives one refusal, from the one check that owns
it, unless the test says otherwise. The copy holds no count file and no fetch
log: step E3 added those to the fixture, and `tests/test_counts.py` checks
them.

Everything here is invented and is set in 2031. The tests run offline and make
no model calls.

Written by an AI builder session (Claude) in step E2. The correction after
step E4 added the tests of a register's `items_key`. The correction after
step E6 added the tests of a register's `note`.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from fleetrecord import detect, formats
from fleetrecord.checks import CHECKS, LISTED_BY
from fleetrecord.schema import Field, ListOf, Named, Table, Text, Whole
from fleetrecord.validator import validate
from support import (
    ADDRESS,
    FAKE_VALUE,
    GOOD,
    INCIDENTS,
    OBSERVATORY,
    RECORD,
    V4,
    change,
    checks_refusing,
    copy_registers,
    refused,
    write,
)
from test_spec import register_examples

# One more reading of the terms, to put before the first series of the first
# register. As it stands it breaks nothing.
EXTRA_READING = {
    "key": '"rd3"',
    "of": '"terms"',
    "by": '"ai-compiler"',
    "on": "2031-04-21",
    "how": '"extracts"',
    "covered": '"the passage on automated access, a second time"',
}
FIRST_SERIES = '\n[[series]]\nkey = "all"\n'

# A third invented register, which states no licence. It is linked and not copied.
LINKED_ONLY = "data/registers/example-catalogue.toml"
LINKED_ONLY_TEXT = """\
# Invented example. A third made-up register. It states no licence, so it is linked and not copied.
key = "example-catalogue"
kind = "register"
name = "Example Catalogue"
publisher = "Example Society"
url = "https://catalogue.example/"
records = "Incidents that members of the Example Society describe, one page for each."
use = "linked_only"
licence = "none stated"
licence_url = "none"
open_licence = false
terms_url = "none"
credit = ""
readings = []
"""


def add_reading(root: Path, **changed: str | None) -> None:
    """Add the extra reading to the first register, with some lines changed or left out."""
    lines = {**EXTRA_READING, **changed}
    block = "\n[[readings]]\n" + "".join(
        f"{name} = {value}\n" for name, value in lines.items() if value is not None
    )
    change(root, INCIDENTS, FIRST_SERIES, block + FIRST_SERIES)


# The good fixture


def test_the_good_fixture_passes_every_check() -> None:
    result = validate(GOOD)
    assert result.refusals == []
    # The record file, two registers, two count files and the fetch log. Step
    # E6 added a third register, two charts, a comparison and four page texts.
    # Step E7 added the list of updates and the email's fixed words. Step T3
    # added ten events and a wave. Step T5 added a second wave.
    assert result.files == 6 + 8 + 2 + 12
    # It passes the checks that hold only for a release as well.
    assert validate(GOOD, release=True).refusals == []


def test_the_good_fixture_holds_the_two_invented_registers_of_the_spec() -> None:
    spec_registers = register_examples()
    assert sorted(spec_registers) == ["example-incidents", "example-observatory"]
    for key, register in spec_registers.items():
        path = GOOD / "data" / "registers" / f"{key}.toml"
        assert tomllib.loads(path.read_text(encoding="utf-8")) == register, key


def test_each_file_has_the_format_its_place_gives_it() -> None:
    assert formats.format_of(RECORD) is formats.RECORD
    assert formats.format_of(INCIDENTS) is formats.REGISTER
    # The two formats of step E3.
    assert formats.format_of("data/fetches.toml") is formats.FETCH_LOG
    assert formats.format_of("data/counts/example-incidents/2031-05-02.toml") is formats.COUNTS
    # The three formats of step E6. Every file directly under `pages/` is a
    # fixed page text, whatever its name, as "Fixed page texts" says.
    assert formats.format_of("data/charts/example-incidents-by-month.toml") is formats.CHART
    assert formats.format_of("data/comparisons/incidents-tied-to-ai-agents.toml") is formats.COMPARISON
    for path in ("pages/about.toml", "pages/notices.toml", "pages/record.toml", "pages/fetches.toml"):
        assert formats.format_of(path) is formats.PAGE, path
    # The format of step E7: the list of updates, at its one place.
    assert formats.format_of("data/updates.toml") is formats.UPDATES
    assert formats.format_of("pages/email.toml") is formats.PAGE
    for path in (
        "data/registers/inner/example.toml",
        "data/registers/inner.toml/example.toml",
        "data/registers/example.txt",
        "data/registers.toml",
        "data/record.toml.toml",
        "pages/inner/record.toml",
        "data/fleets/F-000.toml",
        "data/counts/2031-05-02.toml",
        "data/counts/example-incidents/inner/2031-05-02.toml",
        "data/counts/example-incidents/2031-05-02.txt",
        "data/counts.toml",
        "data/fetches.toml.toml",
        "data/inner/fetches.toml",
        "pages/about.txt",
        "data/charts/inner/example.toml",
        "data/charts.toml",
        "data/comparisons/example.txt",
        "data/updates.toml.toml",
        "data/inner/updates.toml",
        "data/changelog.toml",
    ):
        assert formats.format_of(path) is None, path


def owners(value: object) -> set[str]:
    """Every check a format names as the owner of a field."""
    if isinstance(value, Field):
        return {value.owner} | owners(value.value)
    if isinstance(value, (ListOf, Named)):
        return owners(value.item)
    if isinstance(value, Table):
        return set().union(*(owners(inner) for inner in value.fields.values()))
    return {value.owner} if isinstance(value, Whole) else set()


def kinds_pointed_to(value: object) -> set[str]:
    """Every kind of thing a format has a field point to."""
    if isinstance(value, Field):
        return kinds_pointed_to(value.value)
    if isinstance(value, ListOf):
        return kinds_pointed_to(value.item)
    if isinstance(value, Named):
        own = {value.refers_to} if value.refers_to else set()
        return own | kinds_pointed_to(value.item)
    if isinstance(value, Table):
        return set().union(*(kinds_pointed_to(inner) for inner in value.fields.values()))
    return {value.refers_to} if isinstance(value, Text) and value.refers_to else set()


def test_every_check_a_format_names_is_built() -> None:
    built = {check.id for check in CHECKS}
    for file_format in formats.FORMATS:
        named = owners(file_format.table)
        assert named and named <= built, file_format.name


def test_the_cross_reference_check_knows_every_kind_of_thing_a_format_points_to() -> None:
    pointed_to = set().union(*(kinds_pointed_to(f.table) for f in formats.FORMATS))
    # A reading points to a reader. A count file points to its register's series.
    # Since step E6, a chart and a comparison point to a register. Since step
    # T3, an event's items point to a source, a reading, a party, a response
    # and an event.
    assert pointed_to == set(LISTED_BY) == {
        "reader",
        "series",
        "register",
        "source",
        "reading",
        "party",
        "response",
        "event",
    }


# CK-27: the schema. Each case: what is broken, the file, the text to replace,
# the text to put there, and the field the one refusal names.

SCHEMA_FAULTS = [
    (
        "an unknown field at the top of a register's file",
        INCIDENTS,
        'format = "csv"\n',
        'format = "csv"\nnotes = "An invented note."\n',
        "notes",
    ),
    (
        "an unknown field in a reading",
        INCIDENTS,
        'covered = "the whole licence text"\n',
        'covered = "the whole licence text"\nchecked = true\n',
        "readings[1].checked",
    ),
    (
        "an unknown field in a condition of a series",
        INCIDENTS,
        'equals = "AI agent" }',
        'equals = "AI agent", note = "invented" }',
        "series[2].where[1].note",
    ),
    (
        "an unknown field in the record file",
        RECORD,
        'name = "Example Study"\n',
        'name = "Example Study"\nmotto = "Invented."\n',
        "motto",
    ),
    (
        "an unknown field in a table of the record file",
        RECORD,
        'maker = "Example AI Company"\n',
        'maker = "Example AI Company"\nversion = "9"\n',
        "compiled_with.version",
    ),
    ("a register's file without its key", INCIDENTS, 'key = "example-incidents"\n', "", "key"),
    ("a register's file without its kind", INCIDENTS, 'kind = "register"\n', "", "kind"),
    (
        "a register's file that does not say what it lists",
        INCIDENTS,
        'records = "Security incidents reported to the Example Institute, one row for each '
        'incident."\n',
        "",
        "records",
    ),
    (
        "a register's file that does not say whether its licence is open",
        INCIDENTS,
        "open_licence = true\n",
        "",
        "open_licence",
    ),
    (
        "a register used for data that does not say whether fetching is allowed",
        INCIDENTS,
        "fetch_allowed = true\n",
        "",
        "fetch_allowed",
    ),
    (
        "a register used for data with no addresses to fetch",
        INCIDENTS,
        'data_urls = ["https://register.example/data/incidents.csv"]\n',
        "",
        "data_urls",
    ),
    ("a register used for data with no format", INCIDENTS, 'format = "csv"\n', "", "format"),
    (
        "a register used for data with no series",
        OBSERVATORY,
        '\n[[series]]\nkey = "agent-led"\nlabel = "Agent-led incidents"\ndefinition = '
        '"Incidents in which the Observatory\'s staff judge that an AI agent carried out the '
        'main steps."\ndate_field = "confirmed_on"\nwhere = [{ field = "category", equals = '
        '"agent-led" }]\n',
        "",
        "series",
    ),
    (
        "a register's file with no list of readings",
        OBSERVATORY,
        '\n[[readings]]\nkey = "rd1"\nof = "licence"\nby = "ai-compiler"\non = 2031-04-21\n'
        'how = "full_text"\ncovered = "the whole licence text"\n',
        "",
        "readings",
    ),
    (
        "a series with no list of conditions",
        INCIDENTS,
        "where = []\n",
        "",
        "series[1].where",
    ),
    (
        "a condition with no value",
        INCIDENTS,
        '{ field = "tags", equals = "AI agent" }',
        '{ field = "tags" }',
        "series[2].where[1].equals",
    ),
    ("the record file without its name", RECORD, 'name = "Example Study"\n', "", "name"),
    (
        "the record file without the owner's handle",
        RECORD,
        'owner = "example-owner"\n',
        "",
        "owner",
    ),
    (
        "a list where the owner's handle belongs",
        RECORD,
        'owner = "example-owner"\n',
        'owner = ["example-owner"]\n',
        "owner",
    ),
    (
        "the record file without the maker of its AI system",
        RECORD,
        'maker = "Example AI Company"\n',
        "",
        "compiled_with.maker",
    ),
    (
        "a reader with no label",
        RECORD,
        'label = "an AI session that compiles the record"\n',
        "",
        "readers[1].label",
    ),
    (
        "a string where true or false belongs",
        INCIDENTS,
        "open_licence = true\n",
        'open_licence = "true"\n',
        "open_licence",
    ),
    (
        "a number where true or false belongs",
        INCIDENTS,
        "fetch_allowed = true\n",
        "fetch_allowed = 1\n",
        "fetch_allowed",
    ),
    (
        "one address where a list of addresses belongs",
        INCIDENTS,
        'data_urls = ["https://register.example/data/incidents.csv"]\n',
        'data_urls = "https://register.example/data/incidents.csv"\n',
        "data_urls",
    ),
    (
        "a number where a name belongs",
        INCIDENTS,
        'name = "Example Incident Register"\n',
        "name = 7\n",
        "name",
    ),
    (
        "a number in a list of addresses",
        INCIDENTS,
        'data_urls = ["https://register.example/data/incidents.csv"]\n',
        'data_urls = ["https://register.example/data/incidents.csv", 7]\n',
        "data_urls[2]",
    ),
    (
        "a string where a list of conditions belongs",
        INCIDENTS,
        "where = []\n",
        'where = "none"\n',
        "series[1].where",
    ),
    (
        "a table where a name belongs",
        RECORD,
        'name = "Example Study"\n',
        'name = { text = "Example Study" }\n',
        "name",
    ),
    (
        "a string where a condition belongs",
        INCIDENTS,
        "where = []\n",
        'where = ["tags"]\n',
        "series[1].where[1]",
    ),
    (
        "a kind that is not a register's",
        INCIDENTS,
        'kind = "register"\n',
        'kind = "registry"\n',
        "kind",
    ),
    (
        "a format that is not csv or json",
        INCIDENTS,
        'format = "csv"\n',
        'format = "xml"\n',
        "format",
    ),
    (
        "a kind of reader that is not a person or an AI",
        RECORD,
        'kind = "ai"\n',
        'kind = "robot"\n',
        "readers[1].kind",
    ),
    (
        "a file whose name is not its key",
        INCIDENTS,
        'key = "example-incidents"\n',
        'key = "example-incident"\n',
        "key",
    ),
    (
        "two readings with one key",
        INCIDENTS,
        'key = "rd2"\n',
        'key = "rd1"\n',
        "readings[2].key",
    ),
    (
        "two series with one key",
        INCIDENTS,
        'key = "ai-agent"\n',
        'key = "all"\n',
        "series[2].key",
    ),
    (
        "a reading and a series with one key",
        INCIDENTS,
        'key = "ai-agent"\n',
        'key = "rd1"\n',
        "series[2].key",
    ),
    (
        "two readers with one key",
        RECORD,
        'label = "an AI session that compiles the record"\n',
        'label = "an AI session that compiles the record"\n\n[[readers]]\nkey = "ai-compiler"\n'
        'kind = "ai"\nlabel = "a second invented AI session"\n',
        "readers[2].key",
    ),
]


@pytest.mark.parametrize(
    ("file", "old", "new", "field"),
    [fault[1:] for fault in SCHEMA_FAULTS],
    ids=[fault[0] for fault in SCHEMA_FAULTS],
)
def test_the_schema_check_refuses(
    tmp_path: Path, file: str, old: str, new: str, field: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, file, old, new)
    assert refused(validate(root)) == {("CK-27", file, field)}


@pytest.mark.parametrize(
    ("line", "value", "field"),
    [
        ("of", '"privacy"', "readings[3].of"),
        ("how", '"skimmed"', "readings[3].how"),
        ("how", '"not_tried"', "readings[3].how"),
        ("on", '"2031-04-21"', "readings[3].on"),
        ("on", "2031-04-21T09:00:00Z", "readings[3].on"),
        ("on", "20310421", "readings[3].on"),
        ("covered", "true", "readings[3].covered"),
        ("key", None, "readings[3].key"),
        ("of", None, "readings[3].of"),
        ("on", None, "readings[3].on"),
        ("how", None, "readings[3].how"),
        ("covered", None, "readings[3].covered"),
    ],
)
def test_the_schema_check_refuses_a_reading_of_the_wrong_shape(
    tmp_path: Path, line: str, value: str | None, field: str
) -> None:
    root = copy_registers(tmp_path)
    add_reading(root, **{line: value})
    assert refused(validate(root)) == {("CK-27", INCIDENTS, field)}


def test_one_more_reading_of_any_kind_breaks_nothing(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    add_reading(root)
    assert validate(root).refusals == []


# A register's `items_key`, which the correction after step E4 added. It names
# the key of the list that holds the register's items, in a JSON copy whose
# top level is a table.

JSON_FORMAT = 'format = "json"\n'


def test_the_key_of_the_list_may_stand_beside_the_json_format(tmp_path: Path) -> None:
    assert formats.REGISTER.table.fields["items_key"].needed is False
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, JSON_FORMAT, JSON_FORMAT + 'items_key = "entries"\n')
    assert validate(root).refusals == []
    # Each plain key passes: letters, digits, hyphens and underscores.
    for key in ("Entries", "vulnerabilities", "list_2", "x-items", "9"):
        root = copy_registers(tmp_path / key)
        change(root, OBSERVATORY, JSON_FORMAT, JSON_FORMAT + f'items_key = "{key}"\n')
        assert validate(root).refusals == [], key


@pytest.mark.parametrize(
    ("file", "old", "new"),
    [
        (INCIDENTS, 'format = "csv"\n', 'format = "csv"\nitems_key = "entries"\n'),
        (OBSERVATORY, JSON_FORMAT, 'format = "csv"\nitems_key = "entries"\n'),
        # A register with no format at all: it applies to `json` alone.
        (LINKED_ONLY, 'readings = []\n', 'readings = []\nitems_key = "entries"\n'),
    ],
    ids=["the csv register", "the json register made csv", "a register with no format"],
)
def test_the_key_of_the_list_is_refused_beside_any_format_but_json(
    tmp_path: Path, file: str, old: str, new: str
) -> None:
    root = copy_registers(tmp_path)
    write(root, LINKED_ONLY, LINKED_ONLY_TEXT)
    change(root, file, old, new)
    result = validate(root)
    assert refused(result) == {("CK-27", file, "items_key")}
    assert [refusal.message for refusal in result.refusals] == [
        "is not allowed here: it is allowed only when `format` is `json`"
    ]


@pytest.mark.parametrize(
    "value",
    ['""', '" "', '"entries.list"', '"entries list"', '"entries/list"', '"$.entries"',
     '"entrées"', '"entries\\n"', '["entries"]', "1", "true"],
)
def test_the_key_of_the_list_must_be_a_plain_key(tmp_path: Path, value: str) -> None:
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, JSON_FORMAT, JSON_FORMAT + f"items_key = {value}\n")
    assert refused(validate(root)) == {("CK-27", OBSERVATORY, "items_key")}


# A register's `note`, which the correction after step E6 added. It is a line
# in the study's own words that every page naming the register shows beside
# its name. `tests/test_build.py` checks the pages.

CREDIT_LINE = 'credit = "Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0."\n'
INVENTED_NOTE = 'note = "Invented note: the list is kept by an invented observatory."\n'


def test_a_register_may_give_a_note_and_need_not() -> None:
    assert formats.REGISTER.table.fields["note"].needed is False
    # The good fixture's registers give no note, and pass.
    for name in (INCIDENTS, OBSERVATORY):
        assert "note" not in tomllib.loads((GOOD / name).read_text(encoding="utf-8")), name


def test_a_note_beside_the_credit_breaks_nothing(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, CREDIT_LINE, CREDIT_LINE + INVENTED_NOTE)
    assert validate(root).refusals == []
    # A register that is only linked may give one too.
    root = copy_registers(tmp_path / "linked")
    write(root, LINKED_ONLY, LINKED_ONLY_TEXT + INVENTED_NOTE)
    assert validate(root).refusals == []


@pytest.mark.parametrize("value", ['""', '" "', '"\\n"', "1", "true", '["Invented note."]'])
def test_the_schema_check_refuses_an_empty_note_or_one_that_is_not_text(tmp_path: Path, value: str) -> None:
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, CREDIT_LINE, CREDIT_LINE + f"note = {value}\n")
    assert refused(validate(root)) == {("CK-27", OBSERVATORY, "note")}


def test_a_note_is_a_text_field_and_holds_no_address(tmp_path: Path) -> None:
    # A note is not one of the address fields, so CK-11 refuses an address in it.
    assert ("note",) not in formats.REGISTER.address_fields
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, CREDIT_LINE, CREDIT_LINE + f'note = "Invented: see {ADDRESS}"\n')
    assert refused(validate(root)) == {("CK-11", OBSERVATORY, "note")}


def test_the_record_file_holds_the_owners_handle_as_owner(tmp_path: Path) -> None:
    # The spec gave the field its name on 2026-11-22, after step E2.
    assert "owner" in formats.RECORD.table.fields
    record = tomllib.loads((GOOD / RECORD).read_text(encoding="utf-8"))
    assert record["owner"] == "example-owner"
    # The handle in the fixture is invented. It is not the owner's own, which
    # `CLAUDE.md` gives.
    rules = (GOOD.parents[2] / "CLAUDE.md").read_text(encoding="utf-8")
    assert "The owner is the GitHub user `" in rules
    assert f"`{record['owner']}`" not in rules
    # Any other name for the handle is an unknown field, as before.
    root = copy_registers(tmp_path)
    change(root, RECORD, 'owner = "example-owner"\n', 'handle = "example-owner"\n')
    assert refused(validate(root)) == {
        ("CK-27", RECORD, "handle"),
        ("CK-27", RECORD, "owner"),
    }


# The site's address, which step E8 added to the record file. It is invented,
# on a name reserved for examples.
SITE_URL = "https" + "://" + "study.example/an-invented-study/"


def test_the_record_file_may_give_the_sites_address_in_its_one_address_field(tmp_path: Path) -> None:
    assert formats.RECORD.table.fields["site_url"].needed is False
    root = copy_registers(tmp_path)
    change(root, RECORD, 'owner = "example-owner"\n', f'owner = "example-owner"\nsite_url = "{SITE_URL}"\n')
    assert validate(root).refusals == []


def test_the_sites_address_in_another_field_of_the_record_file_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, RECORD, 'name = "Example Study"', f'name = "Example Study, at {SITE_URL}"')
    assert refused(validate(root)) == {("CK-11", RECORD, "name")}


def test_an_empty_site_address_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, RECORD, 'owner = "example-owner"\n', 'owner = "example-owner"\nsite_url = " "\n')
    result = validate(root)
    assert refused(result) == {("CK-27", RECORD, "site_url")}
    assert result.refusals[0].message == "is empty"


def test_a_field_asked_for_only_of_a_register_used_for_data_may_be_left_out_otherwise(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    write(root, LINKED_ONLY, LINKED_ONLY_TEXT)
    result = validate(root)
    assert result.refusals == [] and result.files == 4


def test_a_file_of_the_wrong_shape_throughout_is_refused_and_does_not_stop_the_run(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    write(
        root,
        "data/registers/example-broken.toml",
        '# Invented example, broken on purpose.\nkey = 7\nkind = ["register"]\nuse = 3\n'
        'open_licence = "no"\nterms_url = 5\nreadings = [1, "two", { by = 4 }]\nseries = [3]\n'
        "data_urls = { first = 1 }\n",
    )
    write(root, RECORD, 'name = 1\nreaders = "nobody"\n')
    result = validate(root)
    assert {refusal.check for refusal in result.refusals} >= {"CK-27", "CK-39"}
    broken = {
        refusal.field
        for refusal in result.refusals
        if refusal.file == "data/registers/example-broken.toml" and refusal.check == "CK-27"
    }
    assert broken >= {
        "key",
        "kind",
        "use",
        "open_licence",
        "readings[1]",
        "readings[3].by",
        "series[1]",
        "data_urls",
    }


# CK-28: cross-references


def test_a_reader_the_record_file_does_not_list_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    add_reading(root, by='"ai-unlisted"')
    result = validate(root)
    assert refused(result) == {("CK-28", INCIDENTS, "readings[3].by")}
    assert result.refusals[0].message == (
        'names the reader "ai-unlisted", which the record file does not list'
    )


def test_a_reader_is_listed_only_by_the_record_file(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    (root / RECORD).unlink()
    result = validate(root)
    # No reader is listed now. Each reading names one, and each register used
    # for data has lost its readings by a listed reader.
    assert {(r.check, r.file, r.field) for r in result.refusals if r.check == "CK-28"} == {
        ("CK-28", INCIDENTS, "readings[1].by"),
        ("CK-28", INCIDENTS, "readings[2].by"),
        ("CK-28", OBSERVATORY, "readings[1].by"),
    }
    assert checks_refusing(root) == {"CK-28", "CK-40"}


def test_a_reader_nobody_names_breaks_nothing(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(
        root,
        RECORD,
        'label = "an AI session that compiles the record"\n',
        'label = "an AI session that compiles the record"\n\n[[readers]]\nkey = "second-reader"\n'
        'kind = "person"\nlabel = "a second, invented reader"\n',
    )
    assert validate(root).refusals == []


# CK-39: a register's file is written down

WRITTEN_DOWN = [
    ("name", 'name = "Example Incident Register"\n'),
    ("publisher", 'publisher = "Example Institute"\n'),
    ("url", '\nurl = "https://register.example/"\n'),
    ("licence", 'licence = "Example Open Data Licence 1.0"\n'),
    ("licence_url", 'licence_url = "https://register.example/licence"\n'),
    ("terms_url", 'terms_url = "https://register.example/terms"\n'),
]


@pytest.mark.parametrize(("field", "line"), WRITTEN_DOWN, ids=[row[0] for row in WRITTEN_DOWN])
def test_a_registers_file_without_one_of_its_written_down_fields_is_refused(
    tmp_path: Path, field: str, line: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, line, "\n" if line.startswith("\n") else "")
    assert refused(validate(root)) == {("CK-39", INCIDENTS, field)}


@pytest.mark.parametrize(("field", "line"), WRITTEN_DOWN, ids=[row[0] for row in WRITTEN_DOWN])
def test_a_registers_file_with_one_of_those_fields_empty_is_refused(
    tmp_path: Path, field: str, line: str
) -> None:
    root = copy_registers(tmp_path)
    start = "\n" if line.startswith("\n") else ""
    change(root, INCIDENTS, line, f'{start}{field} = ""\n')
    result = validate(root)
    assert refused(result) == {("CK-39", INCIDENTS, field)}
    assert result.refusals[0].message == "is empty"
    # Spaces alone are no better than nothing.
    change(root, INCIDENTS, f'{start}{field} = ""\n', f'{start}{field} = "  "\n')
    assert refused(validate(root)) == {("CK-39", INCIDENTS, field)}


def test_a_registers_file_without_its_credit_or_its_use_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(
        root,
        INCIDENTS,
        'credit = "Contains data from the Example Incident Register, Example Institute, under '
        'the Example Open Data Licence 1.0."\n',
        "",
    )
    assert refused(validate(root)) == {("CK-39", INCIDENTS, "credit")}
    root = copy_registers(tmp_path / "second")
    change(root, INCIDENTS, 'use = "data"\n', "")
    assert refused(validate(root)) == {("CK-39", INCIDENTS, "use")}


def test_a_use_outside_the_three_is_a_fault_of_shape(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, 'use = "data"\n', 'use = "copied"\n')
    assert refused(validate(root)) == {("CK-27", INCIDENTS, "use")}


def test_a_register_that_is_only_linked_may_have_an_empty_credit(tmp_path: Path) -> None:
    # CK-39 asks that the credit be written down. A register that is only
    # linked has no credit to give, so the field is there and is empty.
    root = copy_registers(tmp_path)
    write(root, LINKED_ONLY, LINKED_ONLY_TEXT)
    assert validate(root).refusals == []
    change(root, LINKED_ONLY, 'credit = ""\n', "")
    assert refused(validate(root)) == {("CK-39", LINKED_ONLY, "credit")}


def test_a_register_that_states_no_licence_gives_none_for_its_licence_address(
    tmp_path: Path,
) -> None:
    # The spec allowed the word on 2026-11-22, after step E2, as it does for `terms_url`.
    linked_only = tomllib.loads(LINKED_ONLY_TEXT)
    assert linked_only["licence"] == "none stated"
    assert linked_only["licence_url"] == linked_only["terms_url"] == "none"
    root = copy_registers(tmp_path)
    write(root, LINKED_ONLY, LINKED_ONLY_TEXT)
    assert validate(root).refusals == []
    # The word is written down. An empty licence address is still refused.
    change(root, LINKED_ONLY, 'licence_url = "none"\n', 'licence_url = ""\n')
    assert refused(validate(root)) == {("CK-39", LINKED_ONLY, "licence_url")}


# What goes together when a register states no licence. The spec gives this
# rule since 2026-11-22, after step E2, as a proposal of the session that
# drafted it: `licence` is `none stated` exactly when `licence_url` is `none`,
# and `open_licence` is then `false`.

NAMED = 'licence = "Example Open Data Licence 1.0"\n'
NAMED_ADDRESS = 'licence_url = "https://register.example/licence"\n'
NOT_STATED = 'licence = "none stated"\n'
NO_ADDRESS = 'licence_url = "none"\n'


def test_a_named_licence_with_none_for_its_address_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, NAMED_ADDRESS, NO_ADDRESS)
    result = validate(root)
    assert refused(result) == {("CK-39", INCIDENTS, "licence_url")}
    assert result.refusals[0].message == "the register names a licence, and this is `none`"


def test_no_licence_stated_beside_a_licence_address_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    write(root, LINKED_ONLY, LINKED_ONLY_TEXT)
    change(root, LINKED_ONLY, NO_ADDRESS, 'licence_url = "https://catalogue.example/about"\n')
    result = validate(root)
    assert refused(result) == {("CK-39", LINKED_ONLY, "licence_url")}
    assert result.refusals[0].message == "the register states no licence, and this is not `none`"


@pytest.mark.parametrize("use", ["linked_only", "data"])
def test_no_licence_stated_beside_an_open_licence_is_refused(tmp_path: Path, use: str) -> None:
    # Step E2 reported that this passed every check.
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, NAMED, NOT_STATED)
    change(root, INCIDENTS, NAMED_ADDRESS, NO_ADDRESS)
    change(root, INCIDENTS, 'use = "data"\n', f'use = "{use}"\n')
    result = validate(root)
    assert refused(result) == {("CK-39", INCIDENTS, "open_licence")}
    assert [refusal.message for refusal in result.refusals] == [
        "the register states no licence, and its licence is marked open"
    ]


def test_no_licence_stated_and_marked_not_open_passes_unless_used_for_data(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, NAMED, NOT_STATED)
    change(root, INCIDENTS, NAMED_ADDRESS, NO_ADDRESS)
    change(root, INCIDENTS, "open_licence = true\n", "open_licence = false\n")
    # Still used for data: the older part of the check refuses it, once.
    result = validate(root)
    assert refused(result) == {("CK-39", INCIDENTS, "open_licence")}
    assert [refusal.message for refusal in result.refusals] == [
        "the register is used for data, and its licence is not marked open"
    ]
    change(root, INCIDENTS, 'use = "data"\n', 'use = "linked_only"\n')
    assert validate(root).refusals == []


def test_both_faults_of_a_register_that_states_no_licence_are_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, NAMED, NOT_STATED)
    assert refused(validate(root)) == {
        ("CK-39", INCIDENTS, "licence_url"),
        ("CK-39", INCIDENTS, "open_licence"),
    }


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        # A licence or a licence address that is missing, empty or of the wrong
        # type is refused once, and the rule on what goes together adds nothing.
        (NAMED, 'licence = ""\n', ("CK-39", "licence")),
        (NAMED, "", ("CK-39", "licence")),
        (NAMED, "licence = 7\n", ("CK-27", "licence")),
        (NAMED_ADDRESS, 'licence_url = " "\n', ("CK-39", "licence_url")),
        (NAMED_ADDRESS, "licence_url = false\n", ("CK-27", "licence_url")),
    ],
)
def test_a_licence_field_refused_for_its_shape_is_refused_once(
    tmp_path: Path, old: str, new: str, refusal: tuple[str, str]
) -> None:
    root = copy_registers(tmp_path)
    # The other field of the pair says that no licence is stated.
    other, none = (NAMED_ADDRESS, NO_ADDRESS) if old == NAMED else (NAMED, NOT_STATED)
    change(root, INCIDENTS, other, none)
    change(root, INCIDENTS, "open_licence = true\n", "open_licence = false\n")
    change(root, INCIDENTS, 'use = "data"\n', 'use = "linked_only"\n')
    change(root, INCIDENTS, old, new)
    check, field = refusal
    assert refused(validate(root)) == {(check, INCIDENTS, field)}


def test_the_words_for_no_licence_are_matched_exactly(tmp_path: Path) -> None:
    # Any other words in `licence` name a licence, as far as a check can tell.
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, NAMED, 'licence = "None stated"\n')
    assert validate(root).refusals == []
    change(root, INCIDENTS, NAMED_ADDRESS, 'licence_url = "None"\n')
    assert validate(root).refusals == []


def test_a_register_used_for_data_whose_licence_is_not_open_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, "open_licence = true\n", "open_licence = false\n")
    result = validate(root)
    assert refused(result) == {("CK-39", INCIDENTS, "open_licence")}
    assert result.refusals[0].message == (
        "the register is used for data, and its licence is not marked open"
    )


def test_a_register_left_out_with_no_date_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, 'use = "data"\n', 'use = "left_out"\n')
    assert refused(validate(root)) == {("CK-39", INCIDENTS, "left_out_on")}
    change(root, INCIDENTS, 'use = "left_out"\n', 'use = "left_out"\nleft_out_on = 2031-05-10\n')
    assert validate(root).refusals == []
    change(root, INCIDENTS, "left_out_on = 2031-05-10\n", 'left_out_on = "2031-05-10"\n')
    assert refused(validate(root)) == {("CK-27", INCIDENTS, "left_out_on")}


# CK-40: the licence and the terms are read in full first


@pytest.mark.parametrize("how", ["extracts", "tool_summary"])
@pytest.mark.parametrize(
    ("thing", "file", "old"),
    [
        ("licence", INCIDENTS, 'how = "full_text"\ncovered = "the whole licence text"\n'),
        ("terms", INCIDENTS, 'how = "full_text"\ncovered = "the whole terms page'),
        ("licence", OBSERVATORY, 'how = "full_text"\n'),
    ],
)
def test_a_register_used_for_data_whose_licence_or_terms_were_not_read_in_full_is_refused(
    tmp_path: Path, how: str, thing: str, file: str, old: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, file, old, old.replace("full_text", how))
    result = validate(root)
    assert refused(result) == {("CK-40", file, "readings")}
    assert [refusal.message for refusal in result.refusals] == [
        f"the register is used for data, and no reader the record file lists has read its "
        f"{thing} in full"
    ]


def test_a_register_used_for_data_with_no_reading_of_its_terms_is_refused(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, 'key = "rd2"\nof = "terms"\n', 'key = "rd2"\nof = "licence"\n')
    result = validate(root)
    assert refused(result) == {("CK-40", INCIDENTS, "readings")}
    assert result.refusals[0].message.endswith("has read its terms in full")


def test_a_register_used_for_data_with_no_reading_at_all_is_refused_for_each(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    text = (root / INCIDENTS).read_text(encoding="utf-8")
    start, end = text.index("\n[[readings]]"), text.index("\n[[series]]")
    change(root, INCIDENTS, text[start:end], "")
    change(root, INCIDENTS, 'format = "csv"\n', 'format = "csv"\nreadings = []\n')
    result = validate(root)
    assert [(refusal.check, refusal.field) for refusal in result.refusals] == [
        ("CK-40", "readings"),
        ("CK-40", "readings"),
    ]
    assert sorted(refusal.message.split()[-3] for refusal in result.refusals) == [
        "licence",
        "terms",
    ]


def test_a_reading_by_a_reader_the_record_file_does_not_list_does_not_count(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    change(
        root,
        INCIDENTS,
        'of = "terms"\nby = "ai-compiler"\n',
        'of = "terms"\nby = "ai-unlisted"\n',
    )
    assert refused(validate(root)) == {
        ("CK-28", INCIDENTS, "readings[2].by"),
        ("CK-40", INCIDENTS, "readings"),
    }


def test_terms_are_read_only_where_the_register_publishes_terms(tmp_path: Path) -> None:
    # The second register publishes no terms, and passes with its licence read.
    assert tomllib.loads((GOOD / OBSERVATORY).read_text(encoding="utf-8"))["terms_url"] == "none"
    # Give it terms, and it needs them read.
    root = copy_registers(tmp_path)
    change(
        root,
        OBSERVATORY,
        'terms_url = "none"\n',
        'terms_url = "https://observatory.example/terms"\n',
    )
    result = validate(root)
    assert refused(result) == {("CK-40", OBSERVATORY, "readings")}
    assert result.refusals[0].message.endswith("has read its terms in full")


def test_the_readings_are_asked_only_of_a_register_used_for_data(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    licence_reading = 'how = "full_text"\ncovered = "the whole licence text"\n'
    change(root, INCIDENTS, licence_reading, licence_reading.replace("full_text", "extracts"))
    assert refused(validate(root)) == {("CK-40", INCIDENTS, "readings")}
    change(root, INCIDENTS, 'use = "data"\n', 'use = "linked_only"\n')
    assert validate(root).refusals == []


# The checks for every file, inside a register's file


def test_an_address_stands_only_in_an_address_field(tmp_path: Path) -> None:
    for field, old in (
        ("records", "one row for each incident."),
        ("credit", "under the Example Open Data Licence 1.0."),
        ("readings[1].covered", "the whole licence text"),
        ("series[1].definition", "dated by the day it was reported to the register."),
    ):
        root = copy_registers(tmp_path / field.split("[")[0].split(".")[0])
        change(root, INCIDENTS, f'{old}"', f'{old} See {ADDRESS}"')
        assert refused(validate(root)) == {("CK-11", INCIDENTS, field)}, field


def test_a_percent_encoded_sequence_is_refused_in_text_and_allowed_in_an_address_field(
    tmp_path: Path,
) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, "data/incidents.csv", "data/all%20incidents.csv")
    assert validate(root).refusals == []
    change(root, INCIDENTS, 'label = "All incidents"', 'label = "All%20incidents"')
    assert refused(validate(root)) == {("CK-11", INCIDENTS, "series[1].label")}


@pytest.mark.parametrize(
    ("field", "old", "new", "check"),
    [
        ("url", '\nurl = "https://register.example/"', f'\nurl = "https://{V4}/"', "CK-07"),
        ("data_urls[1]", "https://register.example/data/", f"https://{V4}/data/", "CK-07"),
        (
            "url",
            '\nurl = "https://register.example/"',
            f'\nurl = "https://FAKE-user:{FAKE_VALUE}@register.example/"',
            "CK-10",
        ),
        # A word such as token, then a value, in the query of an address.
        (
            "data_urls[1]",
            "data/incidents.csv",
            "data/incidents.csv?" + "token" + "=" + FAKE_VALUE,
            "CK-10",
        ),
        (
            "licence_url",
            "https://register.example/licence",
            "https://register.example/licence?" + "password" + "=" + FAKE_VALUE,
            "CK-10",
        ),
    ],
)
def test_an_address_field_is_still_checked_for_ip_addresses_and_credentials(
    tmp_path: Path, field: str, old: str, new: str, check: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, old, new)
    assert refused(validate(root)) == {(check, INCIDENTS, field)}


# An unbroken run that the run rule refuses: 35 letters and digits. It says FAKE.
LONG_RUN = "FAKE0" * 7

# Each address field of a register's file, with a piece of its address in the
# first register and the same piece with the long run in it.
RUN_IN_AN_ADDRESS_FIELD = [
    ("url", '\nurl = "https://register.example/"', f'\nurl = "https://register.example/{LONG_RUN}"'),
    ("licence_url", "register.example/licence", f"register.example/{LONG_RUN}/licence"),
    ("terms_url", "register.example/terms", f"register.example/terms-{LONG_RUN}"),
    ("data_urls", "data/incidents.csv", f"data/{LONG_RUN}.csv"),
]


@pytest.mark.parametrize(
    ("old", "new"),
    [row[1:] for row in RUN_IN_AN_ADDRESS_FIELD],
    ids=[row[0] for row in RUN_IN_AN_ADDRESS_FIELD],
)
def test_the_run_rule_is_lifted_in_each_address_field_of_a_registers_file(
    tmp_path: Path, old: str, new: str
) -> None:
    # The spec lifted it on 2026-11-22, after step E2: an address cannot be reworded.
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, old, new)
    assert validate(root).refusals == []


def test_the_address_fields_of_a_registers_file_are_the_four_the_spec_names() -> None:
    assert formats.REGISTER.address_fields == (
        ("url",),
        ("licence_url",),
        ("terms_url",),
        ("data_urls",),
    )
    assert [row[0] for row in RUN_IN_AN_ADDRESS_FIELD] == [
        field[0] for field in formats.REGISTER.address_fields
    ]
    # Since step E8 the record file has one: the site's address.
    assert formats.RECORD.address_fields == (("site_url",),)


@pytest.mark.parametrize(
    ("field", "old"),
    [
        ("records", "one row for each incident."),
        ("credit", "under the Example Open Data Licence 1.0."),
        ("name", "Example Incident Register"),
        ("readings[1].covered", "the whole licence text"),
        ("series[1].label", "All incidents"),
    ],
)
def test_the_run_rule_holds_in_every_other_field_of_a_registers_file(
    tmp_path: Path, field: str, old: str
) -> None:
    root = copy_registers(tmp_path)
    if field == "name":
        # The credit repeats the name, so the name's own line is the one to change.
        change(root, INCIDENTS, f'name = "{old}"', f'name = "{old} {LONG_RUN}"')
    else:
        change(root, INCIDENTS, f'{old}"', f'{old} {LONG_RUN}"')
    result = validate(root)
    assert refused(result) == {("CK-10", INCIDENTS, field)}
    assert result.refusals[0].message == f"holds {detect.LONG_RUN}"


def test_the_run_rule_holds_in_the_record_files_fields_that_hold_no_address(tmp_path: Path) -> None:
    # Since step E8 the record file has one address field, `site_url`. Its
    # other fields are as they were.
    root = copy_registers(tmp_path)
    change(root, RECORD, 'name = "Example Study"', f'name = "Example Study {LONG_RUN}"')
    assert refused(validate(root)) == {("CK-10", RECORD, "name")}
