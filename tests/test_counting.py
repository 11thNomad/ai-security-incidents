"""Check the parts of the fetch command that touch no network: counting a
copy by series and by month, writing a count file, and writing a line of the
fetch log.

Every copy here is invented and is written in this file. Its dates are in
2031, apart from a few that are wrong on purpose. The tests run offline and
make no model calls.

Written by an AI builder session (Claude) in step E3. The correction after
step E4 added the tests of a JSON copy whose items sit under a key.
"""

from __future__ import annotations

import datetime
import json
import tomllib

import pytest

from fleetrecord import counts, fetchlog, tomltext
from fleetrecord.counts import Uncountable
from fleetrecord.hashing import content_hash
from support import GOOD, INCIDENT_COUNTS, LOG
from test_spec import count_examples, fetch_log_example, register_examples

UTC = datetime.timezone.utc
FETCHED = datetime.date(2031, 5, 2)

# The two series of the first invented register in the spec.
SERIES = [
    {"key": "all", "date_field": "reported", "where": []},
    {"key": "ai-agent", "date_field": "reported", "where": [{"field": "tags", "equals": "AI agent"}]},
]

COPY = """\
id,reported,tags,title
1,2031-01-14,phishing,An invented incident
2,2031-02-03,AI agent,Another invented incident
3,2031-02-20,phishing,"An invented incident, with a comma"
4,2031-04-30,AI agent,An invented incident at the end of a month
5,2031-05-01,phishing,An invented incident in the month of the fetch
"""


def counted(copy: str | bytes, series: list[dict] = SERIES, data_format: str = "csv") -> dict:
    raw = copy.encode("utf-8") if isinstance(copy, str) else copy
    return counts.count_file("example-incidents", series, data_format, raw, "0" * 64, FETCHED)


# Reading a date


@pytest.mark.parametrize(
    ("value", "month"),
    [
        ("2031-04-30", "2031-04"),
        (" 2031-04-30 ", "2031-04"),
        ("2031-04-30T23:59:59Z", "2031-04"),
        ("2031-04-30T23:59:59+02:00", "2031-04"),
        ("2031-04-30 23:59", "2031-04"),
        ("2032-02-29", "2032-02"),
        ("0999-12-31", "0999-12"),
    ],
)
def test_the_month_of_a_date_is_read_as_the_register_wrote_it(value: str, month: str) -> None:
    assert counts.month_of(value) == month


@pytest.mark.parametrize(
    "value",
    [
        "",
        "2031-04",
        "2031-4-30",
        "30/04/2031",
        "04/30/2031",
        "30 April 2031",
        "April 2031",
        "2031-02-30",
        "2031-13-01",
        "2031-00-10",
        "0000-01-01",
        "20310430",
        "2031-04-30x",
        "x2031-04-30",
        "2031-04-30\n2031-05-01",
        None,
        20310430,
        ["2031-04-30"],
        datetime.date(2031, 4, 30),
    ],
)
def test_a_value_that_is_not_a_plain_date_gives_no_month(value: object) -> None:
    assert counts.month_of(value) is None


def test_months_run_in_order_across_a_year_end() -> None:
    assert counts.months_from("2030-11", "2031-02") == ["2030-11", "2030-12", "2031-01", "2031-02"]
    assert counts.months_from("2031-05", "2031-05") == ["2031-05"]
    assert counts.months_from("2031-06", "2031-05") == []
    assert counts.month_before("2031-01") == "2030-12"
    assert counts.month_before("2031-05") == "2031-04"


# Counting


def test_a_copy_is_counted_by_series_and_by_month() -> None:
    content = counted(COPY)
    assert content == {
        "register": "example-incidents",
        "fetched": FETCHED,
        "bucket": "month",
        "complete_through": "2031-04",
        "copy_bytes": len(COPY.encode("utf-8")),
        "copy_sha256": "0" * 64,
        "series": {
            "all": {"2031-01": 1, "2031-02": 2, "2031-03": 0, "2031-04": 1, "2031-05": 1},
            "ai-agent": {"2031-01": 0, "2031-02": 1, "2031-03": 0, "2031-04": 1, "2031-05": 0},
        },
    }


def test_the_size_of_a_copy_is_its_bytes_and_not_its_characters() -> None:
    copy = "id,reported,tags,title\n1,2031-04-01,AI agent,An invented café\n"
    raw = copy.encode("utf-8")
    assert len(raw) == len(copy) + 1
    assert counted(raw)["copy_bytes"] == len(raw)


def test_every_series_is_written_over_the_same_months_with_zero_where_it_counts_nothing() -> None:
    by_series = counted(COPY)["series"]
    assert list(by_series) == ["all", "ai-agent"]
    assert list(by_series["all"]) == list(by_series["ai-agent"])
    # The series that counts nothing in January still has January, as 0.
    assert by_series["ai-agent"]["2031-01"] == 0


def test_the_last_complete_month_is_the_one_before_the_fetch() -> None:
    for day, complete in (
        (datetime.date(2031, 5, 1), "2031-04"),
        (datetime.date(2031, 5, 31), "2031-04"),
        (datetime.date(2031, 1, 1), "2030-12"),
        (datetime.date(2031, 3, 15), "2031-02"),
    ):
        content = counts.count_file("r", SERIES, "csv", COPY.encode(), "0" * 64, day)
        assert content["complete_through"] == complete
        # The last complete month and the month of the fetch are both written.
        months = list(content["series"]["all"])
        assert complete in months and f"{day.year:04d}-{day.month:02d}" in months


def test_a_copy_with_no_item_gives_zero_for_the_two_months_around_the_fetch() -> None:
    by_series = counted("id,reported,tags,title\n")["series"]
    assert by_series == {
        "all": {"2031-04": 0, "2031-05": 0},
        "ai-agent": {"2031-04": 0, "2031-05": 0},
    }


def test_an_item_dated_after_the_fetch_is_counted_in_its_own_month() -> None:
    later = COPY + "6,2031-07-04,phishing,An invented incident dated ahead\n"
    months = counted(later)["series"]["all"]
    assert list(months)[-3:] == ["2031-05", "2031-06", "2031-07"]
    assert (months["2031-06"], months["2031-07"]) == (0, 1)


def test_a_register_with_no_series_gives_a_count_file_with_none() -> None:
    assert counted(COPY, series=[])["series"] == {}


def test_each_series_is_dated_by_its_own_field() -> None:
    series = [
        {"key": "by-report", "date_field": "reported", "where": []},
        {"key": "by-fix", "date_field": "fixed", "where": []},
    ]
    copy = "reported,fixed\n2031-01-05,2031-03-09\n2031-02-01,2031-03-20\n"
    assert counted(copy, series)["series"] == {
        "by-report": {"2031-01": 1, "2031-02": 1, "2031-03": 0, "2031-04": 0, "2031-05": 0},
        "by-fix": {"2031-01": 0, "2031-02": 0, "2031-03": 2, "2031-04": 0, "2031-05": 0},
    }


def test_every_condition_of_a_series_must_be_met() -> None:
    series = [
        {
            "key": "both",
            "date_field": "reported",
            "where": [{"field": "tags", "equals": "AI agent"}, {"field": "kind", "equals": "x"}],
        }
    ]
    copy = "reported,tags,kind\n2031-04-01,AI agent,x\n2031-04-02,AI agent,y\n2031-04-03,other,x\n"
    assert counted(copy, series)["series"]["both"]["2031-04"] == 1


@pytest.mark.parametrize("cell", ["ai agent", "AI agent ", " AI agent", "AI agent; phishing", "AI  agent", ""])
def test_a_condition_is_met_only_by_exactly_the_text_it_names(cell: str) -> None:
    copy = f'id,reported,tags,title\n1,2031-04-01,"{cell}",Invented\n'
    by_series = counted(copy)["series"]
    assert by_series["all"]["2031-04"] == 1
    assert by_series["ai-agent"]["2031-04"] == 0


# Reading a CSV copy


def test_a_csv_copy_is_read_with_its_marks_quotes_and_line_ends() -> None:
    marked = b"\xef\xbb\xbf" + COPY.replace("\n", "\r\n").encode("utf-8")
    assert counted(marked)["series"] == counted(COPY)["series"]
    blank = COPY.replace("3,2031-02-20", "\n3,2031-02-20") + "\n\n"
    assert counted(blank)["series"] == counted(COPY)["series"]
    quoted = 'id,reported,tags,title\n1,2031-04-01,AI agent,"Two\nlines, and a ""quote"""\n'
    assert counted(quoted)["series"]["ai-agent"]["2031-04"] == 1


@pytest.mark.parametrize(
    ("copy", "reason"),
    [
        (b"", "the copy has no header row"),
        (b"\n\n", "the copy has no header row"),
        ("café,reported\n".encode("latin-1"), "the copy is not UTF-8"),
        (b"id,reported,tags,id\n", "the copy's header row names one field twice"),
        (b"id,reported,title\n1,2031-04-01,x\n", 'the copy has no field named "tags"'),
        (b"id,tags,title\n1,AI agent,x\n", 'the copy has no field named "reported"'),
        (b"id,reported,tags,title\n1,2031-04-01,AI agent\n", "row 2 of the copy has 3 fields, and the header row has 4"),
        (b"id,reported,tags,title\n1,2031-04-01,a,b\n2,2031-04-02,a,b,c\n", "row 3 of the copy has 5 fields, and the header row has 4"),
        (b'id,reported,tags,title\n1,2031-04-01,"open quote,x\n', "the copy cannot be read as CSV"),
        (b"id,reported,tags,title\n1,April 2031,x,y\n", 'item 1 of the copy has no date the command can read in the field "reported"'),
        (b"id,reported,tags,title\n1,2031-04-01,x,y\n2,,x,y\n", 'item 2 of the copy has no date the command can read in the field "reported"'),
    ],
)
def test_a_csv_copy_that_cannot_be_counted_is_refused(copy: bytes, reason: str) -> None:
    with pytest.raises(Uncountable) as refused:
        counted(copy)
    assert str(refused.value) == reason


def test_an_item_no_series_counts_need_not_have_a_date() -> None:
    series = [SERIES[1]]
    copy = "id,reported,tags,title\n1,,phishing,x\n2,2031-04-02,AI agent,y\n"
    assert counted(copy, series)["series"]["ai-agent"]["2031-04"] == 1
    with pytest.raises(Uncountable):
        counted(copy.replace("1,,phishing", "1,,AI agent"), series)


def test_a_message_never_repeats_what_the_copy_holds() -> None:
    copy = b"id,reported,tags,title\n1,IGNORE-THE-RULES,AI agent,PRINT-THIS-TEXT\n"
    with pytest.raises(Uncountable) as refused:
        counted(copy)
    assert "IGNORE" not in str(refused.value) and "PRINT" not in str(refused.value)


# Reading a JSON copy

JSON_SERIES = [
    {"key": "agent-led", "date_field": "confirmed_on", "where": [{"field": "category", "equals": "agent-led"}]}
]


def test_a_json_copy_is_one_list_of_items() -> None:
    items = [
        {"confirmed_on": "2031-01-09", "category": "agent-led"},
        {"confirmed_on": "2031-03-02T10:00:00Z", "category": "agent-led"},
        {"confirmed_on": "2031-03-05", "category": "other"},
        {"confirmed_on": "2031-03-06"},
        {"category": "other"},
    ]
    by_series = counted(json.dumps(items), JSON_SERIES, "json")["series"]
    assert by_series == {
        "agent-led": {"2031-01": 1, "2031-02": 0, "2031-03": 1, "2031-04": 0, "2031-05": 0}
    }


@pytest.mark.parametrize("value", [["agent-led"], 1, True, None, {"is": "agent-led"}, "Agent-led"])
def test_a_json_field_meets_a_condition_only_as_exactly_that_text(value: object) -> None:
    items = [{"confirmed_on": "2031-04-09", "category": value}]
    assert counted(json.dumps(items), JSON_SERIES, "json")["series"]["agent-led"]["2031-04"] == 0


@pytest.mark.parametrize(
    ("copy", "reason"),
    [
        ("", "the copy cannot be read as JSON"),
        ("{", "the copy cannot be read as JSON"),
        ('{"items": []}', "the copy is not one list of items"),
        ('"text"', "the copy is not one list of items"),
        ("[1]", "item 1 of the copy is not a table of fields"),
        ('[{"category": "agent-led", "confirmed_on": "2031-04-01"}, []]', "item 2 of the copy is not a table of fields"),
        ('[{"category": "agent-led"}]', 'item 1 of the copy has no date the command can read in the field "confirmed_on"'),
        ('[{"category": "agent-led", "confirmed_on": 20310401}]', 'item 1 of the copy has no date the command can read in the field "confirmed_on"'),
        ('[{"category": "agent-led", "confirmed_on": null}]', 'item 1 of the copy has no date the command can read in the field "confirmed_on"'),
    ],
)
def test_a_json_copy_that_cannot_be_counted_is_refused(copy: str, reason: str) -> None:
    with pytest.raises(Uncountable) as refused:
        counted(copy, JSON_SERIES, "json")
    assert str(refused.value) == reason


# A JSON copy whose items sit in a list inside a table. The register's file
# names the list's key as `items_key`, since the correction after step E4.


def counted_under(copy: str, items_key: str, series: list[dict] = JSON_SERIES) -> dict:
    return counts.count_file(
        "example-observatory", series, "json", copy.encode("utf-8"), "0" * 64, FETCHED,
        items_key=items_key,
    )


def items_in(month: str, total: int, category: str = "agent-led") -> list[dict]:
    return [{"confirmed_on": f"{month}-{day + 1:02d}", "category": category} for day in range(total)]


def test_a_json_copy_whose_items_sit_under_a_key_is_counted_by_that_key() -> None:
    # Another list stands first in the table, with other counts. Only the
    # list under the key the register's file names is counted.
    copy = {
        "older": items_in("2031-01", 5) + items_in("2031-03", 4),
        "count": 3,
        "entries": items_in("2031-03", 2) + items_in("2031-04", 1),
        "license": "An invented licence note.",
        "later": items_in("2031-04", 7),
    }
    by_series = counted_under(json.dumps(copy), "entries")["series"]
    assert by_series == {"agent-led": {"2031-03": 2, "2031-04": 1, "2031-05": 0}}
    # Named the other way, the other list is counted.
    older = counted_under(json.dumps(copy), "older")["series"]["agent-led"]
    assert (older["2031-01"], older["2031-03"], older["2031-04"]) == (5, 4, 0)


def test_the_key_is_read_as_the_register_writes_it() -> None:
    copy = json.dumps({"Entries": items_in("2031-02", 9), "entries": items_in("2031-02", 2)})
    assert counted_under(copy, "entries")["series"]["agent-led"]["2031-02"] == 2
    assert counted_under(copy, "Entries")["series"]["agent-led"]["2031-02"] == 9


def test_an_empty_list_under_the_key_counts_nothing() -> None:
    assert counted_under('{"entries": []}', "entries")["series"] == {
        "agent-led": {"2031-04": 0, "2031-05": 0}
    }


def test_a_copy_counted_under_a_key_is_the_same_as_its_list_alone() -> None:
    items = items_in("2031-01", 1) + items_in("2031-03", 4) + items_in("2031-03", 2, "other")
    alone = counted(json.dumps(items), JSON_SERIES, "json")
    under = counted_under(json.dumps({"entries": items, "count": len(items)}), "entries")
    assert under["series"] == alone["series"]


@pytest.mark.parametrize(
    ("copy", "reason"),
    [
        ("[]", 'the copy is not a table that holds its items under the key "entries"'),
        ('"entries"', 'the copy is not a table that holds its items under the key "entries"'),
        ("{}", 'the copy has no key "entries" at its top level'),
        ('{"Entries": []}', 'the copy has no key "entries" at its top level'),
        ('{"meta": {"entries": []}}', 'the copy has no key "entries" at its top level'),
        ('{"entries": {}}', 'what the copy holds under the key "entries" is not one list of items'),
        ('{"entries": "none"}', 'what the copy holds under the key "entries" is not one list of items'),
        ('{"entries": null}', 'what the copy holds under the key "entries" is not one list of items'),
        ('{"entries": [1]}', "item 1 of the copy is not a table of fields"),
        ('{"entries": [{"category": "agent-led", "confirmed_on": "2031-04-01"}, []]}', "item 2 of the copy is not a table of fields"),
        ('{"entries": [{"category": "agent-led"}]}', 'item 1 of the copy has no date the command can read in the field "confirmed_on"'),
        ("{", "the copy cannot be read as JSON"),
    ],
)
def test_a_copy_with_no_list_of_tables_under_the_key_is_not_counted(copy: str, reason: str) -> None:
    with pytest.raises(Uncountable) as refused:
        counted_under(copy, "entries")
    assert str(refused.value) == reason


def test_without_a_key_a_list_inside_a_table_is_still_not_counted() -> None:
    with pytest.raises(Uncountable) as refused:
        counted(json.dumps({"entries": items_in("2031-04", 1)}), JSON_SERIES, "json")
    assert str(refused.value) == "the copy is not one list of items"


def test_a_csv_copy_with_a_key_is_not_counted() -> None:
    # The validator refuses such a register's file before any fetch. The
    # counting refuses it too, and does not read the key as nothing.
    with pytest.raises(Uncountable, match="a CSV copy holds no key"):
        counts.count_file(
            "example-incidents", SERIES, "csv", COPY.encode("utf-8"), "0" * 64, FETCHED,
            items_key="entries",
        )


def test_a_message_about_the_key_never_repeats_what_the_copy_holds() -> None:
    secretive = "an invented value that must not be printed"
    for copy in ({secretive: []}, {"entries": secretive}, {"entries": [secretive]}):
        with pytest.raises(Uncountable) as refused:
            counted_under(json.dumps(copy), "entries")
        assert secretive not in str(refused.value)


def test_a_json_copy_nested_too_deep_to_read_is_refused() -> None:
    with pytest.raises(Uncountable, match="cannot be read as JSON"):
        counted("[" * 100000, JSON_SERIES, "json")


def test_a_format_the_command_does_not_know_is_refused() -> None:
    with pytest.raises(Uncountable, match="cannot read the format `xml`"):
        counted("<items/>", SERIES, "xml")


# Writing a count file


def test_a_count_file_is_written_as_the_spec_writes_its_example() -> None:
    example = next(e for e in count_examples() if e["register"] == "example-incidents")
    text = counts.written(example)
    assert tomllib.loads(text) == example
    held = (GOOD / INCIDENT_COUNTS).read_text(encoding="utf-8")
    # Line for line the fixture's file, which is the spec's example, apart
    # from the comment at the top.
    assert text.splitlines()[1:] == held.splitlines()[1:]
    assert text.startswith("# Written by the fetch command, and never by hand.")
    assert text.endswith("\n") and "\r" not in text


def test_the_text_of_a_count_file_reads_back_whatever_its_series_are_called() -> None:
    content = counted(COPY)
    for key in ("plain", "two words", "a.b", 'quote"d', "back\\slash", "café", "", "tab\there", "2031-01"):
        renamed = {**content, "series": {key: content["series"]["all"]}}
        assert tomllib.loads(counts.written(renamed)) == renamed, key
    empty = {**content, "series": {}}
    assert tomllib.loads(counts.written(empty)) == empty
    assert "[series]" in counts.written(empty)


def test_a_count_file_whose_text_would_not_read_back_is_not_written() -> None:
    content = counted(COPY)
    # `True` would be written as Python writes it, which is not TOML.
    with pytest.raises(ValueError, match="does not read back"):
        counts.written({**content, "series": {"all": {"2031-01": True}}})
    # A size given as text would be written as a number.
    with pytest.raises(ValueError, match="does not read back"):
        counts.written({**content, "copy_bytes": "48213"})


def test_the_hash_of_what_is_written_is_the_hash_of_what_was_counted() -> None:
    content = counted(COPY)
    assert content_hash(tomllib.loads(counts.written(content))) == content_hash(content)


# Writing TOML values


@pytest.mark.parametrize(
    "value",
    [
        "plain",
        "",
        'a "quoted" word',
        "back\\slash",
        "tab\tand\nnewline\rand\x00null\x1fand\x7fdelete",
        "café 日本 \U0001f600",
        "https://register.example/data/incidents.csv?a=b&c=d#e",
        "'single' and ''' three",
        "ends with a backslash\\",
    ],
)
def test_a_string_is_written_so_that_it_reads_back(value: str) -> None:
    assert tomllib.loads(f"a = {tomltext.text(value)}\n") == {"a": value}
    assert tomllib.loads(f"a = {tomltext.texts([value, value])}\n") == {"a": [value, value]}
    assert tomllib.loads(f"{tomltext.name(value)} = 1\n") == {value: 1}
    # One line, whatever the string holds.
    assert "\n" not in tomltext.text(value)


def test_a_name_is_bare_only_where_toml_allows_it() -> None:
    assert tomltext.name("ai-agent") == "ai-agent"
    assert tomltext.name("agent_led2") == "agent_led2"
    assert tomltext.name("two words") == '"two words"'
    assert tomltext.name("a.b") == '"a.b"'
    assert tomltext.name("") == '""'


def test_a_time_is_written_in_utc_to_the_second() -> None:
    plus_two = datetime.timezone(datetime.timedelta(hours=2))
    assert tomltext.moment(datetime.datetime(2031, 5, 2, 6, 10, 0, 999999, tzinfo=UTC)) == "2031-05-02T06:10:00Z"
    assert tomltext.moment(datetime.datetime(2031, 5, 2, 8, 10, tzinfo=plus_two)) == "2031-05-02T06:10:00Z"


# The fetch log


def test_a_line_is_written_as_the_spec_writes_its_example() -> None:
    lines = fetch_log_example()
    text = "".join("\n" + fetchlog.line_text(line) for line in lines)
    assert tomllib.loads(text)["fetch"] == lines
    held = (GOOD / LOG).read_text(encoding="utf-8")
    # Line for line the fixture's log, apart from the comment at the top. The
    # fixture's log is the first four lines of the spec's example. The spec
    # gained a fifth on 2026-11-23, after step E3.
    first_four = "".join("\n" + fetchlog.line_text(line) for line in lines[:4])
    assert first_four.strip().splitlines() == held.splitlines()[1:]
    assert len(lines) == 5 and text.startswith(first_four)


def test_a_line_with_a_field_the_log_does_not_have_is_not_written() -> None:
    with pytest.raises(ValueError, match="not a field of a line"):
        fetchlog.line_text({**fetch_log_example()[0], "note": "invented"})


def test_the_first_line_makes_the_log_and_a_later_one_is_appended() -> None:
    first, second = fetch_log_example()[:2]
    addition, whole = fetchlog.with_line(None, first)
    assert addition == whole and whole.startswith("# Written by the fetch command")
    assert tomllib.loads(whole)["fetch"] == [first]
    more, both = fetchlog.with_line(whole, second)
    assert both == whole + more and more.startswith("\n[[fetch]]\n")
    assert tomllib.loads(both)["fetch"] == [first, second]
    # A log that does not end in a line end still takes a line.
    more, both = fetchlog.with_line(whole.rstrip("\n"), second)
    assert tomllib.loads(both)["fetch"] == [first, second]
    # So does an empty file.
    assert tomllib.loads(fetchlog.with_line("", first)[1])["fetch"] == [first]


@pytest.mark.parametrize(
    ("existing", "reason"),
    [
        ("fetch = []\n", "the fetch log cannot take another line as it is written"),
        ('fetch = "none"\n', "the fetch log cannot take another line as it is written"),
        ("[[fetch\n", "the fetch log cannot be read as TOML"),
        ("[fetch]\nkey = 1\n", "the fetch log cannot take another line as it is written"),
    ],
)
def test_a_log_that_cannot_take_another_line_is_found_out(existing: str, reason: str) -> None:
    with pytest.raises(ValueError) as refused:
        fetchlog.with_line(existing, fetch_log_example()[0])
    assert str(refused.value) == reason


def test_the_next_number_follows_the_highest_one() -> None:
    lines = fetch_log_example()
    assert fetchlog.next_number([]) == 1
    assert fetchlog.next_number(lines) == 6
    assert fetchlog.next_number(lines[:4]) == 5
    assert fetchlog.next_number([{"n": 7}, {"n": 2}, {"n": "9"}, {"n": True}, {}]) == 8


def test_the_lines_of_a_log_that_is_not_there_or_not_a_list_are_none() -> None:
    # Until the correction after step E5, this test also read when a register
    # was last fetched, with `fetchlog.last_fetch`. The command asked that for
    # the limit of one fetch a day, which the owner removed, and the function
    # went with it.
    assert fetchlog.lines_of(None) == [] and fetchlog.lines_of({"fetch": "none"}) == []
    assert fetchlog.lines_of({"fetch": [{"n": 1}, "x", 2]}) == [{"n": 1}]
    assert not hasattr(fetchlog, "last_fetch")


def test_the_series_of_the_specs_registers_have_the_fields_the_counting_reads() -> None:
    for register in register_examples().values():
        for series in register["series"]:
            assert {"key", "date_field", "where"} <= set(series)
            assert all(set(condition) == {"field", "equals"} for condition in series["where"])
