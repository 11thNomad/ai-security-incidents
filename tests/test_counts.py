"""Check the formats of a count file and of the fetch log, and the checks
that read them: CK-42, CK-43, CK-45 and CK-47, the second part of CK-40, and
what CK-10, CK-11, CK-27 and CK-28 make of the new files.

Each test copies the good fixture into a temporary folder, breaks one thing in
the copy, and looks at what the validator refuses. One fault gives one
refusal, from the one check that owns it, unless the test says otherwise.

A count file's content hash is in the fetch log. So a test that changes a
count file on purpose records the new hash in the log first, as the fetch
command would have, unless the changed hash is what the test is about.

Everything here is invented and is set in 2031. The tests run offline and make
no model calls.

Written by an AI builder session (Claude) in step E3. The correction after
step E3 added the tests of `robots_absent`, the field of a line that names the
hosts with no robots file. The correction after step E4 added the tests of
three more clauses of CK-45, and of the run rule in the fields that name hosts.
The correction after step E5 withdrew CK-44, which refused two lines for one
register less than 24 hours apart. Its tests now show that such lines pass. It
also added the tests of a count file's second form of name, for a later fetch
of one register on the same day.
"""

from __future__ import annotations

import datetime
import shutil
import tomllib
from pathlib import Path

import pytest

from fleetrecord import detect, formats
from fleetrecord.fields import ANY, inside
from fleetrecord.hashing import canonical, content_hash
from fleetrecord.validator import validate
from support import (
    GOOD,
    INCIDENT_COUNTS,
    INCIDENTS,
    LOG,
    OBSERVATORY,
    OBSERVATORY_COUNTS,
    RECORD,
    V4,
    change,
    change_line,
    copy_counts,
    refused,
    rehash,
    write,
)
from test_spec import count_examples, fetch_log_example, toml_blocks
from test_spec import read as read_document

# An unbroken run that the run rule refuses: 35 letters and digits. It says FAKE.
LONG_RUN = "FAKE0" * 7

# The count file that the fifth line of the spec's log names. The good fixture
# does not hold it.
LATER_COUNTS = "data/counts/example-observatory/2031-05-31.toml"

LICENCE_READING = '[[readings]]\nkey = "rd1"\nof = "licence"\nby = "ai-compiler"\non = 2031-04-20\n'
TERMS_READING = '[[readings]]\nkey = "rd2"\nof = "terms"\nby = "ai-compiler"\non = 2031-04-20\n'


def counts_changed(root: Path, name: str, old: str, new: str) -> None:
    """Change a count file, and record its new hash in the log."""
    change(root, name, old, new)
    rehash(root, name)


# The content hash


def test_the_content_hash_of_each_count_example_is_the_one_the_specs_log_records() -> None:
    # Three lines of the spec's log wrote a count file: the first two, and the
    # fifth, which the spec gained on 2026-11-23, after step E3.
    recorded = {
        line["counts_file"]: line["counts_sha256"]
        for line in fetch_log_example()
        if "counts_file" in line
    }
    assert len(recorded) == 3 == len(count_examples())
    for example in count_examples():
        path = f"counts/{example['register']}/{example['fetched']}.toml"
        assert content_hash(example) == recorded[path], path


def test_the_canonical_form_is_the_one_the_spec_describes() -> None:
    content = {"b": "café", "a": datetime.date(2031, 5, 2), "c": {"z": 1, "y": [True, 2]}}
    assert canonical(content) == '{"a":"2031-05-02","b":"café","c":{"y":[true,2],"z":1}}'


def test_the_hash_ignores_comments_and_layout_and_follows_the_content() -> None:
    text = (GOOD / INCIDENT_COUNTS).read_text(encoding="utf-8")
    before = content_hash(tomllib.loads(text))
    # A comment more, blank lines more, and the two series the other way round.
    head, first, second = text.partition("[series.all]")[0], *text.split("[series.", 2)[1:]
    moved = f"# Another comment.\n\n{head}\n[series.{second}\n\n[series.{first}"
    assert tomllib.loads(moved) == tomllib.loads(text)
    assert content_hash(tomllib.loads(moved)) == before
    changed = text.replace('"2031-03" = 17', '"2031-03" = 18')
    assert content_hash(tomllib.loads(changed)) != before


def test_the_hash_refuses_a_value_it_has_no_form_for() -> None:
    with pytest.raises(TypeError):
        content_hash({"a": object()})


# The good fixture


def test_the_good_fixture_holds_the_first_four_lines_of_the_specs_log_and_their_count_files() -> None:
    examples = {
        f"data/counts/{example['register']}/{example['fetched']}.toml": example
        for example in count_examples()
    }
    for name in (INCIDENT_COUNTS, OBSERVATORY_COUNTS):
        held = tomllib.loads((GOOD / name).read_text(encoding="utf-8"))
        assert held == examples[name], name
    log = tomllib.loads((GOOD / LOG).read_text(encoding="utf-8"))
    # The spec's example has a fifth line since 2026-11-23, after step E3: a
    # fetch that went on for a host with no robots file. The fixture stays at
    # four lines and two count files. The tests of that case add the fifth
    # line and its count file to a copy.
    assert len(fetch_log_example()) == 5
    assert log["fetch"] == fetch_log_example()[:4]
    assert sorted(examples) == sorted([INCIDENT_COUNTS, OBSERVATORY_COUNTS, LATER_COUNTS])


def test_the_record_file_may_give_the_user_agent_and_need_not(tmp_path: Path) -> None:
    record = tomllib.loads((GOOD / RECORD).read_text(encoding="utf-8"))
    # The contact in the fixture is invented, and it is on a host kept for examples.
    assert record["fetch_agent"].startswith("example-study-fetch/1 (")
    assert "through study.example" in record["fetch_agent"]
    root = copy_counts(tmp_path)
    change(root, RECORD, f'fetch_agent = "{record["fetch_agent"]}"\n', "")
    assert validate(root).refusals == []
    change(root, RECORD, 'owner = "example-owner"\n', 'owner = "example-owner"\nfetch_agent = 7\n')
    assert refused(validate(root)) == {("CK-27", RECORD, "fetch_agent")}


# CK-27: the shape of a count file. Each case: what is broken, the text to
# replace in the first count file, the text to put there, and the check and
# the field of the one refusal.

COUNT_FAULTS = [
    ("an unknown field", 'bucket = "month"\n', 'bucket = "month"\nnote = "Invented."\n', "CK-27", "note"),
    ("no date of the fetch", "fetched = 2031-05-02\n", "", "CK-27", "fetched"),
    ("a date of the fetch as text", "fetched = 2031-05-02\n", 'fetched = "2031-05-02"\n', "CK-27", "fetched"),
    ("another day than the file's name", "fetched = 2031-05-02\n", "fetched = 2031-05-01\n", "CK-27", "fetched"),
    ("no bucket", 'bucket = "month"\n', "", "CK-27", "bucket"),
    ("a bucket that is not the month", 'bucket = "month"\n', 'bucket = "week"\n', "CK-27", "bucket"),
    ("a bucket in capitals", 'bucket = "month"\n', 'bucket = "Month"\n', "CK-27", "bucket"),
    ("no last complete period", 'complete_through = "2031-04"\n', "", "CK-27", "complete_through"),
    ("a period with one digit for the month", '"2031-04"\n', '"2031-4"\n', "CK-27", "complete_through"),
    ("a thirteenth month", 'complete_through = "2031-04"', 'complete_through = "2031-13"', "CK-27", "complete_through"),
    ("a month numbered zero", 'complete_through = "2031-04"', 'complete_through = "2031-00"', "CK-27", "complete_through"),
    ("a period that is a day", 'complete_through = "2031-04"', 'complete_through = "2031-04-30"', "CK-27", "complete_through"),
    ("a period that is a date", 'complete_through = "2031-04"', "complete_through = 2031-04-30", "CK-27", "complete_through"),
    ("no size of the copy", "copy_bytes = 48213\n", "", "CK-27", "copy_bytes"),
    ("a size below zero", "copy_bytes = 48213", "copy_bytes = -1", "CK-27", "copy_bytes"),
    ("a size as text", "copy_bytes = 48213", 'copy_bytes = "48213"', "CK-27", "copy_bytes"),
    ("a size with a fraction", "copy_bytes = 48213", "copy_bytes = 48213.0", "CK-27", "copy_bytes"),
    ("a size that is true", "copy_bytes = 48213", "copy_bytes = true", "CK-27", "copy_bytes"),
    ("a hash that is too short", "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef", "0123456789abcdef", "CK-27", "copy_sha256"),
    ("a hash in capitals", "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef", "0123456789ABCDEF0123456789abcdef0123456789abcdef0123456789abcdef", "CK-27", "copy_sha256"),
    ("a hash with another letter", "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef", "g123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef", "CK-27", "copy_sha256"),
    ("a period named with one digit", '"2031-01" = 14', '"2031-1" = 14', "CK-27", "series.all.2031-1"),
    ("a period named in words", '"2031-01" = 14', '"January" = 14', "CK-27", "series.all.January"),
    # A count that is not a whole number is CK-47's, and not the schema's.
    ("a count below zero", '"2031-01" = 14', '"2031-01" = -14', "CK-47", "series.all.2031-01"),
    ("a count with a fraction", '"2031-01" = 14', '"2031-01" = 14.0', "CK-47", "series.all.2031-01"),
    ("a count as text", '"2031-01" = 14', '"2031-01" = "14"', "CK-47", "series.all.2031-01"),
    ("a count that is true", '"2031-01" = 14', '"2031-01" = true', "CK-47", "series.all.2031-01"),
    ("a count that is a list", '"2031-01" = 14', '"2031-01" = [14]', "CK-47", "series.all.2031-01"),
    # A count file that names no register is CK-42's.
    ("no register", 'register = "example-incidents"\n', "", "CK-42", "register"),
    ("an empty register", 'register = "example-incidents"', 'register = " "', "CK-42", "register"),
]


@pytest.mark.parametrize(
    ("old", "new", "check", "field"),
    [fault[1:] for fault in COUNT_FAULTS],
    ids=[fault[0] for fault in COUNT_FAULTS],
)
def test_a_count_file_of_the_wrong_shape_is_refused(
    tmp_path: Path, old: str, new: str, check: str, field: str
) -> None:
    root = copy_counts(tmp_path)
    counts_changed(root, INCIDENT_COUNTS, old, new)
    assert refused(validate(root)) == {(check, INCIDENT_COUNTS, field)}


def test_a_date_of_the_fetch_with_a_time_is_refused(tmp_path: Path) -> None:
    # The spec says how a date is written in the form that is hashed. It does
    # not say how a date with a time is, so this test does not ask what the
    # hash then is.
    root = copy_counts(tmp_path)
    change(root, INCIDENT_COUNTS, "fetched = 2031-05-02\n", "fetched = 2031-05-02T06:10:00Z\n")
    assert ("CK-27", INCIDENT_COUNTS, "fetched") in refused(validate(root))


def test_a_series_that_is_not_a_table_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    text = (root / INCIDENT_COUNTS).read_text(encoding="utf-8")
    head = text.split("[series.all]")[0]
    write(root, INCIDENT_COUNTS, head + "[series]\nall = 14\nai-agent = {}\n")
    rehash(root, INCIDENT_COUNTS)
    assert refused(validate(root)) == {("CK-27", INCIDENT_COUNTS, "series.all")}
    write(root, INCIDENT_COUNTS, head + 'series = ["all"]\n')
    rehash(root, INCIDENT_COUNTS)
    assert refused(validate(root)) == {("CK-27", INCIDENT_COUNTS, "series")}
    write(root, INCIDENT_COUNTS, head)
    rehash(root, INCIDENT_COUNTS)
    assert refused(validate(root)) == {("CK-27", INCIDENT_COUNTS, "series")}


def test_a_count_file_with_no_series_and_one_with_a_count_of_zero_pass(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    text = (root / INCIDENT_COUNTS).read_text(encoding="utf-8")
    write(root, INCIDENT_COUNTS, text.split("[series.all]")[0] + "[series]\n")
    rehash(root, INCIDENT_COUNTS)
    assert validate(root).refusals == []
    counts_changed(root, OBSERVATORY_COUNTS, '"2031-01" = 1', '"2031-01" = 0')
    assert validate(root).refusals == []


@pytest.mark.parametrize(
    "name",
    [
        "data/counts/2031-05-02.toml",
        "data/counts/example-incidents/inner/2031-05-02.toml",
        "data/counts/example-incidents/2031-05-02.txt",
    ],
)
def test_a_count_file_in_another_place_has_no_format(tmp_path: Path, name: str) -> None:
    root = copy_counts(tmp_path)
    write(root, name, (GOOD / INCIDENT_COUNTS).read_text(encoding="utf-8"))
    result = validate(root)
    assert ("CK-27", name, "-") in refused(result)
    messages = {r.message for r in result.refusals if r.file == name and r.check == "CK-27"}
    assert messages <= {"the validator has no format for this file", "not a TOML file"}
    # A file with no format has no field for which the run rule is lifted, so
    # the copy's hash is refused there as a long run.
    if name.endswith(".toml"):
        assert ("CK-10", name, "copy_sha256") in refused(result)


# CK-27: the shape of the fetch log. Each case: what is broken, the line, the
# text to replace in it, the text to put there, and the check and the field
# of the one refusal.

LOG_FAULTS = [
    ("an unknown field", 1, "n = 1\n", 'n = 1\nnote = "Invented."\n', "CK-27", "fetch[1].note"),
    ("no number", 3, "n = 3\n", "", "CK-27", "fetch[3].n"),
    ("a number of zero", 4, "n = 4\n", "n = 0\n", "CK-27", "fetch[4].n"),
    ("a number as text", 4, "n = 4\n", 'n = "4"\n', "CK-27", "fetch[4].n"),
    ("a number with a fraction", 4, "n = 4\n", "n = 4.0\n", "CK-27", "fetch[4].n"),
    ("no time of the fetch", 3, "at = 2031-05-16T06:10:00Z\n", "", "CK-27", "fetch[3].at"),
    ("a time with no offset", 3, "at = 2031-05-16T06:10:00Z", "at = 2031-05-16T06:10:00", "CK-27", "fetch[3].at"),
    ("a time in another zone", 3, "at = 2031-05-16T06:10:00Z", "at = 2031-05-16T08:10:00+02:00", "CK-27", "fetch[3].at"),
    ("a day with no time", 3, "at = 2031-05-16T06:10:00Z", "at = 2031-05-16", "CK-27", "fetch[3].at"),
    ("a time as text", 3, "at = 2031-05-16T06:10:00Z", 'at = "2031-05-16T06:10:00Z"', "CK-27", "fetch[3].at"),
    ("a robots time with no offset", 3, "robots_at = 2031-05-16T06:09:57Z", "robots_at = 2031-05-16T06:09:57", "CK-27", "fetch[3].robots_at"),
    ("hosts that are not a list", 3, 'robots_hosts = ["register.example"]', 'robots_hosts = "register.example"', "CK-27", "fetch[3].robots_hosts"),
    ("a host that is a number", 3, 'robots_hosts = ["register.example"]', 'robots_hosts = ["register.example", 7]', "CK-27", "fetch[3].robots_hosts[2]"),
    ("unread hosts that are not a list", 3, "robots_unread = []", "robots_unread = false", "CK-27", "fetch[3].robots_unread"),
    ("absent hosts that are not a list", 3, "robots_absent = []", 'robots_absent = "none"', "CK-27", "fetch[3].robots_absent"),
    ("an absent host that is a number", 3, "robots_absent = []", "robots_absent = [404]", "CK-27", "fetch[3].robots_absent[1]"),
    ("a robots answer as text", 3, "robots_allows = false", 'robots_allows = "no"', "CK-27", "fetch[3].robots_allows"),
    ("no list of addresses", 3, "addresses = []\n", "", "CK-27", "fetch[3].addresses"),
    ("addresses that are not a list", 3, "addresses = []", 'addresses = "none"', "CK-27", "fetch[3].addresses"),
    ("a size below zero", 1, "copy_bytes = 48213", "copy_bytes = -1", "CK-27", "fetch[1].copy_bytes"),
    ("a copy's hash in capitals", 2, "fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210", "FEDCBA9876543210fedcba9876543210fedcba9876543210fedcba9876543210", "CK-27", "fetch[2].copy_sha256"),
    # A line that names no register is CK-42's.
    ("no register", 3, 'register = "example-incidents"\n', "", "CK-42", "fetch[3].register"),
    ("an empty register", 3, 'register = "example-incidents"', 'register = ""', "CK-42", "fetch[3].register"),
    # A line with no robots check is CK-45's. The check is five fields, since
    # the spec added `robots_absent` on 2026-11-23, after step E3.
    ("no robots time", 3, "robots_at = 2031-05-16T06:09:57Z\n", "", "CK-45", "fetch[3].robots_at"),
    ("no robots hosts", 3, 'robots_hosts = ["register.example"]\n', "", "CK-45", "fetch[3].robots_hosts"),
    ("no list of unread hosts", 3, "robots_unread = []\n", "", "CK-45", "fetch[3].robots_unread"),
    ("no list of absent hosts", 3, "robots_absent = []\n", "", "CK-45", "fetch[3].robots_absent"),
    ("no robots answer", 3, "robots_allows = false\n", "", "CK-45", "fetch[3].robots_allows"),
]


@pytest.mark.parametrize(
    ("line", "old", "new", "check", "field"),
    [fault[1:] for fault in LOG_FAULTS],
    ids=[fault[0] for fault in LOG_FAULTS],
)
def test_a_fetch_log_of_the_wrong_shape_is_refused(
    tmp_path: Path, line: int, old: str, new: str, check: str, field: str
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, line, old, new)
    assert refused(validate(root)) == {(check, LOG, field)}


def test_a_count_files_path_that_is_not_text_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 1, 'counts_file = "counts/example-incidents/2031-05-02.toml"', "counts_file = 7")
    # The count file then has no line that names it, which is CK-47's.
    assert refused(validate(root)) == {
        ("CK-27", LOG, "fetch[1].counts_file"),
        ("CK-47", INCIDENT_COUNTS, "-"),
    }


def test_a_time_written_with_a_zero_offset_is_in_utc(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, "at = 2031-05-16T06:10:00Z", "at = 2031-05-16T06:10:00+00:00")
    assert validate(root).refusals == []


def test_a_fetch_log_with_no_lines_or_of_another_shape_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    shutil.rmtree(root / "data" / "counts")
    write(root, LOG, "# Invented example. An empty log.\n")
    assert refused(validate(root)) == {("CK-27", LOG, "fetch")}
    write(root, LOG, '# Invented example.\nfetch = "none"\n')
    assert refused(validate(root)) == {("CK-27", LOG, "fetch")}
    write(root, LOG, "# Invented example.\nfetch = [3]\n")
    assert refused(validate(root)) == {("CK-27", LOG, "fetch[1]")}
    write(root, LOG, "# Invented example.\nfetch = []\nfetched = 3\n")
    assert refused(validate(root)) == {("CK-27", LOG, "fetched")}
    # An empty list of lines is a log in which nothing was fetched.
    write(root, LOG, "# Invented example.\nfetch = []\n")
    assert validate(root).refusals == []


def test_a_line_wrong_throughout_is_refused_and_does_not_stop_the_run(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(
        root,
        3,
        'register = "example-incidents"\nat = 2031-05-16T06:10:00Z\nrobots_at = 2031-05-16T06:09:57Z\n'
        'robots_hosts = ["register.example"]\nrobots_unread = []\nrobots_absent = []\n'
        "robots_allows = false\naddresses = []\n",
        'register = 7\nat = "soon"\nrobots_at = 3\nrobots_hosts = { a = 1 }\n'
        'robots_unread = "x"\nrobots_absent = 4\nrobots_allows = 1\naddresses = [1, [2]]\n'
        "counts_file = []\ncounts_sha256 = 9\ncopy_bytes = []\ncopy_sha256 = {}\n",
    )
    found = {refusal.field for refusal in validate(root).refusals if refusal.check == "CK-27"}
    assert found >= {
        "fetch[3].register",
        "fetch[3].at",
        "fetch[3].robots_at",
        "fetch[3].robots_hosts",
        "fetch[3].robots_unread",
        "fetch[3].robots_absent",
        "fetch[3].robots_allows",
        "fetch[3].addresses[1]",
        "fetch[3].addresses[2]",
        "fetch[3].counts_file",
        "fetch[3].counts_sha256",
        "fetch[3].copy_bytes",
        "fetch[3].copy_sha256",
    }


# CK-07, CK-10 and CK-11 inside the new files


def test_the_address_field_of_the_fetch_log_is_the_one_the_spec_names() -> None:
    assert formats.FETCH_LOG.address_fields == (("fetch", ANY, "addresses"),)
    assert formats.COUNTS.address_fields == ()
    # Since step E8 the record file has one, the site's address.
    assert formats.RECORD.address_fields == (("site_url",),)
    assert inside(("fetch", 2, "addresses", 0), ("fetch", ANY, "addresses"))
    assert inside(("fetch", 0, "addresses"), ("fetch", ANY, "addresses"))
    assert not inside(("fetch", 2, "robots_hosts", 0), ("fetch", ANY, "addresses"))
    assert not inside(("fetch", "addresses"), ("fetch", ANY, "addresses"))
    assert not inside(("fetch", 2), ("fetch", ANY, "addresses"))


def test_the_run_rule_is_lifted_in_the_fields_the_spec_names_and_in_no_other() -> None:
    assert formats.COUNTS.run_rule_lifted == (("copy_sha256",),)
    assert set(formats.FETCH_LOG.run_rule_lifted) == {
        ("fetch", ANY, "copy_sha256"),
        ("fetch", ANY, "counts_sha256"),
        ("fetch", ANY, "counts_file"),
        # Since 2026-11-23, after step E4: the three fields that name hosts.
        ("fetch", ANY, "robots_hosts"),
        ("fetch", ANY, "robots_unread"),
        ("fetch", ANY, "robots_absent"),
    }
    assert formats.RECORD.run_rule_lifted == formats.REGISTER.run_rule_lifted == ()


# Until the correction after step E4, the run rule held in the three fields
# that name hosts, and these cases were each refused under CK-10. A host
# cannot be reworded, and the rule is now lifted there.
@pytest.mark.parametrize(
    ("line", "old", "new", "field"),
    [
        (3, 'robots_hosts = ["register.example"]', f'robots_hosts = ["register.example", "{LONG_RUN}.example"]', "fetch[3].robots_hosts[2]"),
        (4, 'robots_unread = ["data.observatory.example"]', f'robots_unread = ["data.observatory.example", "{LONG_RUN}"]', "fetch[4].robots_unread[2]"),
        (2, "robots_absent = []", f'robots_absent = ["{LONG_RUN}.example"]', "fetch[2].robots_absent[1]"),
    ],
)
def test_the_run_rule_no_longer_holds_in_the_host_fields_of_the_fetch_log(
    tmp_path: Path, line: int, old: str, new: str, field: str
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, line, old, new)
    assert detect.has_long_run(new)
    assert ("CK-10", LOG, field) not in refused(validate(root))
    assert not [refusal for refusal in validate(root).refusals if refusal.check == "CK-10"]


def test_a_long_host_stands_in_every_host_field_of_a_line_that_is_otherwise_right(
    tmp_path: Path,
) -> None:
    host = f"{LONG_RUN}.example"
    root = copy_counts(tmp_path)
    change_line(root, 3, 'robots_hosts = ["register.example"]', f'robots_hosts = ["register.example", "{host}"]')
    change_line(root, 3, "robots_absent = []", f'robots_absent = ["{host}"]')
    change_line(root, 4, 'robots_hosts = ["data.observatory.example"]', f'robots_hosts = ["data.observatory.example", "{host}"]')
    change_line(root, 4, 'robots_unread = ["data.observatory.example"]', f'robots_unread = ["data.observatory.example", "{host}"]')
    assert validate(root).refusals == []


def test_the_other_shapes_are_still_refused_in_the_host_fields(tmp_path: Path) -> None:
    secret = "token" + "=FAKE-not-real"
    root = copy_counts(tmp_path)
    change_line(root, 3, 'robots_hosts = ["register.example"]', f'robots_hosts = ["register.example", "{secret}"]')
    assert ("CK-10", LOG, "fetch[3].robots_hosts[2]") in refused(validate(root))
    # The run rule still holds in the line's other text fields.
    root = copy_counts(tmp_path / "other")
    change_line(root, 3, 'register = "example-incidents"', f'register = "{LONG_RUN}"')
    assert ("CK-10", LOG, "fetch[3].register") in refused(validate(root))


def test_the_run_rule_holds_in_a_count_files_other_fields(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    counts_changed(root, INCIDENT_COUNTS, "[series.all]", f"[series.{LONG_RUN}]")
    assert ("CK-10", INCIDENT_COUNTS, f"series.{LONG_RUN}") in refused(validate(root))


def test_an_address_with_a_long_run_stands_in_the_logs_address_field(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, "data/incidents.csv", f"data/{LONG_RUN}.csv")
    change_line(root, 1, "data/incidents.csv", f"data/{LONG_RUN}.csv")
    assert validate(root).refusals == []


def test_the_other_shapes_are_refused_in_the_logs_address_field(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    query = "?token" + "=FAKE-not-real"
    change(root, INCIDENTS, "data/incidents.csv", f"data/incidents.csv{query}")
    change_line(root, 1, "data/incidents.csv", f"data/incidents.csv{query}")
    assert refused(validate(root)) == {
        ("CK-10", INCIDENTS, "data_urls[1]"),
        ("CK-10", LOG, "fetch[1].addresses[1]"),
    }


def test_an_ip_address_is_refused_in_a_host_field_and_in_an_address_field(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, 'robots_hosts = ["register.example"]', f'robots_hosts = ["register.example", "{V4}"]')
    assert refused(validate(root)) == {("CK-07", LOG, "fetch[3].robots_hosts[2]")}


@pytest.mark.parametrize(
    ("line", "old", "new", "field"),
    [
        (3, 'robots_hosts = ["register.example"]', 'robots_hosts = ["register.example", "https://register.example/robots.txt"]', "fetch[3].robots_hosts[2]"),
        (4, 'robots_unread = ["data.observatory.example"]', 'robots_unread = ["data.observatory.example/robots.txt"]', "fetch[4].robots_unread[1]"),
        (2, "robots_absent = []", 'robots_absent = ["data.observatory.example/robots.txt"]', "fetch[2].robots_absent[1]"),
        (3, 'register = "example-incidents"', 'register = "register.example/data"', "fetch[3].register"),
    ],
)
def test_an_address_stands_in_no_other_field_of_the_fetch_log(
    tmp_path: Path, line: int, old: str, new: str, field: str
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, line, old, new)
    assert ("CK-11", LOG, field) in refused(validate(root))


def test_a_bare_host_name_is_no_address_and_stands_in_the_host_fields() -> None:
    assert not [refusal for refusal in validate(GOOD).refusals if refusal.check == "CK-11"]
    log = tomllib.loads((GOOD / LOG).read_text(encoding="utf-8"))
    assert all(line["robots_hosts"] for line in log["fetch"])


# CK-28: the series of a count file


def test_a_series_the_register_does_not_define_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    counts_changed(root, INCIDENT_COUNTS, "[series.ai-agent]", "[series.ai-model]")
    assert refused(validate(root)) == {("CK-28", INCIDENT_COUNTS, "series.ai-model")}
    message = validate(root).refusals[0].message
    assert message == 'names the series "ai-model", which the register\'s file does not list'


def test_a_series_another_register_defines_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    counts_changed(root, OBSERVATORY_COUNTS, "[series.agent-led]", "[series.all]")
    assert refused(validate(root)) == {("CK-28", OBSERVATORY_COUNTS, "series.all")}


def test_a_count_file_need_not_hold_every_series_of_its_register(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    text = (root / INCIDENT_COUNTS).read_text(encoding="utf-8")
    write(root, INCIDENT_COUNTS, text.split("[series.ai-agent]")[0])
    rehash(root, INCIDENT_COUNTS)
    assert validate(root).refusals == []


def test_a_series_dropped_from_the_register_leaves_its_counts_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, 'key = "ai-agent"', 'key = "ai-agents"')
    assert refused(validate(root)) == {("CK-28", INCIDENT_COUNTS, "series.ai-agent")}


# CK-40, second part: a fetch-log line dated before either reading


def test_a_line_dated_before_the_licence_was_read_in_full_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, LICENCE_READING, LICENCE_READING.replace("2031-04-20", "2031-05-03"))
    result = validate(root)
    assert refused(result) == {("CK-40", LOG, "fetch[1].at")}
    assert result.refusals[0].message == (
        "is dated before the register's licence was first read in full"
    )


def test_a_line_dated_before_the_terms_were_read_in_full_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, TERMS_READING, TERMS_READING.replace("2031-04-20", "2031-05-10"))
    result = validate(root)
    assert refused(result) == {("CK-40", LOG, "fetch[1].at")}
    assert result.refusals[0].message == (
        "is dated before the register's terms was first read in full"
    )


def test_a_line_dated_before_both_readings_is_refused_for_each(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, LICENCE_READING, LICENCE_READING.replace("2031-04-20", "2031-05-20"))
    change(root, INCIDENTS, TERMS_READING, TERMS_READING.replace("2031-04-20", "2031-05-20"))
    result = validate(root)
    assert [(r.check, r.field) for r in result.refusals] == [
        ("CK-40", "fetch[1].at"),
        ("CK-40", "fetch[1].at"),
        ("CK-40", "fetch[3].at"),
        ("CK-40", "fetch[3].at"),
    ]


def test_a_reading_and_a_fetch_on_one_day_pass(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, LICENCE_READING, LICENCE_READING.replace("2031-04-20", "2031-05-02"))
    assert validate(root).refusals == []


def test_the_first_reading_in_full_is_the_one_that_counts(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    again = LICENCE_READING.replace('"rd1"', '"rd3"').replace("2031-04-20", "2031-06-01")
    change(
        root,
        INCIDENTS,
        "\n[[series]]\nkey = \"all\"\n",
        f'\n{again}how = "full_text"\ncovered = "the whole licence text, a second time"\n'
        '\n[[series]]\nkey = "all"\n',
    )
    assert validate(root).refusals == []


def test_a_later_reading_of_extracts_does_not_move_the_day(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, OBSERVATORY, 'how = "full_text"', 'how = "extracts"')
    # The licence is then not read in full at all, which is the first part.
    assert refused(validate(root)) == {("CK-40", OBSERVATORY, "readings")}


def test_the_second_part_reads_a_register_that_is_no_longer_used_for_data(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    shutil.rmtree(root / "data" / "counts" / "example-observatory")
    change(root, OBSERVATORY, 'use = "data"', 'use = "linked_only"')
    assert validate(root).refusals == []
    change(root, OBSERVATORY, "on = 2031-04-21", "on = 2031-05-04")
    assert refused(validate(root)) == {("CK-40", LOG, "fetch[2].at")}


# CK-42: a count file and a line each name a register that exists, and a
# register used for data has a credit


def test_a_line_that_names_a_register_with_no_file_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, 'register = "example-incidents"', 'register = "example-archive"')
    result = validate(root)
    assert refused(result) == {("CK-42", LOG, "fetch[3].register")}
    assert result.refusals[0].message == (
        'names the register "example-archive", which has no file under `data/registers/`'
    )


def test_a_count_file_that_names_a_register_with_no_file_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    counts_changed(root, INCIDENT_COUNTS, 'register = "example-incidents"', 'register = "example-archive"')
    # The file then also names another register than its folder and its line do.
    assert refused(validate(root)) == {
        ("CK-42", INCIDENT_COUNTS, "register"),
        ("CK-47", INCIDENT_COUNTS, "register"),
    }


def test_a_register_whose_file_is_removed_leaves_its_counts_and_lines_refused(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    (root / OBSERVATORY).unlink()
    assert refused(validate(root)) == {
        ("CK-42", OBSERVATORY_COUNTS, "register"),
        ("CK-42", LOG, "fetch[2].register"),
        ("CK-42", LOG, "fetch[4].register"),
    }


def test_a_register_whose_file_cannot_be_read_still_exists(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    write(root, OBSERVATORY, 'key = "no closing quote\n')
    assert refused(validate(root)) == {("CK-27", OBSERVATORY, "-")}


@pytest.mark.parametrize("credit", ['""', '"  "'])
def test_a_register_used_for_data_with_an_empty_credit_is_refused(
    tmp_path: Path, credit: str
) -> None:
    root = copy_counts(tmp_path)
    change(
        root,
        OBSERVATORY,
        'credit = "Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0."',
        f"credit = {credit}",
    )
    result = validate(root)
    assert refused(result) == {("CK-42", OBSERVATORY, "credit")}
    assert result.refusals[0].message == "the register is used for data, and its credit is empty"


# CK-43: no data from a register that is not used for data


@pytest.mark.parametrize("use", ["linked_only", "left_out"])
def test_a_count_file_for_a_register_not_used_for_data_is_refused(tmp_path: Path, use: str) -> None:
    root = copy_counts(tmp_path)
    left = "\nleft_out_on = 2031-06-01" if use == "left_out" else ""
    change(root, OBSERVATORY, 'use = "data"', f'use = "{use}"{left}')
    result = validate(root)
    assert refused(result) == {("CK-43", OBSERVATORY_COUNTS, "register")}
    assert result.refusals[0].message == (
        f"the register's `use` is `{use}`, and a register that is not used for data has no "
        "count file"
    )


@pytest.mark.parametrize(
    ("left_out_on", "lines"),
    [
        ("2031-06-01", []),
        ("2031-05-18", []),
        ("2031-05-17", [4]),
        ("2031-05-10", [4]),
        ("2031-05-03", [2, 4]),
        ("2031-04-01", [2, 4]),
    ],
)
def test_a_line_on_or_after_the_day_a_register_was_left_out_is_refused(
    tmp_path: Path, left_out_on: str, lines: list[int]
) -> None:
    root = copy_counts(tmp_path)
    # A register that is left out has its count files removed from the working tree.
    shutil.rmtree(root / "data" / "counts" / "example-observatory")
    change(root, OBSERVATORY, 'use = "data"', f'use = "left_out"\nleft_out_on = {left_out_on}')
    assert refused(validate(root)) == {("CK-43", LOG, f"fetch[{n}].at") for n in lines}


def test_a_register_that_is_only_linked_has_no_day_to_compare_a_line_with(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    shutil.rmtree(root / "data" / "counts" / "example-observatory")
    change(root, OBSERVATORY, 'use = "data"', 'use = "linked_only"')
    assert validate(root).refusals == []


def test_a_register_left_out_with_no_date_is_refused_once_for_the_date(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    shutil.rmtree(root / "data" / "counts" / "example-observatory")
    change(root, OBSERVATORY, 'use = "data"', 'use = "left_out"')
    assert refused(validate(root)) == {("CK-39", OBSERVATORY, "left_out_on")}


# Two fetches of one register on one day
#
# Until the correction after step E5, CK-44 refused two lines of the log for
# one register less than 24 hours apart. The owner removed that limit, and the
# check was withdrawn. The tests below are the cases that CK-44 refused: no
# check refuses them now.
#
# A test that moves a line's `at` earlier moves its `robots_at` with it. Since
# the correction after step E4, CK-45 refuses a line whose robots files are
# read after its fetch.


def moved(root: Path, line: int, old_at: str, new_at: str, old_robots_at: str) -> None:
    """Move one line's fetch to another time, with its robots files read two
    seconds before it."""
    change_line(root, line, f"at = {old_at}\n", f"at = {new_at}\n")
    when = datetime.datetime.fromisoformat(new_at.replace("Z", "+00:00"))
    before = (when - datetime.timedelta(seconds=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    change_line(root, line, f"robots_at = {old_robots_at}", f"robots_at = {before}")


@pytest.mark.parametrize(
    "at",
    [
        "2031-05-03T06:09:59Z",
        "2031-05-03T06:10:00Z",
        "2031-05-02T06:10:00Z",
        "2031-05-02T06:10:01Z",
        "2031-05-02T18:10:00Z",
        # Twelve hours before the first line, which CK-44 refused wherever it stood.
        "2031-05-01T18:10:00Z",
    ],
)
def test_a_second_line_for_one_register_inside_24_hours_is_not_refused(
    tmp_path: Path, at: str
) -> None:
    root = copy_counts(tmp_path)
    moved(root, 3, "2031-05-16T06:10:00Z", at, "2031-05-16T06:09:57Z")
    assert validate(root).refusals == []


def test_lines_for_two_registers_may_be_close_together(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, "at = 2031-05-16T06:10:00Z", "at = 2031-05-17T06:10:05Z")
    assert validate(root).refusals == []


def test_many_lines_for_one_register_on_one_day_are_not_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    text = (root / LOG).read_text(encoding="utf-8")
    extra = (
        "\n[[fetch]]\nn = 5\nregister = \"example-incidents\"\nat = 2031-05-16T12:00:00Z\n"
        "robots_at = 2031-05-16T11:59:58Z\nrobots_hosts = [\"register.example\"]\n"
        "robots_unread = []\nrobots_absent = []\nrobots_allows = false\naddresses = []\n"
        "\n[[fetch]]\nn = 6\nregister = \"example-incidents\"\nat = 2031-05-16T20:00:00Z\n"
        "robots_at = 2031-05-16T19:59:58Z\nrobots_hosts = [\"register.example\"]\n"
        "robots_unread = []\nrobots_absent = []\nrobots_allows = false\naddresses = []\n"
    )
    write(root, LOG, text + extra)
    assert validate(root).refusals == []


# The second form of a count file's name
#
# Since the correction after step E5, a later fetch of one register on the
# same day writes `<date>-2.toml`, then `<date>-3.toml`, and so on. CK-27
# holds the date in the name to the file's `fetched`, as before, and the
# number to the form the spec gives: a hyphen, and a number from 2 with no
# leading zero.

SECOND_COUNTS = "data/counts/example-incidents/2031-05-02-2.toml"
# The second line of a register on the first count file's day, which wrote the
# second count file. Its hash is put in by `rehash`.
SECOND_LINE = (
    '\n[[fetch]]\nn = 5\nregister = "example-incidents"\nat = 2031-05-02T18:10:00Z\n'
    'robots_at = 2031-05-02T18:09:58Z\nrobots_hosts = ["register.example"]\n'
    "robots_unread = []\nrobots_absent = []\nrobots_allows = true\n"
    'addresses = ["https://register.example/data/incidents.csv"]\n'
    "copy_bytes = 48214\n"
    'copy_sha256 = "1123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"\n'
    'counts_file = "counts/example-incidents/2031-05-02-2.toml"\n'
    'counts_sha256 = "0000000000000000000000000000000000000000000000000000000000000000"\n'
)


def with_a_second_count_file_of_the_day(root: Path, *, logged: bool = True) -> None:
    """Add a second fetch of the first register on the day of its first count
    file: a count file named for it, and, unless `logged` is false, its line."""
    text = (root / INCIDENT_COUNTS).read_text(encoding="utf-8")
    second = text.replace("copy_bytes = 48213", "copy_bytes = 48214").replace(
        "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        "1123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
    ).replace('"2031-05" = 1\n', '"2031-05" = 2\n')
    assert second.count("48214") == 1 and '"2031-05" = 2' in second
    write(root, SECOND_COUNTS, second)
    if logged:
        log = (root / LOG).read_text(encoding="utf-8")
        write(root, LOG, log + SECOND_LINE)
        rehash(root, SECOND_COUNTS)


def test_two_count_files_of_one_register_on_one_day_pass(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    before = (root / INCIDENT_COUNTS).read_bytes()
    with_a_second_count_file_of_the_day(root)
    assert validate(root).refusals == []
    # The first count file of the day is as it was.
    assert (root / INCIDENT_COUNTS).read_bytes() == before
    second = tomllib.loads((root / SECOND_COUNTS).read_text(encoding="utf-8"))
    first = tomllib.loads(before.decode("utf-8"))
    assert second["fetched"] == first["fetched"] == datetime.date(2031, 5, 2)
    assert second["series"]["all"]["2031-05"] != first["series"]["all"]["2031-05"]


def test_a_second_count_file_of_the_day_with_no_line_in_the_log_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    with_a_second_count_file_of_the_day(root, logged=False)
    result = validate(root)
    assert refused(result) == {("CK-47", SECOND_COUNTS, "-")}
    assert result.refusals[0].message == "no line of the fetch log names this count file"


def test_a_second_count_file_of_the_day_changed_by_hand_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    with_a_second_count_file_of_the_day(root)
    change(root, SECOND_COUNTS, '"2031-05" = 2\n', '"2031-05" = 3\n')
    assert refused(validate(root)) == {("CK-47", SECOND_COUNTS, "-")}


@pytest.mark.parametrize(
    "name",
    ["2031-05-02-2.toml", "2031-05-02-3.toml", "2031-05-02-9.toml", "2031-05-02-10.toml", "2031-05-02-123.toml"],
)
def test_a_count_file_named_for_a_later_fetch_of_its_day_passes(tmp_path: Path, name: str) -> None:
    root = copy_counts(tmp_path)
    renamed = f"data/counts/example-incidents/{name}"
    shutil.move(root / INCIDENT_COUNTS, root / renamed)
    change_line(root, 1, "counts/example-incidents/2031-05-02.toml", renamed.removeprefix("data/"))
    assert validate(root).refusals == []


@pytest.mark.parametrize(
    "name",
    [
        # A number below 2: the first fetch of a day has no number.
        "2031-05-02-1.toml",
        "2031-05-02-0.toml",
        # A number with a leading zero.
        "2031-05-02-02.toml",
        "2031-05-02-010.toml",
        # Something else after the date.
        "2031-05-02-x.toml",
        "2031-05-02-.toml",
        "2031-05-02-2-2.toml",
        "2031-05-02_2.toml",
        "2031-05-02 2.toml",
        "2031-05-02-+2.toml",
        "2031-05-02-2a.toml",
        # Another day than the file's `fetched`, with or without a number.
        "2031-05-03.toml",
        "2031-05-03-2.toml",
        "2031-05-01-2.toml",
        # Digits that are not ASCII digits.
        "2031-05-02-٢.toml",
    ],
)
def test_a_count_file_whose_name_is_not_its_date_and_a_number_from_2_is_refused(
    tmp_path: Path, name: str
) -> None:
    root = copy_counts(tmp_path)
    renamed = f"data/counts/example-incidents/{name}"
    shutil.move(root / INCIDENT_COUNTS, root / renamed)
    change_line(root, 1, "counts/example-incidents/2031-05-02.toml", renamed.removeprefix("data/"))
    result = validate(root)
    assert refused(result) == {("CK-27", renamed, "fetched")}
    assert result.refusals[0].message == (
        "the file's name is not this date followed by `.toml`, or by a hyphen, a number from 2 "
        "and `.toml`"
    )


def test_the_names_of_count_files_are_written_and_read_back_in_one_form() -> None:
    day = datetime.date(2031, 5, 2)
    assert formats.counts_name(day) == "2031-05-02.toml"
    assert formats.counts_name(day, 1) == "2031-05-02.toml"
    assert formats.counts_name(day, 2) == "2031-05-02-2.toml"
    assert formats.counts_name(day, 10) == "2031-05-02-10.toml"
    for wrong in (0, -1, True, 2.0, "2"):
        with pytest.raises(ValueError):
            formats.counts_name(day, wrong)  # type: ignore[arg-type]
    for number in range(1, 25):
        assert formats.counts_order(formats.counts_name(day, number)) == ("2031-05-02", number)
    assert formats.counts_order("2031-05-02.toml") == ("2031-05-02", 1)
    assert formats.counts_order("2031-05-02-11.toml") == ("2031-05-02", 11)
    for name in ("2031-05-02", "2031-05-02.json", "2031-05-02-1.toml", "2031-05-02-01.toml", "notes.toml"):
        assert formats.counts_order(name) is None, name


def test_the_latest_count_file_is_the_last_by_date_and_by_number_and_not_by_text() -> None:
    written = [
        "2031-05-02.toml",
        "2031-05-02-2.toml",
        "2031-05-02-3.toml",
        "2031-05-02-10.toml",
        "2031-05-16.toml",
        "2031-05-16-2.toml",
    ]
    shuffled = [written[i] for i in (4, 0, 3, 5, 2, 1)]
    assert sorted(shuffled, key=formats.counts_order) == written
    assert max(shuffled, key=formats.counts_order) == "2031-05-16-2.toml"
    # Sorted as text, the names fall in another order, and the last is not the latest.
    assert sorted(written) != written
    assert sorted(written)[-1] == "2031-05-16.toml"


def test_the_specs_own_count_files_are_named_as_the_first_fetch_of_their_day() -> None:
    for line in fetch_log_example():
        if "counts_file" in line:
            name = line["counts_file"].rsplit("/", 1)[-1]
            assert formats.counts_order(name) == (line["at"].date().isoformat(), 1), name


# CK-45: a fetch was allowed


def test_a_line_that_fetched_although_its_robots_check_did_not_allow_it_is_refused(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    change_line(
        root, 3, "addresses = []", 'addresses = ["https://register.example/data/incidents.csv"]'
    )
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[3].addresses")}
    assert result.refusals[0].message == (
        "names an address as fetched, and the line's robots check did not allow the fetch"
    )


@pytest.mark.parametrize(
    ("added", "field"),
    [
        ("copy_bytes = 48213", "copy_bytes"),
        ('copy_sha256 = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"', "copy_sha256"),
        ('counts_file = "counts/example-incidents/2031-05-16.toml"', "counts_file"),
        ('counts_sha256 = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"', "counts_sha256"),
    ],
)
def test_a_line_that_was_not_allowed_says_nothing_of_a_copy_or_a_count_file(
    tmp_path: Path, added: str, field: str
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, "addresses = []", f"addresses = []\n{added}")
    assert refused(validate(root)) == {("CK-45", LOG, f"fetch[3].{field}")}


def test_a_line_whose_robots_check_missed_a_host_of_the_data_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 2, 'robots_hosts = ["data.observatory.example"]', 'robots_hosts = ["observatory.example"]')
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[2].robots_hosts")}
    assert result.refusals[0].message == (
        "the robots check did not cover the host of every address in the register's `data_urls`"
    )


def test_a_register_with_data_on_two_hosts_needs_both_in_every_line(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(
        root,
        INCIDENTS,
        'data_urls = ["https://register.example/data/incidents.csv"]',
        'data_urls = ["https://register.example/data/incidents.csv", '
        '"https://files.register.example/data/more.csv"]',
    )
    assert refused(validate(root)) == {
        ("CK-45", LOG, "fetch[1].robots_hosts"),
        ("CK-45", LOG, "fetch[3].robots_hosts"),
    }
    for line in (1, 3):
        change_line(
            root,
            line,
            'robots_hosts = ["register.example"]',
            'robots_hosts = ["register.example", "files.register.example"]',
        )
    assert validate(root).refusals == []


def test_a_host_is_read_from_an_address_whatever_its_case_and_with_its_port(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENTS, "https://register.example/data/incidents.csv", "https://Register.Example:8443/data/incidents.csv")
    change_line(root, 1, "https://register.example/data/incidents.csv", "https://Register.Example:8443/data/incidents.csv")
    assert refused(validate(root)) == {
        ("CK-45", LOG, "fetch[1].robots_hosts"),
        ("CK-45", LOG, "fetch[3].robots_hosts"),
    }
    for line in (1, 3):
        change_line(root, line, 'robots_hosts = ["register.example"]', 'robots_hosts = ["register.example:8443"]')
    assert validate(root).refusals == []


def test_a_robots_check_may_cover_a_host_more_than_the_data_needs(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, 'robots_hosts = ["register.example"]', 'robots_hosts = ["register.example", "files.register.example"]')
    assert validate(root).refusals == []


@pytest.mark.parametrize("line", ["fetch_allowed = false\n", ""])
def test_every_line_for_a_register_that_does_not_allow_fetching_is_refused(
    tmp_path: Path, line: str
) -> None:
    root = copy_counts(tmp_path)
    shutil.rmtree(root / "data" / "counts" / "example-observatory")
    # A register that is only linked need not say whether fetching is allowed.
    change(root, OBSERVATORY, 'use = "data"', 'use = "linked_only"')
    change(root, OBSERVATORY, "fetch_allowed = true\n", line)
    result = validate(root)
    assert refused(result) == {
        ("CK-45", LOG, "fetch[2].register"),
        ("CK-45", LOG, "fetch[4].register"),
    }
    assert result.refusals[0].message == "the register's file does not say `fetch_allowed = true`"


def test_an_address_that_is_not_one_of_the_registers_data_addresses_is_refused(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 1, "data/incidents.csv", "data/other.csv")
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[1].addresses[1]")}
    assert result.refusals[0].message == "is not one of the register's `data_urls`"
    # The refusal does not repeat the address.
    assert "register.example" not in result.refusals[0].line()


def test_a_line_may_name_fewer_addresses_than_the_register_has(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(
        root,
        INCIDENTS,
        'data_urls = ["https://register.example/data/incidents.csv"]',
        'data_urls = ["https://register.example/data/incidents.csv", '
        '"https://register.example/data/more.csv"]',
    )
    assert validate(root).refusals == []


def test_a_line_with_an_unread_robots_file_that_says_the_fetch_was_allowed_is_refused(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 4, "robots_allows = false", "robots_allows = true")
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[4].robots_allows")}
    assert result.refusals[0].message == (
        "says the robots files allowed the fetch, and the line names a host whose robots "
        "file could not be read"
    )


def test_an_unread_host_that_is_not_among_the_hosts_asked_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 4, 'robots_unread = ["data.observatory.example"]', 'robots_unread = ["data.observatory.example", "observatory.example"]')
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[4].robots_unread[2]")}
    assert result.refusals[0].message == "names a host that is not among the line's `robots_hosts`"


# CK-45, since 2026-11-23, after step E3: a host that has no robots file


def add_the_specs_fifth_line(root: Path) -> None:
    """Add to a copy the fifth line of the spec's log and the count file it
    names, each word for word as the spec gives it."""
    blocks = toml_blocks(read_document("SPEC.md"))
    (counts,) = [block for block in blocks if "fetched = 2031-05-31\n" in block]
    write(root, LATER_COUNTS, counts)
    (log,) = [block for block in blocks if "[[fetch]]\n" in block]
    fifth = log[log.index("[[fetch]]\nn = 5\n") :]
    path = root / LOG
    path.write_text(path.read_text(encoding="utf-8") + "\n" + fifth, encoding="utf-8", newline="\n")


def test_a_line_that_went_on_for_a_host_with_no_robots_file_is_not_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    add_the_specs_fifth_line(root)
    log = tomllib.loads((root / LOG).read_text(encoding="utf-8"))
    assert log["fetch"] == fetch_log_example()
    fifth = log["fetch"][4]
    assert fifth["robots_absent"] == fifth["robots_hosts"] == ["data.observatory.example"]
    assert (fifth["robots_unread"], fifth["robots_allows"]) == ([], True)
    held = tomllib.loads((root / LATER_COUNTS).read_text(encoding="utf-8"))
    assert fifth["counts_sha256"] == content_hash(held)
    result = validate(root)
    # The six files of the good fixture, and the one more count file.
    assert result.refusals == [] and result.files == 7


def test_an_absent_host_that_is_not_among_the_hosts_asked_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, "robots_absent = []", 'robots_absent = ["files.register.example"]')
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[3].robots_absent[1]")}
    assert result.refusals[0].message == "names a host that is not among the line's `robots_hosts`"


def test_a_host_named_both_as_absent_and_as_unread_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 4, "robots_absent = []", 'robots_absent = ["data.observatory.example"]')
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[4].robots_absent[1]")}
    assert result.refusals[0].message == (
        "names a host that the line also names under `robots_unread`: a host cannot both "
        "have no robots file and have one that could not be read"
    )
    # The refusal does not repeat the host.
    assert "observatory.example" not in result.refusals[0].line()


def test_each_fault_in_the_list_of_absent_hosts_is_refused_once(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(
        root,
        4,
        "robots_absent = []",
        'robots_absent = ["data.observatory.example", "observatory.example"]',
    )
    assert [(r.field, r.message.split(":")[0]) for r in validate(root).refusals] == [
        ("fetch[4].robots_absent[1]", "names a host that the line also names under `robots_unread`"),
        ("fetch[4].robots_absent[2]", "names a host that is not among the line's `robots_hosts`"),
    ]


def test_a_host_with_no_robots_file_does_not_excuse_one_that_could_not_be_read(
    tmp_path: Path,
) -> None:
    # Two hosts were asked. One has no robots file, and the other's could not
    # be read. The line may say so, and it must still say the fetch stopped.
    root = copy_counts(tmp_path)
    change_line(
        root,
        4,
        'robots_hosts = ["data.observatory.example"]',
        'robots_hosts = ["data.observatory.example", "files.observatory.example"]',
    )
    change_line(root, 4, "robots_absent = []", 'robots_absent = ["files.observatory.example"]')
    assert validate(root).refusals == []
    change_line(root, 4, "robots_allows = false", "robots_allows = true")
    assert refused(validate(root)) == {("CK-45", LOG, "fetch[4].robots_allows")}


def test_a_line_that_stopped_although_its_only_host_has_no_robots_file_is_refused(
    tmp_path: Path,
) -> None:
    # The line says its robots check did not allow the fetch, and that the one
    # host it asked has no robots file. So no robots file can have forbidden
    # the fetch. Until the correction after step E4, no check refused such a
    # line, and this test held that it passed.
    root = copy_counts(tmp_path)
    change_line(root, 3, "robots_absent = []", 'robots_absent = ["register.example"]')
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[3].robots_allows")}
    assert result.refusals[0].message == (
        "says the robots files did not allow the fetch, and every host the line names has no "
        "robots file: no robots file was read, so none could forbid the fetch"
    )
    # The refusal does not repeat the host.
    assert "register.example" not in result.refusals[0].line()


def test_a_line_that_stopped_with_every_one_of_several_hosts_absent_is_refused(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    hosts = '["register.example", "files.register.example"]'
    change_line(root, 3, 'robots_hosts = ["register.example"]', f"robots_hosts = {hosts}")
    change_line(root, 3, "robots_absent = []", f"robots_absent = {hosts}")
    assert refused(validate(root)) == {("CK-45", LOG, "fetch[3].robots_allows")}
    # With one host whose robots file was read, the line may say it stopped:
    # that file may have forbidden the fetch.
    change_line(root, 3, f"robots_absent = {hosts}", 'robots_absent = ["files.register.example"]')
    assert validate(root).refusals == []


def test_a_line_that_went_on_with_every_host_absent_is_not_refused_for_that(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    add_the_specs_fifth_line(root)
    # The spec's fifth line: every host has no robots file, and the fetch went on.
    assert validate(root).refusals == []


# CK-45, since 2026-11-23, after step E4: the order of the log, and when its
# robots files were read


def test_a_number_that_repeats_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 4, "n = 4\n", "n = 3\n")
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[4].n")}
    assert result.refusals[0].message == (
        "is not this line's place in the log: the lines are numbered 1, 2, 3, with no gap and "
        "no repeat"
    )


@pytest.mark.parametrize(
    ("numbers", "fields"),
    [
        ((1, 2, 3, 4), []),
        ((1, 2, 4, 5), ["fetch[3].n", "fetch[4].n"]),
        ((2, 3, 4, 5), ["fetch[1].n", "fetch[2].n", "fetch[3].n", "fetch[4].n"]),
        ((1, 1, 2, 3), ["fetch[2].n", "fetch[3].n", "fetch[4].n"]),
        ((1, 3, 2, 4), ["fetch[2].n", "fetch[3].n"]),
        ((1, 2, 3, 3), ["fetch[4].n"]),
        ((4, 3, 2, 1), ["fetch[1].n", "fetch[2].n", "fetch[3].n", "fetch[4].n"]),
    ],
    ids=["in order", "a gap", "not from 1", "a repeat early", "two swapped", "a repeat last", "backwards"],
)
def test_the_lines_are_numbered_1_2_3_with_no_gap_and_no_repeat(
    tmp_path: Path, numbers: tuple[int, ...], fields: list[str]
) -> None:
    root = copy_counts(tmp_path)
    # The numbers are rewritten in one pass, in the order the lines stand.
    opening = "[[fetch]]\nn = "
    parts = (root / LOG).read_text(encoding="utf-8").split(opening)
    assert len(parts) == len(numbers) + 1
    for place, number in enumerate(numbers, start=1):
        parts[place] = str(number) + parts[place][parts[place].index("\n") :]
    write(root, LOG, opening.join(parts))
    log = tomllib.loads((root / LOG).read_text(encoding="utf-8"))
    assert tuple(line["n"] for line in log["fetch"]) == numbers
    assert [(r.check, r.field) for r in validate(root).refusals] == [("CK-45", f) for f in fields]


def test_a_number_that_is_not_a_whole_number_from_1_is_refused_once(tmp_path: Path) -> None:
    # It is CK-27's, and CK-45 says nothing of it.
    root = copy_counts(tmp_path)
    change_line(root, 4, "n = 4\n", "n = 0\n")
    assert refused(validate(root)) == {("CK-27", LOG, "fetch[4].n")}


def test_a_line_whose_robots_files_were_read_after_its_fetch_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, "robots_at = 2031-05-16T06:09:57Z", "robots_at = 2031-05-16T06:10:01Z")
    result = validate(root)
    assert refused(result) == {("CK-45", LOG, "fetch[3].robots_at")}
    assert result.refusals[0].message == (
        "is after the line's `at`: the robots files are read before the fetch"
    )


@pytest.mark.parametrize(
    "robots_at",
    ["2031-05-16T06:10:00Z", "2031-05-16T06:09:59Z", "2031-05-15T06:10:00Z"],
    ids=["at the same moment", "a second before", "a day before"],
)
def test_a_line_whose_robots_files_were_read_at_or_before_its_fetch_passes(
    tmp_path: Path, robots_at: str
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 3, "robots_at = 2031-05-16T06:09:57Z", f"robots_at = {robots_at}")
    assert validate(root).refusals == []


def test_a_line_dated_after_the_day_the_validator_runs_is_not_refused(tmp_path: Path) -> None:
    # The brief of the correction after step E4 asked for this refusal too. It
    # is not built. Every fixture and planted example is set in 2031, and the
    # validator has no `--today`, so the refusal would refuse them all on the
    # day it runs. The report of that correction puts this to the owner.
    root = copy_counts(tmp_path)
    assert validate(root).refusals == []
    today = datetime.datetime.now(datetime.timezone.utc)
    log = tomllib.loads((root / LOG).read_text(encoding="utf-8"))
    assert all(line["at"] > today for line in log["fetch"])


def test_a_line_that_was_allowed_and_fetched_nothing_is_not_refused(tmp_path: Path) -> None:
    # The spec does not say what the log holds when the robots files allowed
    # the fetch and the address itself could not be fetched. No check refuses
    # such a line, and the fetch command writes one.
    root = copy_counts(tmp_path)
    change_line(root, 3, "robots_allows = false", "robots_allows = true")
    assert validate(root).refusals == []


# CK-47: a count file is as the fetch command wrote it


def test_a_count_file_changed_by_hand_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENT_COUNTS, '"2031-03" = 17', '"2031-03" = 71')
    result = validate(root)
    assert refused(result) == {("CK-47", INCIDENT_COUNTS, "-")}
    assert result.refusals[0].message == (
        "its content hash is not the one its line of the fetch log records: the file was "
        "made or changed by hand"
    )


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("copy_bytes = 48213", "copy_bytes = 48214"),
        ('complete_through = "2031-04"', 'complete_through = "2031-03"'),
        ('"2031-05" = 0\n', '"2031-05" = 0\n"2031-06" = 0\n'),
        ('"2031-05" = 1\n', ""),
        ("0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef", "1123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"),
    ],
)
def test_any_change_to_a_count_files_content_is_refused(tmp_path: Path, old: str, new: str) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENT_COUNTS, old, new)
    assert refused(validate(root)) == {("CK-47", INCIDENT_COUNTS, "-")}


def test_a_change_to_a_count_files_comments_or_layout_is_not_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change(root, INCIDENT_COUNTS, "[series.all]", "# A comment added by hand.\n\n[series.all]")
    assert validate(root).refusals == []


def test_a_count_file_with_no_line_in_the_fetch_log_is_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    text = (root / INCIDENT_COUNTS).read_text(encoding="utf-8")
    made = "data/counts/example-incidents/2031-05-20.toml"
    write(root, made, text.replace("fetched = 2031-05-02", "fetched = 2031-05-20"))
    result = validate(root)
    assert refused(result) == {("CK-47", made, "-")}
    assert result.refusals[0].message == "no line of the fetch log names this count file"


def test_every_count_file_is_refused_when_there_is_no_fetch_log(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    (root / LOG).unlink()
    assert refused(validate(root)) == {
        ("CK-47", INCIDENT_COUNTS, "-"),
        ("CK-47", OBSERVATORY_COUNTS, "-"),
    }


def test_a_line_that_records_no_hash_for_its_count_file_leaves_the_file_refused(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 1, 'counts_sha256 = "2f10cb5fb496cf6a2803e790df45cab3944408ecccbd166118b40b56d21f5677"\n', "")
    assert refused(validate(root)) == {("CK-47", INCIDENT_COUNTS, "-")}


def test_a_hash_changed_in_the_log_leaves_the_count_file_refused(tmp_path: Path) -> None:
    root = copy_counts(tmp_path)
    change_line(root, 1, "2f10cb5f", "3f10cb5f")
    assert refused(validate(root)) == {("CK-47", INCIDENT_COUNTS, "-")}


def test_a_count_file_in_another_registers_folder_names_more_than_one_register(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    moved = "data/counts/example-observatory/2031-05-02.toml"
    shutil.move(root / INCIDENT_COUNTS, root / moved)
    change_line(root, 1, "counts/example-incidents/2031-05-02.toml", "counts/example-observatory/2031-05-02.toml")
    result = validate(root)
    assert refused(result) == {("CK-47", moved, "register")}
    assert result.refusals[0].message == (
        "the file names one register, and the folder it is in names another"
    )


def test_a_count_file_whose_line_is_for_another_register_names_more_than_one(
    tmp_path: Path,
) -> None:
    root = copy_counts(tmp_path)
    # The first line is given to the other register, with that register's host and address.
    change_line(root, 1, 'register = "example-incidents"', 'register = "example-observatory"')
    change_line(root, 1, 'robots_hosts = ["register.example"]', 'robots_hosts = ["data.observatory.example"]')
    change_line(root, 1, "https://register.example/data/incidents.csv", "https://data.observatory.example/list.json")
    result = validate(root)
    assert refused(result) == {("CK-47", INCIDENT_COUNTS, "register")}
    assert result.refusals[0].message == (
        "the file names one register, and its line of the fetch log names another"
    )


def test_a_line_may_name_a_count_file_that_is_no_longer_there(tmp_path: Path) -> None:
    # A register that asks to be left out has its count files removed. Its
    # earlier lines stay in the log.
    root = copy_counts(tmp_path)
    (root / OBSERVATORY_COUNTS).unlink()
    assert validate(root).refusals == []
