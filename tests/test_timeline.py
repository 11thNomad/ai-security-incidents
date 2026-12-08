"""Check the formats of a timeline event and a wave, the five checks of the
timeline that step T3 built, the line on AI's part, and the events that carry
the `maker_named` line.

Every event, wave, body, page and name here is invented, and set in 2031. The
tests run offline and make no model calls.

Written by an AI builder session (Claude) in step T3. Step T5 gave the good
fixture a second wave, `W-001`, and an event in two waves, by the owner's
answer 5 of 2026-12-05. It made a source of role `register` name its
register's key, and TL-08 read the register by that key, by the owner's
answer 3. It made TL-05 refuse a `responds_to` quote of more than 15 words,
by the owner's answer 8.
"""

from __future__ import annotations

import datetime
import shutil
import tomllib

import pytest

from fleetrecord import timeline
from fleetrecord.checks import CHECKS
from fleetrecord.validator import validate
from support import (
    EVENTS,
    GOOD,
    OBSERVATORY,
    RECORD,
    REPO_ROOT,
    WAVES,
    change,
    copy_good,
    refused,
)
from test_spec import examples

RESERVED_EVENTS = [f"EV-000{n}" for n in range(10)]


def event_file(number: int) -> str:
    return f"data/events/EV-000{number}.toml"


def good_events() -> dict[str, dict]:
    return {
        path.stem: tomllib.loads(path.read_text(encoding="utf-8"))
        for path in sorted((GOOD / EVENTS).glob("*.toml"))
    }


def good_record() -> dict:
    return tomllib.loads((GOOD / RECORD).read_text(encoding="utf-8"))


def lines_of(root) -> list[str]:
    return [refusal.line() for refusal in validate(root).refusals]


# The good fixture


def test_the_good_fixture_has_ten_events_and_two_waves_and_validate_reads_them(tmp_path) -> None:
    # Until step T5 the fixture had one wave, and validate read 27 files.
    assert [path.name for path in sorted((GOOD / EVENTS).iterdir())] == [
        f"{key}.toml" for key in RESERVED_EVENTS
    ]
    assert [path.name for path in sorted((GOOD / WAVES).iterdir())] == ["W-000.toml", "W-001.toml"]
    result = validate(GOOD)
    assert result.refusals == [] and result.files == 28
    # Without the events, ten files fewer are read: the waves are read too.
    root = copy_good(tmp_path)
    shutil.rmtree(root / EVENTS)
    result = validate(root)
    assert result.refusals == [] and result.files == 18


def test_the_good_events_and_wave_use_only_the_reserved_ids() -> None:
    events = good_events()
    assert list(events) == RESERVED_EVENTS
    assert all(event["id"] == key for key, event in events.items())
    named = {
        item["event"]
        for event in events.values()
        for part in ("responds_to", "same_as")
        for item in event[part]
    }
    assert named <= set(RESERVED_EVENTS)
    # `W-000` to `W-009` are reserved, by the owner's answer 5 of 2026-12-05.
    waves = {wave for event in events.values() for wave in event.get("wave", [])}
    assert waves == {"W-000", "W-001"}
    assert waves <= {f"W-00{n}" for n in range(10)}
    for key in sorted(waves):
        wave = tomllib.loads((GOOD / WAVES / f"{key}.toml").read_text(encoding="utf-8"))
        assert wave["id"] == key and wave["kind"] == "wave"


def test_the_good_events_cover_each_kind_role_value_and_link() -> None:
    events = good_events()
    every = list(events.values())
    assert {event["kind"] for event in every} == set(timeline.KINDS)
    assert {event["date_is"] for event in every} == set(timeline.DATE_IS)
    assert {event["precision"] for event in every} == {"day", "month"}
    assert {source["role"] for event in every for source in event["sources"]} == set(
        timeline.ROLES
    )
    items = [item for event in every for item in event["ai"]]
    assert {item["says"] for item in items} == set(timeline.SAYS)
    assert any(item["hedged"] for item in items)
    # A chain of three: EV-0005 names EV-0004, which names EV-0001.
    assert [item["event"] for item in events["EV-0005"]["responds_to"]] == ["EV-0004"]
    assert [item["event"] for item in events["EV-0004"]["responds_to"]] == ["EV-0001"]
    # Two events that their sources say may be one, each naming the other.
    assert [item["event"] for item in events["EV-0007"]["same_as"]] == ["EV-0008"]
    assert [item["event"] for item in events["EV-0008"]["same_as"]] == ["EV-0007"]
    # The first wave's two members, and the second wave's one. EV-0007 is in
    # both: the fixture holds an event in two waves.
    members = [key for key, event in events.items() if "W-000" in event.get("wave", [])]
    assert members == ["EV-0007", "EV-0008"]
    members = [key for key, event in events.items() if "W-001" in event.get("wave", [])]
    assert members == ["EV-0007"]
    assert events["EV-0007"]["wave"] == ["W-000", "W-001"]
    # Each source of role `register` names its register's key.
    keyed = {
        key: [source["register"] for source in event["sources"] if source["role"] == "register"]
        for key, event in events.items()
    }
    assert {key: found for key, found in keyed.items() if found} == {
        "EV-0000": ["example-observatory"],
        "EV-0007": ["example-incidents"],
    }
    assert all(
        "register" not in source
        for event in every
        for source in event["sources"]
        if source["role"] != "register"
    )
    # A source nobody opened.
    assert events["EV-0008"]["sources"][2]["readings"] == []


def test_the_specs_invented_event_is_in_the_good_fixture_as_the_spec_gives_it() -> None:
    (spec_event,) = [example for example in examples() if example.get("id") == "EV-0004"]
    assert good_events()["EV-0004"] == spec_event


def test_the_repositorys_own_data_holds_no_event_and_no_wave() -> None:
    assert not (REPO_ROOT / EVENTS).exists()
    assert not (REPO_ROOT / WAVES).exists()


def test_every_stored_line_on_ai_is_the_one_the_rules_give() -> None:
    events = good_events()
    for key, event in events.items():
        assert timeline.ai_line(event) == event["ai_line"], key
    # The fixture shows rule 1 with and without a hedge, rule 2 and rule 3.
    assert {event["ai_line"] for event in events.values()} == {
        "The source says AI was used. The source says an AI system was affected.",
        "The source says AI was used.",
        "The source says, with a hedge, that AI was used.",
        "The source names AI as a reason.",
        "Others link it to AI.",
        "The source does not mention AI.",
    }


# The line on AI's part, by the rules of "Timeline point 2"

ROLES = {"s1": "primary", "s2": "register", "s3": "secondary", "s4": "primary"}


def an_event(*items: tuple[str, str, object]) -> dict:
    return {
        "sources": [{"key": key, "role": role} for key, role in ROLES.items()],
        "ai": [{"source": source, "says": says, "hedged": hedged} for source, says, hedged in items],
    }


USED = "The source says AI was used."
USED_HEDGED = "The source says, with a hedge, that AI was used."
AFFECTED = "The source says an AI system was affected."
AFFECTED_HEDGED = "The source says, with a hedge, that an AI system was affected."
REASON = "The source names AI as a reason."
REASON_HEDGED = "The source names, with a hedge, AI as a reason."

LINES = [
    ("used", [("s1", "used", False)], USED),
    ("used with a hedge", [("s1", "used", True)], USED_HEDGED),
    ("affected", [("s1", "affected", False)], AFFECTED),
    ("affected with a hedge", [("s1", "affected", True)], AFFECTED_HEDGED),
    ("reason", [("s1", "reason", False)], REASON),
    ("reason with a hedge", [("s1", "reason", True)], REASON_HEDGED),
    (
        "two lines, in the rule's order",
        [("s1", "reason", False), ("s1", "used", True)],
        f"{USED_HEDGED} {REASON}",
    ),
    (
        "three lines",
        [("s4", "affected", True), ("s1", "reason", False), ("s1", "used", False)],
        f"{USED} {AFFECTED_HEDGED} {REASON}",
    ),
    (
        "two primary sources, one with a hedge",
        [("s1", "used", True), ("s4", "used", False)],
        USED,
    ),
    (
        "two primary sources, both with a hedge",
        [("s1", "used", True), ("s4", "used", True)],
        USED_HEDGED,
    ),
    (
        "a primary source that does not mention AI, and a secondary one that does",
        [("s1", "not_mentioned", False), ("s3", "used", False)],
        "Others link it to AI.",
    ),
    ("a register alone", [("s2", "affected", True)], "Others link it to AI."),
    (
        "a register beside a primary source",
        [("s2", "used", False), ("s1", "reason", False)],
        REASON,
    ),
    (
        "no source mentions AI",
        [("s1", "not_mentioned", False), ("s2", "not_mentioned", False)],
        "The source does not mention AI.",
    ),
]


@pytest.mark.parametrize(("items", "line"), [row[1:] for row in LINES], ids=[r[0] for r in LINES])
def test_the_line_on_ai_follows_the_three_rules(items, line) -> None:
    assert timeline.ai_line(an_event(*items)) == line


UNREADABLE = [
    ("a value of says outside the list", [("s1", "maybe", False)]),
    ("a source that is not in the event", [("s9", "used", False)]),
    ("a hedge that is not true or false", [("s1", "used", "yes")]),
]


@pytest.mark.parametrize("items", [row[1] for row in UNREADABLE], ids=[r[0] for r in UNREADABLE])
def test_the_line_is_not_worked_out_from_items_the_rules_cannot_read(items) -> None:
    assert timeline.ai_line(an_event(*items)) is None


def test_the_line_is_not_worked_out_for_a_role_outside_the_list() -> None:
    event = an_event(("s1", "used", False))
    event["sources"][0]["role"] = "other"
    assert timeline.ai_line(event) is None


# The days a date covers


def test_the_days_a_date_covers_follow_its_precision() -> None:
    day = datetime.date
    assert timeline.period(day(2031, 3, 10), "day") == (day(2031, 3, 10), day(2031, 3, 10))
    assert timeline.period(day(2031, 2, 1), "month") == (day(2031, 2, 1), day(2031, 2, 28))
    assert timeline.period(day(2031, 12, 1), "month") == (day(2031, 12, 1), day(2031, 12, 31))
    assert timeline.period(day(2031, 1, 1), "year") == (day(2031, 1, 1), day(2031, 12, 31))
    assert timeline.period(day(2031, 1, 1), "week") is None
    assert timeline.first_of_period(day(2031, 3, 1), "month")
    assert not timeline.first_of_period(day(2031, 3, 2), "month")
    assert timeline.first_of_period(day(2031, 1, 1), "year")
    assert not timeline.first_of_period(day(2031, 3, 1), "year")
    assert timeline.first_of_period(day(2031, 3, 17), "day")


# TL-01, and what the schema check keeps. Each case: what is broken, the
# event's number, the text to replace, the text to put there, and the one
# refusal it gives.

RULES = "included_by = [2, 3, 4]"
NOT_MENTIONED = 'says = "not_mentioned"\n'

FORMAT_CASES = [
    ("no ID", 1, 'id = "EV-0001"\n', "", ("TL-01", "id")),
    ("no kind", 1, 'kind = "guidance"\n', "", ("TL-01", "kind")),
    (
        "no title",
        6,
        'title = "The Example Federal Office asks for a quick move"\n',
        "",
        ("TL-01", "title"),
    ),
    ("no date", 6, "date = 2031-03-06\n", "", ("TL-01", "date")),
    ("no date_is", 6, 'date_is = "disclosed"\n', "", ("TL-01", "date_is")),
    ("no precision", 6, 'precision = "day"\n', "", ("TL-01", "precision")),
    ("no inclusion rule", 6, RULES, "included_by = []", ("TL-01", "included_by")),
    ("no source", 1, None, None, ("TL-01", "sources")),
    ("a kind outside the list", 1, 'kind = "guidance"', 'kind = "Guidance"', ("TL-01", "kind")),
    ("a date_is outside", 6, 'date_is = "disclosed"', 'date_is = "found"', ("TL-01", "date_is")),
    ("a precision outside", 6, 'precision = "day"', 'precision = "week"', ("TL-01", "precision")),
    ("a role outside", 6, 'role = "primary"', 'role = "official"', ("TL-01", "sources[1].role")),
    ("a says outside", 6, 'says = "reason"', 'says = "cause"', ("TL-01", "ai[1].says")),
    ("an inclusion rule of 0", 6, RULES, "included_by = [0, 3, 4]", ("TL-01", "included_by[1]")),
    ("not the first of its year", 1, 'precision = "day"', 'precision = "year"', ("TL-01", "date")),
    ("a date in the future", 9, "date = 2031-03-20", "date = 2031-03-25", ("TL-01", "date")),
    # The parts of an event that are as for an entry keep their checks.
    ("an ID of the wrong form", 1, 'id = "EV-0001"', 'id = "EV-1"', ("CK-27", "id")),
    (
        "no line on AI",
        1,
        'ai_line = "The source does not mention AI."\n',
        "",
        ("CK-27", "ai_line"),
    ),
    ("no same_as", 6, "same_as = []\n", "", ("CK-27", "same_as")),
    (
        "a quote beside not_mentioned",
        1,
        NOT_MENTIONED,
        f'{NOT_MENTIONED}quote = "a phrase"\n',
        ("CK-27", "ai[1].quote"),
    ),
    ("an unknown field", 6, "same_as = []\n", "same_as = []\nseverity = 3\n", ("CK-27", "severity")),
]


@pytest.mark.parametrize(
    ("number", "old", "new", "refusal"),
    [row[1:] for row in FORMAT_CASES],
    ids=[row[0] for row in FORMAT_CASES],
)
def test_an_event_of_the_wrong_shape_is_refused_once(tmp_path, number, old, new, refusal) -> None:
    root = copy_good(tmp_path)
    name = event_file(number)
    if old is None:
        # The one source and the item that rests on it are removed.
        text = (root / name).read_text(encoding="utf-8")
        start, end = text.index("[[sources]]\n"), text.index("[publication]\n")
        head = text[:start].replace("included_by = ", "sources = []\nai = []\nincluded_by = ")
        (root / name).write_text(head + text[end:], encoding="utf-8", newline="\n")
        refused_now = refused(validate(root))
        assert ("TL-01", name, "sources") in refused_now and ("TL-01", name, "ai") in refused_now
        assert {check for check, _, _ in refused_now} == {"TL-01"}
        return
    change(root, name, old, new)
    check, field = refusal
    assert refused(validate(root)) == {(check, name, field)}


def test_a_date_on_the_day_the_event_was_last_checked_is_not_in_the_future(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(6), "date = 2031-03-06", "date = 2031-03-07")
    assert validate(root).refusals == []


def test_a_date_of_precision_year_on_the_first_of_january_passes(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(1), "date = 2031-01-15", "date = 2031-01-01")
    change(root, event_file(1), 'precision = "day"', 'precision = "year"')
    assert validate(root).refusals == []


def test_an_event_whose_file_name_is_not_its_id_is_refused(tmp_path) -> None:
    root = copy_good(tmp_path)
    (root / event_file(6)).rename(root / "data/events/EV-0010.toml")
    assert refused(validate(root)) == {("CK-27", "data/events/EV-0010.toml", "id")}


WAVE_CASES = [
    ("no name the sources give", 'named_as = "the Example Console"\n', "", "named_as"),
    ("a kind other than wave", 'kind = "wave"', 'kind = "campaign"', "kind"),
    ("an ID of the wrong form", 'id = "W-000"', 'id = "W-0"', "id"),
]


@pytest.mark.parametrize(
    ("old", "new", "field"), [row[1:] for row in WAVE_CASES], ids=[row[0] for row in WAVE_CASES]
)
def test_a_wave_of_the_wrong_shape_is_refused_by_the_schema_check(tmp_path, old, new, field) -> None:
    root = copy_good(tmp_path)
    change(root, "data/waves/W-000.toml", old, new)
    assert refused(validate(root)) == {("CK-27", "data/waves/W-000.toml", field)}


# TL-02


def test_an_empty_quote_is_refused_and_a_quote_of_fifteen_words_passes(tmp_path) -> None:
    root = copy_good(tmp_path)
    quote = 'quote = "progress in AI raises the risk to the cryptography in use today"'
    change(root, event_file(6), quote, 'quote = " "')
    assert lines_of(root) == ["TL-02 data/events/EV-0006.toml ai[1].quote: is empty"]
    fifteen = " ".join(["word"] * 15)
    change(root, event_file(6), 'quote = " "', f'quote = "{fifteen}"')
    assert validate(root).refusals == []
    change(root, event_file(6), f'quote = "{fifteen}"', f'quote = "{fifteen} more"')
    assert refused(validate(root)) == {("TL-02", event_file(6), "ai[1].quote")}


def test_an_item_without_its_source_is_refused_by_tl_02(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(6), '[[ai]]\nsource = "s1"\n', "[[ai]]\n")
    assert refused(validate(root)) == {("TL-02", event_file(6), "ai[1].source")}


# TL-03


def test_a_stored_line_that_is_not_the_rules_is_refused_with_the_rules_line(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        event_file(8),
        'ai_line = "Others link it to AI."',
        'ai_line = "The source says, with a hedge, that AI was used."',
    )
    assert lines_of(root) == [
        'TL-03 data/events/EV-0008.toml ai_line: is not the line that the rule under "Timeline '
        "point 2\" gives for this event's `ai` items, which is \"Others link it to AI.\""
    ]


def test_the_line_is_worked_out_again_when_a_hedge_changes(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(7), "hedged = true", "hedged = false")
    assert refused(validate(root)) == {("TL-03", event_file(7), "ai_line")}
    change(
        root,
        event_file(7),
        'ai_line = "The source says, with a hedge, that AI was used."',
        'ai_line = "The source says AI was used."',
    )
    assert validate(root).refusals == []


# TL-05


def test_a_responds_to_item_without_its_source_or_event_is_refused_by_tl_05(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(5), '[[responds_to]]\nevent = "EV-0004"\nsource = "s1"\n', '[[responds_to]]\nevent = "EV-0004"\n')
    assert refused(validate(root)) == {("TL-05", event_file(5), "responds_to[1].source")}
    root = copy_good(tmp_path / "second")
    change(root, event_file(5), 'event = "EV-0004"', 'event = ""')
    assert refused(validate(root)) == {("TL-05", event_file(5), "responds_to[1].event")}


def test_a_reading_key_that_names_no_reading_is_left_to_the_cross_reference_check(tmp_path) -> None:
    root = copy_good(tmp_path)
    text = (root / event_file(5)).read_text(encoding="utf-8")
    start = text.index("[[responds_to]]\n")
    tail = text[start:].replace('rests_on = ["rd1"]', 'rests_on = ["rd9"]')
    (root / event_file(5)).write_text(text[:start] + tail, encoding="utf-8", newline="\n")
    assert refused(validate(root)) == {("CK-28", event_file(5), "responds_to[1].rests_on[1]")}


def test_an_event_may_name_one_whose_month_holds_its_own_date(tmp_path) -> None:
    # EV-0006 is dated 6 March 2031. EV-0008 is dated March 2031, to the month.
    root = copy_good(tmp_path)
    change(
        root,
        event_file(6),
        "responds_to = []\n",
        'responds_to = [{ event = "EV-0008", source = "s1", quote = "the intrusion at the '
        'university", rests_on = ["rd1"] }]\n',
    )
    assert validate(root).refusals == []


def test_each_wave_in_an_events_list_is_looked_at(tmp_path) -> None:
    # Since step T5 the good fixture has an event in two waves. Here it names
    # a third, which has no file. Until step T5 only `W-000` was reserved, and
    # this test gave the event a second wave.
    root = copy_good(tmp_path)
    change(
        root,
        event_file(7),
        'wave = ["W-000", "W-001"]',
        'wave = ["W-000", "W-001", "the Example Console"]',
    )
    assert refused(validate(root)) == {("TL-05", event_file(7), "wave[3]")}
    # A wave reserved for invented examples that has no file is refused too.
    change(root, event_file(7), '"the Example Console"', '"W-002"')
    assert refused(validate(root)) == {("TL-05", event_file(7), "wave[3]")}


def test_a_responds_to_quote_of_fifteen_words_passes_and_one_of_sixteen_is_refused(tmp_path) -> None:
    # Step T5 built this clause, by the owner's answer 8 of 2026-12-05.
    root = copy_good(tmp_path)
    quote = 'quote = "the joint statement of 5 March"'
    fifteen = " ".join(["word"] * 15)
    change(root, event_file(5), quote, f'quote = "{fifteen}"')
    assert validate(root).refusals == []
    change(root, event_file(5), f'quote = "{fifteen}"', f'quote = "{fifteen} more"')
    assert lines_of(root) == [
        "TL-05 data/events/EV-0005.toml responds_to[1].quote: holds 16 words: the words that "
        "name an earlier event are no more than 15"
    ]
    # Words are runs of characters between spaces, as TL-02 counts them.
    change(root, event_file(5), f'quote = "{fifteen} more"', f'quote = "{fifteen}  "')
    assert validate(root).refusals == []


def test_a_same_as_item_is_held_to_the_cross_reference_check(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(7), 'event = "EV-0008"', 'event = "EV-0001"')
    assert validate(root).refusals == []
    change(root, event_file(7), '[[same_as]]\nevent = "EV-0001"\nsource = "s4"', '[[same_as]]\nevent = "EV-0001"\nsource = "s9"')
    assert refused(validate(root)) == {("CK-28", event_file(7), "same_as[1].source")}


def test_a_same_as_item_naming_no_event_is_refused_by_the_cross_reference_check(tmp_path) -> None:
    root = copy_good(tmp_path)
    (root / event_file(1)).unlink()
    change(root, event_file(4), 'event = "EV-0001"', 'event = "EV-0004"')
    change(root, event_file(7), 'event = "EV-0008"', 'event = "EV-0001"')
    found = refused(validate(root))
    assert ("CK-28", event_file(7), "same_as[1].event") in found
    assert ("TL-05", event_file(4), "responds_to[1].event") in found


# TL-08


def test_a_register_no_longer_used_for_data_is_refused_in_the_events_that_use_it(tmp_path) -> None:
    root = copy_good(tmp_path)
    change(root, OBSERVATORY, 'use = "data"', 'use = "linked_only"')
    in_events = {found for found in refused(validate(root)) if found[1].startswith(EVENTS)}
    assert in_events == {("TL-08", event_file(0), "sources[2].register")}


def test_a_register_used_for_data_whose_licence_is_not_open_is_refused_once(tmp_path) -> None:
    # CK-39 refuses the register's file. TL-08 leaves that fault to it.
    root = copy_good(tmp_path)
    change(root, OBSERVATORY, "open_licence = true", "open_licence = false")
    assert refused(validate(root)) == {("CK-39", OBSERVATORY, "open_licence")}


def test_only_a_source_of_role_register_is_held_to_tl_08(tmp_path) -> None:
    # The forum is a secondary source. Its publisher may be anyone.
    root = copy_good(tmp_path)
    change(root, event_file(8), 'publisher = "Example Security Forum"', 'publisher = "Example Watch"')
    assert validate(root).refusals == []


def test_a_register_source_is_matched_to_its_register_by_the_key_it_names(tmp_path) -> None:
    # Since step T5 the key decides, and not the publisher. Until then this
    # test changed the publisher's case and was refused.
    root = copy_good(tmp_path)
    change(root, event_file(0), 'publisher = "Example Observatory"', 'publisher = "example observatory"')
    assert validate(root).refusals == []
    change(root, event_file(0), 'register = "example-observatory"', 'register = "Example-Observatory"')
    assert lines_of(root) == [
        'TL-08 data/events/EV-0000.toml sources[2].register: names the register '
        '"Example-Observatory", which has no file under `data/registers/`: a source of role '
        "`register` is a record of a register used for data, under an open licence"
    ]
    # A key of the other register used for data passes.
    change(root, event_file(0), 'register = "Example-Observatory"', 'register = "example-incidents"')
    assert validate(root).refusals == []


KEY_CASES = [
    (
        "no key beside the role register",
        0,
        'role = "register"\nregister = "example-observatory"\n',
        'role = "register"\n',
        ("TL-08", "sources[2].register"),
    ),
    (
        "an empty key",
        0,
        'register = "example-observatory"',
        'register = " "',
        ("TL-08", "sources[2].register"),
    ),
    (
        "a key that is not a string",
        0,
        'register = "example-observatory"',
        'register = ["example-observatory"]',
        ("CK-27", "sources[2].register"),
    ),
    (
        "a key beside the role primary",
        0,
        'kind = "vendor_advisory"\nrole = "primary"\n',
        'kind = "vendor_advisory"\nrole = "primary"\nregister = "example-observatory"\n',
        ("CK-27", "sources[1].register"),
    ),
    (
        "a key beside a role outside the list",
        0,
        'role = "register"\nregister',
        'role = "registry"\nregister',
        ("TL-01", "sources[2].role"),
    ),
]


@pytest.mark.parametrize(
    ("number", "old", "new", "refusal"),
    [row[1:] for row in KEY_CASES],
    ids=[row[0] for row in KEY_CASES],
)
def test_a_register_key_of_the_wrong_shape_is_refused_once(tmp_path, number, old, new, refusal) -> None:
    root = copy_good(tmp_path)
    change(root, event_file(number), old, new)
    check, field = refusal
    assert refused(validate(root)) == {(check, event_file(number), field)}


def test_a_register_key_beside_no_role_is_left_to_the_missing_role(tmp_path) -> None:
    # The role's absence is the schema check's. The key beside it is not
    # refused again.
    root = copy_good(tmp_path)
    change(root, event_file(0), 'role = "register"\nregister', "register")
    assert refused(validate(root)) == {("CK-27", event_file(0), "sources[2].role")}


# TL-09 is not built. What it would read is worked out.


def test_the_events_that_carry_the_maker_line_go_one_link_down_and_no_further() -> None:
    found = timeline.maker_events(good_events(), good_record()["compiled_with"])
    named = "names the maker or the AI system that the record file names"
    assert found == {
        "EV-0000": f"{named}, as a party",
        "EV-0002": f"{named}, as a source's publisher",
        "EV-0003": "names EV-0002 in its `responds_to`, one link down",
        "EV-0007": f"{named}, in an attribution",
    }
    # EV-0009 names EV-0003, two links down from EV-0002. It does not carry the line.
    assert [item["event"] for item in good_events()["EV-0009"]["responds_to"]] == ["EV-0003"]


def test_the_maker_and_the_system_are_read_from_the_record_file() -> None:
    events = good_events()
    compiled_with = good_record()["compiled_with"]
    only_system = {"system": compiled_with["system"]}
    assert list(timeline.maker_events(events, only_system)) == ["EV-0007"]
    assert timeline.maker_events(events, {"maker": "Example Other Maker"}) == {}
    assert timeline.maker_events(events, None) == {}
    # The module and the checks hold neither name: they read them.
    for name in ("timeline.py", "checks.py", "formats.py"):
        text = (REPO_ROOT / "fleetrecord" / name).read_text(encoding="utf-8")
        assert compiled_with["maker"] not in text and compiled_with["system"] not in text


def test_tl_08_reads_no_publisher(tmp_path) -> None:
    # Two register sources that name one register and two publishers pass.
    root = copy_good(tmp_path)
    change(root, event_file(7), 'publisher = "Example Institute"', 'publisher = "Example Observatory"')
    assert validate(root).refusals == []


def test_the_checks_of_the_timeline_that_are_not_built_are_not_made() -> None:
    built = {check.id for check in CHECKS}
    assert {"TL-01", "TL-02", "TL-03", "TL-05", "TL-08"} <= built
    assert not {"TL-04", "TL-06", "TL-07", "TL-09", "TL-10", "TL-11", "TL-12"} & built
