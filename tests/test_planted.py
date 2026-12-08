"""Check the `planted` command, the planted bad examples, and that the checks
built so far are the ones the spec asks of the steps done.

The examples under `tests/planted/` are invented. Each is a copy of the good
fixture with one thing broken. The tests run offline and make no model calls.

Written by an AI builder session (Claude) in step E2. Step E3 added its checks
and their examples. One of them, for CK-48, adds a file where the others
change one. The correction after step E3 added one example, for CK-45. The
correction after step E4 added one more for CK-45, and rebuilt the examples
for CK-40 and CK-44, which had moved a line's `at` behind its `robots_at`.
The correction after step E5 withdrew CK-44, and removed its example.

Step E6 built four checks, CK-51, CK-52, CK-53 and CK-55, and planted one
example for each. It added files to the good fixture, and so to every
example. Its charts and comparison draw on both registers used for data, so
the example for CK-43, which had made one of them only linked, was refused by
CK-51 and CK-53 too. Step E6 replaced it with an example for the second part
of CK-43, which reads a third register, one that asked to be left out. The
example for CK-52 removes a file, and is validated as a release, because
CK-52 holds only for one.

Step T3 built five of the timeline's checks: TL-01, TL-02, TL-03, TL-05 and
TL-08. They are in the table under "What the timeline adds, as its steps
build it", which has no column for the step that plants each example. It
planted one example for each way each of them refuses, and added the events
and the wave to the good fixture, and so to every example. The example for
TL-05 that points to no event removes a file, as the example for CK-52 does.

Step T5 gave the good fixture a second wave, and the key of a register in each
source of role `register`, and so gave them to every example. It made again
the two examples for TL-08 and the one for TL-03 that changed the files it
changed. It planted three more: one for each new way TL-05 and TL-08 refuse,
and one for the new way the schema check refuses.

Step T5 also built the file of copied fields, which the fetch writes beside a
count file, and a register's `copied` table. It planted eight examples for
them: four for the second part of TL-08, three for the schema check, and one
for CK-11. Six of them add one file of copied fields, as the example for
CK-48 adds a module. The good fixture holds no file of copied fields, and no
register's file in it has a `copied` table.
"""

from __future__ import annotations

import datetime
import ipaddress
import re
import shutil
import tomllib
from pathlib import Path

import pytest

from fleetrecord import detect, fields
from fleetrecord.checks import CHECKS
from fleetrecord.cli import main
from fleetrecord.planted import EXAMPLE_NAME, run_planted
from fleetrecord.validator import validate
from support import (
    GOOD,
    INCIDENTS,
    LOG,
    OBSERVATORY,
    RECORD,
    REPO_ROOT,
    change,
    run_command,
)
from test_spec import checks as spec_checks
from test_spec import read, refused_names, subsection_body, table_with_header

PLANTED = REPO_ROOT / "tests" / "planted"
EXAMPLES = sorted(path.name for path in PLANTED.iterdir() if path.is_dir())

# The build steps done so far. The step that builds more checks adds itself here.
STEPS_DONE = {"E2", "E3", "E6", "E7"}

# The examples that add a file to the good fixture, and the file each adds.
# CK-48 reads the package's modules, and the good fixture has none. Step T5
# added six that each add a file of copied fields, and the good fixture has
# none of those either.
COPIED_FIELDS = "data/counts/example-incidents/2031-05-02.copied.toml"
ADDS_A_FILE = {
    "CK-48-module-imports-network": "fleetrecord/tally.py",
    "CK-11-address-in-copied-field": COPIED_FIELDS,
    "CK-27-copied-folder-not-its-register": "data/counts/example-observatory/2031-05-02.copied.toml",
    "CK-27-copied-name-not-its-date": COPIED_FIELDS,
    "CK-27-copied-value-not-a-string": COPIED_FIELDS,
    "TL-08-copied-field-not-named": COPIED_FIELDS,
    "TL-08-copied-file-of-left-out-register": "data/counts/example-watch/2031-05-02.copied.toml",
}

# The two examples that remove a file of the good fixture: the file each
# removes, the file that says what was broken, and the file refused. The
# record has no comparison, and CK-52 refuses the folder that lacks one. Step
# T3 added the second: an event names in `responds_to` an event whose file is
# removed, and TL-05 refuses the item that names it.
REMOVES_A_FILE = {
    "CK-52-no-comparison": (
        "data/comparisons/incidents-tied-to-ai-agents.toml",
        RECORD,
        "data/comparisons/",
    ),
    "TL-05-no-event": (
        "data/events/EV-0001.toml",
        "data/events/EV-0004.toml",
        "data/events/EV-0004.toml",
    ),
}

# The two examples whose fault shows in another file, or another field, than
# the one changed. In the first, the register's licence is read later than
# before, and a line of the fetch log is refused. Until the correction after
# step E4, it moved that line's `at` earlier instead. CK-45 now refuses a line
# whose robots files are read after its `at`, so that change broke two
# checks. In the second, a line of the fetch log names a register that was
# left out, and CK-43 refuses the line's date, which falls on or after the day
# the register was left out. Until step E6 the example for CK-43 made a
# register only linked and had its count file refused. Step E6 replaced it,
# as the note at the top says.
REFUSED_ELSEWHERE = {
    "CK-40-fetch-before-reading": (OBSERVATORY, LOG),
    "CK-43-fetch-after-left-out": (LOG, LOG),
}

# The checks of the timeline that step T3 built, in the order of their IDs.
# TL-11 and TL-12 are site checks, which step T6 builds. Until 2026-12-05 TL-09
# was mechanical and not built: no field of an event holds the `maker_named`
# line, and the page that prints it is step T6's. Since the owner's answer 1
# of 2026-12-05, after step T3, it is a site check too, which step T6 builds.
TIMELINE_BUILT = ["TL-01", "TL-02", "TL-03", "TL-05", "TL-08"]
TIMELINE_NOT_BUILT: list[str] = []

# The examples planted for a check that holds only for a release.
RELEASE_ONLY = {check.id for check in CHECKS if check.release}

# The blocks reserved for documentation: three for IPv4 and one for IPv6.
DOCUMENTATION_BLOCKS = [
    ipaddress.ip_network(".".join(["192", "0", "2", "0"]) + "/24"),
    ipaddress.ip_network(".".join(["198", "51", "100", "0"]) + "/24"),
    ipaddress.ip_network(".".join(["203", "0", "113", "0"]) + "/24"),
    ipaddress.ip_network(":".join(["2001", "db8", "", ""]) + "/32"),
]


def planted_for(example: str) -> str:
    named = EXAMPLE_NAME.fullmatch(example)
    assert named, f"{example} is not named for a check"
    return named.group(1)


def toml_files(root: Path) -> list[Path]:
    return sorted(root.rglob("*.toml"))


def all_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*") if path.is_file())


def differences(good: object, other: object, path: fields.FieldPath = ()) -> list[fields.FieldPath]:
    """The fields in which two parsed files differ, each named once, at the
    highest place where they part."""
    if isinstance(good, dict) and isinstance(other, dict):
        found = []
        for name in sorted(set(good) | set(other)):
            if name not in good or name not in other:
                found.append((*path, name))
            else:
                found.extend(differences(good[name], other[name], (*path, name)))
        return found
    if isinstance(good, list) and isinstance(other, list):
        found = []
        for position in range(max(len(good), len(other))):
            if position >= len(good) or position >= len(other):
                found.append((*path, position))
            else:
                found.extend(differences(good[position], other[position], (*path, position)))
        return found
    return [] if good == other and type(good) is type(other) else [path]


# The checks built so far


def timeline_checks() -> list[dict[str, str]]:
    """The rows of the table of the timeline's checks."""
    body = subsection_body(read("SPEC.md"), "What the timeline adds, as its steps build it")
    rows = table_with_header(
        body, ["Check", "Name", "Kind", "What it refuses, or what the owner confirms"]
    )
    return [dict(zip(["id", "name", "kind", "what"], row)) for row in rows]


def test_the_checks_built_are_the_ones_the_spec_asks_of_the_steps_done() -> None:
    asked = {
        row["id"]: row
        for row in spec_checks()
        if re.match(r"Required in (E\d+)\b", row["planted"])
        and re.match(r"Required in (E\d+)\b", row["planted"]).group(1) in STEPS_DONE
    }
    assert sorted(asked) == sorted([
        "CK-07",
        "CK-10",
        "CK-11",
        "CK-27",
        "CK-28",
        "CK-39",
        "CK-40",
        # The checks of step E3: the count files, the fetch log and the network.
        # Step E3 built CK-44 too. The correction after step E5 withdrew it.
        "CK-42",
        "CK-43",
        "CK-45",
        "CK-47",
        "CK-48",
        # The checks of step E6: the chart files and the comparison files.
        "CK-51",
        "CK-52",
        "CK-53",
        "CK-55",
        # The checks of step E7: the page texts and the list of updates.
        "CK-16",
        "CK-21",
        "CK-56",
    ])
    assert [check.id for check in CHECKS] == sorted(asked) + TIMELINE_BUILT
    # Only CK-52 holds for a release alone: "With `--release`", the spec says.
    assert RELEASE_ONLY == {"CK-52"}
    assert asked["CK-52"]["what"].startswith("With `--release`:")
    for check in CHECKS:
        if check.id in asked:
            assert check.name == asked[check.id]["name"], check.id
            assert asked[check.id]["kind"] == "mechanical", check.id
    # The timeline's checks that are mechanical and not site checks are the
    # ones built. Until 2026-12-05 TL-09 was one of them too.
    timeline = {row["id"]: row for row in timeline_checks()}
    mechanical = [key for key, row in timeline.items() if row["kind"] == "mechanical"]
    assert mechanical == sorted(TIMELINE_BUILT + TIMELINE_NOT_BUILT)
    for check in CHECKS:
        if check.id in timeline:
            assert check.name == timeline[check.id]["name"], check.id


def test_the_withdrawn_check_is_not_built_and_has_no_example() -> None:
    # The spec keeps CK-44's row, marked withdrawn. The validator does not
    # make it, and nothing is planted for it.
    withdrawn = [row for row in spec_checks() if row["kind"] == "withdrawn"]
    assert [row["id"] for row in withdrawn] == ["CK-44"]
    assert "CK-44" not in {check.id for check in CHECKS}
    assert "fetch-a-day-apart" not in {check.name for check in CHECKS}
    assert not [example for example in EXAMPLES if planted_for(example) == "CK-44"]
    assert not (PLANTED / "CK-44-second-fetch-within-a-day").exists()


# The command, on the repository's own examples


def test_planted_passes_on_the_repositorys_own_examples() -> None:
    """Exit criterion 3 of the spec, for the checks built so far."""
    outcome = run_planted(REPO_ROOT)
    assert outcome.passed, "\n".join(outcome.lines)
    for example in EXAMPLES:
        check = planted_for(example)
        assert f"ok      {example}: refused by {check} and by no other check" in outcome.lines
    assert outcome.lines[-1] == (
        f"planted: {len(CHECKS)} checks built, {len(EXAMPLES)} example folders, 0 failed"
    )


def test_every_check_built_has_a_planted_example() -> None:
    assert {planted_for(example) for example in EXAMPLES} == {check.id for check in CHECKS}


def test_the_ip_address_check_has_one_ipv4_example_and_one_ipv6_example() -> None:
    assert [example for example in EXAMPLES if planted_for(example) == "CK-07"] == [
        "CK-07-ipv4",
        "CK-07-ipv6",
    ]
    messages = {
        example: [refusal.message for refusal in validate(PLANTED / example).refusals]
        for example in ("CK-07-ipv4", "CK-07-ipv6")
    }
    assert messages == {
        "CK-07-ipv4": ["holds an IPv4 address"],
        "CK-07-ipv6": ["holds an IPv6 address"],
    }


def test_the_register_check_has_an_example_for_each_of_its_two_parts() -> None:
    # The second example is for the rule on a register that states no licence,
    # which the spec gives since 2026-11-22, after step E2, as a proposal.
    assert [example for example in EXAMPLES if planted_for(example) == "CK-39"] == [
        "CK-39-data-without-open-licence",
        "CK-39-named-licence-with-no-address",
    ]
    messages = {
        example: [refusal.message for refusal in validate(PLANTED / example).refusals]
        for example in EXAMPLES
        if planted_for(example) == "CK-39"
    }
    assert messages == {
        "CK-39-data-without-open-licence": [
            "the register is used for data, and its licence is not marked open"
        ],
        "CK-39-named-licence-with-no-address": [
            "the register names a licence, and this is `none`"
        ],
    }


# The examples of step E3, each with the one line the validator prints for it.
# Three checks have two examples, for two parts of what they refuse. The
# `planted` command wants one example for each check and would not miss the
# second, so this test names them all.
STEP_E3_EXAMPLES = {
    "CK-40-fetch-before-reading": (
        "CK-40 data/fetches.toml fetch[2].at: is dated before the register's licence was "
        "first read in full"
    ),
    "CK-42-empty-credit": (
        "CK-42 data/registers/example-observatory.toml credit: the register is used for "
        "data, and its credit is empty"
    ),
    "CK-42-line-for-no-register": (
        'CK-42 data/fetches.toml fetch[3].register: names the register "example-archive", '
        "which has no file under `data/registers/`"
    ),
    # The example of step E3 for CK-43 stood here until step E6 replaced it.
    # Its replacement is among the examples of step E6.
    # The example for CK-44 stood here until the correction after step E5
    # withdrew that check and removed its example.
    "CK-45-fetched-against-robots": (
        "CK-45 data/fetches.toml fetch[3].addresses: names an address as fetched, and the "
        "line's robots check did not allow the fetch"
    ),
    "CK-45-unread-yet-allowed": (
        "CK-45 data/fetches.toml fetch[4].robots_allows: says the robots files allowed the "
        "fetch, and the line names a host whose robots file could not be read"
    ),
    "CK-47-count-changed-by-hand": (
        "CK-47 data/counts/example-incidents/2031-05-02.toml -: its content hash is not the "
        "one its line of the fetch log records: the file was made or changed by hand"
    ),
    "CK-48-module-imports-network": (
        "CK-48 fleetrecord/tally.py line 3: imports `urllib.request`, a module that opens "
        "network connections: only the fetch command may"
    ),
}

STEP_E2_EXAMPLES = [
    "CK-07-ipv4",
    "CK-07-ipv6",
    "CK-10-named-secret",
    "CK-11-address-in-text",
    "CK-27-unknown-field",
    "CK-28-unlisted-reader",
    "CK-39-data-without-open-licence",
    "CK-39-named-licence-with-no-address",
    "CK-40-terms-not-read-in-full",
]


# The example of the correction after step E3, with its one line. CK-45 then
# has three examples: the two of step E3, and this one for a clause the
# correction added.
AFTER_STEP_E3_EXAMPLES = {
    "CK-45-absent-yet-unread": (
        "CK-45 data/fetches.toml fetch[4].robots_absent[1]: names a host that the line also "
        "names under `robots_unread`: a host cannot both have no robots file and have one "
        "that could not be read"
    ),
}


# The example of the correction after step E4, with its one line. It is for
# one of the three clauses that correction added to CK-45.
AFTER_STEP_E4_EXAMPLES = {
    "CK-45-number-repeated": (
        "CK-45 data/fetches.toml fetch[4].n: is not this line's place in the log: the lines "
        "are numbered 1, 2, 3, with no gap and no repeat"
    ),
}


# The examples of step E6, each with the one line the validator prints for
# it. The first replaces the example of step E3 for CK-43. The example for
# CK-52 is validated as a release.
STEP_E6_EXAMPLES = {
    "CK-43-fetch-after-left-out": (
        "CK-43 data/fetches.toml fetch[3].at: is on or after the day the register was left out"
    ),
    "CK-51-one-series": (
        "CK-51 data/comparisons/incidents-tied-to-ai-agents.toml series: holds 1 series: a "
        "comparison sets two or more side by side"
    ),
    "CK-52-no-comparison": (
        "CK-52 data/comparisons/ -: a release needs at least one comparison, and there is none"
    ),
    "CK-53-series-of-another-register": (
        'CK-53 data/charts/example-incidents-by-month.toml series[2]: names the series '
        '"agent-led", which the register\'s file does not define'
    ),
    "CK-55-three-dimensional": (
        "CK-55 data/charts/example-observatory-by-month.toml form: is not one of `line`, `bars`"
    ),
}


# The examples of step E7, each with the one line the validator prints for
# it. Three are for the checks step E7 built. Two are for the part of CK-11
# that step E7 built with the page texts: an address outside a link in a page
# text, and a link in a file under `data/`.
STEP_E7_EXAMPLES = {
    "CK-11-address-outside-link": (
        "CK-11 pages/about.toml sections[13].paragraphs[1]: holds a web address with a scheme "
        "and a path, outside an address field"
    ),
    "CK-11-link-in-data": (
        "CK-11 data/charts/example-observatory-by-month.toml title: holds a link written "
        "`[words](address)`: a link may stand only in a text of a file under `pages/`"
    ),
    "CK-16-line-missing": "CK-16 pages/notices.toml sections: lacks the line `ai_help`",
    "CK-21-maker-not-named": (
        "CK-21 pages/about.toml sections[11].paragraphs: the section `compiled-with` does not "
        "name the company that makes it, as `compiled_with.maker` in the record file gives it"
    ),
    "CK-21-section-missing": "CK-21 pages/about.toml sections: lacks the section `out-of-scope`",
    "CK-56-two-charts": "CK-56 data/updates.toml update[1].chart: names 2 where one is wanted",
}


# The examples of step T3, one for each way each check it built refuses,
# each with the one line the validator prints for it. TL-08 has no example
# for a register whose licence is not open: CK-39 refuses that register, and
# TL-08 leaves the fault to it.
STEP_T3_EXAMPLES = {
    "TL-01-date-after-last-checked": (
        "TL-01 data/events/EV-0006.toml date: is in the future: it is after the event's "
        "`publication.last_checked`, the day a reader last checked the event against its sources"
    ),
    "TL-01-kind-outside-list": (
        "TL-01 data/events/EV-0001.toml kind: is not one of `incident`, `vulnerability`, "
        "`research`, `guidance`, `legal`"
    ),
    "TL-01-month-not-first-day": (
        "TL-01 data/events/EV-0008.toml date: is not the first day of its month: where the "
        "precision is `month`, the date is the first day of the month"
    ),
    "TL-01-no-ai-item": "TL-01 data/events/EV-0001.toml ai: holds 0 items, and it holds 1 or more",
    "TL-01-no-sentence": "TL-01 data/events/EV-0001.toml sentence: required field is missing",
    "TL-01-rule-outside-list": (
        "TL-01 data/events/EV-0006.toml included_by[3]: is not a whole number from 1 to 7"
    ),
    "TL-02-no-quote": (
        "TL-02 data/events/EV-0006.toml ai[1]: says `reason` and has no quote: such an item "
        "gives the source's own words"
    ),
    "TL-02-quote-too-long": (
        "TL-02 data/events/EV-0006.toml ai[1].quote: holds 19 words: a quote is one short "
        "phrase of no more than 15 words"
    ),
    "TL-02-source-not-in-event": (
        'TL-02 data/events/EV-0004.toml ai[1].source: names the source "s2", which is not a '
        "source of this event"
    ),
    "TL-02-source-unread": (
        'TL-02 data/events/EV-0008.toml ai[3].source: names the source "s3", which nobody has '
        "read: it has no reading, and a source nobody has read has no `ai` item"
    ),
    "TL-03-hedge-dropped": (
        'TL-03 data/events/EV-0007.toml ai_line: is not the line that the rule under "Timeline '
        "point 2\" gives for this event's `ai` items, which is \"The source says, with a hedge, "
        'that AI was used."'
    ),
    "TL-05-dated-later": (
        "TL-05 data/events/EV-0004.toml responds_to[1].event: points to EV-0006, which is dated "
        "later than this event: an event responds only to an event dated on or before its own "
        "date"
    ),
    "TL-05-itself": (
        "TL-05 data/events/EV-0004.toml responds_to[1].event: points to this event itself"
    ),
    "TL-05-no-event": (
        'TL-05 data/events/EV-0004.toml responds_to[1].event: names the event "EV-0001", which '
        "has no file under `data/events/`"
    ),
    "TL-05-no-quote": (
        "TL-05 data/events/EV-0005.toml responds_to[1].quote: required field is missing"
    ),
    "TL-05-no-reading": (
        'TL-05 data/events/EV-0005.toml responds_to[1].rests_on: names no reading of the source '
        '"s1", whose words name the earlier event'
    ),
    "TL-05-source-not-in-event": (
        'TL-05 data/events/EV-0005.toml responds_to[1].source: names the source "s2", which is '
        "not a source of this event"
    ),
    "TL-05-wave-not-a-file": (
        'TL-05 data/events/EV-0008.toml wave[1]: names the wave "the Example Console", which has '
        "no file under `data/waves/`"
    ),
    # Step T5 made these two again. A source of role `register` now names
    # its register's key, and TL-08 reads the register by that key. Until
    # then each changed the source's `publisher`, and TL-08 refused that.
    "TL-08-left-out-register": (
        'TL-08 data/events/EV-0000.toml sources[2].register: names the register '
        '"example-watch", whose `use` is `left_out`: a source of role `register` is a record of '
        "a register used for data, under an open licence"
    ),
    "TL-08-no-register": (
        'TL-08 data/events/EV-0007.toml sources[2].register: names the register '
        '"example-archive", which has no file under `data/registers/`: a source of role '
        "`register` is a record of a register used for data, under an open licence"
    ),
}


# The examples of step T5, each with the one line the validator prints for
# it: a `responds_to` quote of more than 15 words, by the owner's answer 8 of
# 2026-12-05; a source of role `register` without its register's key, by the
# owner's answer 3; and a source of another role that names one.
STEP_T5_EXAMPLES = {
    "CK-27-register-key-on-secondary-source": (
        'CK-27 data/events/EV-0008.toml sources[3].register: is not allowed here: it is allowed '
        'only beside `role = "register"`'
    ),
    "TL-05-quote-too-long": (
        "TL-05 data/events/EV-0005.toml responds_to[1].quote: holds 17 words: the words that "
        "name an earlier event are no more than 15"
    ),
    "TL-08-no-register-key": (
        "TL-08 data/events/EV-0000.toml sources[2].register: required field is missing: it is "
        'required beside `role = "register"`'
    ),
    # The file of copied fields and a register's `copied` table.
    "CK-11-address-in-copied-field": (
        f"CK-11 {COPIED_FIELDS} record[2].kind: holds a web address with a scheme and a path, "
        "outside an address field"
    ),
    "CK-27-copied-folder-not-its-register": (
        "CK-27 data/counts/example-observatory/2031-05-02.copied.toml register: the file names "
        "one register, and the folder it is in names another"
    ),
    "CK-27-copied-name-not-its-date": (
        f"CK-27 {COPIED_FIELDS} fetched: the file's name is not this date followed by "
        "`.copied.toml`, or by a hyphen, a number from 2 and `.copied.toml`"
    ),
    "CK-27-copied-value-not-a-string": (
        f"CK-27 {COPIED_FIELDS} record[2].reported: is not a string or a list of strings"
    ),
    "TL-08-copied-field-not-named": (
        f"TL-08 {COPIED_FIELDS} record[2].title: is a field that the file's `copied` table does "
        'not name: only the fields that "Timeline point 4" lists are copied'
    ),
    "TL-08-copied-file-of-left-out-register": (
        "TL-08 data/counts/example-watch/2031-05-02.copied.toml register: names a register whose "
        "`use` is `left_out`: fields are copied only from a register used for data, under an "
        "open licence"
    ),
    "TL-08-copied-key-not-listed": (
        "TL-08 data/registers/example-incidents.toml copied.title: is not one of the things "
        'that "Timeline point 4" lists, and no other field is copied: the keys are '
        "`identifier`, `dates`, `precision`, `kind`, `sources` and `ai`"
    ),
    "TL-08-copied-table-on-left-out-register": (
        "TL-08 data/registers/example-watch.toml copied: is given, and the register's `use` is "
        "`left_out`: fields are copied only from a register used for data, under an open "
        "licence"
    ),
}


def validated(example: str):
    """An example, validated as its check asks: as a release for a check that
    holds only for one."""
    return validate(PLANTED / example, release=planted_for(example) in RELEASE_ONLY)


def test_every_example_of_steps_e2_to_e6_is_there_and_the_later_ones_say_what_they_should() -> None:
    assert EXAMPLES == sorted(
        [
            *STEP_E2_EXAMPLES,
            *STEP_E3_EXAMPLES,
            *AFTER_STEP_E3_EXAMPLES,
            *AFTER_STEP_E4_EXAMPLES,
            *STEP_E6_EXAMPLES,
            *STEP_E7_EXAMPLES,
            *STEP_T3_EXAMPLES,
            *STEP_T5_EXAMPLES,
        ]
    )
    lines = {
        **STEP_E3_EXAMPLES,
        **AFTER_STEP_E3_EXAMPLES,
        **AFTER_STEP_E4_EXAMPLES,
        **STEP_E6_EXAMPLES,
        **STEP_E7_EXAMPLES,
        **STEP_T3_EXAMPLES,
        **STEP_T5_EXAMPLES,
    }
    for example, line in lines.items():
        assert [refusal.line() for refusal in validated(example).refusals] == [line]
    assert [example for example in EXAMPLES if planted_for(example) == "CK-45"] == [
        "CK-45-absent-yet-unread",
        "CK-45-fetched-against-robots",
        "CK-45-number-repeated",
        "CK-45-unread-yet-allowed",
    ]
    # Each check of step E3 that stands has an example, and the second part
    # of CK-40 has one. CK-44 was withdrawn after step E5. The example of
    # step E3 for CK-43 was replaced in step E6.
    checks_planted = {planted_for(example) for example in STEP_E3_EXAMPLES}
    assert checks_planted == {"CK-40", "CK-42", "CK-45", "CK-47", "CK-48"}
    checks_planted = {planted_for(example) for example in STEP_E6_EXAMPLES}
    assert checks_planted == {"CK-43", "CK-51", "CK-52", "CK-53", "CK-55"}
    checks_planted = {planted_for(example) for example in STEP_E7_EXAMPLES}
    assert checks_planted == {"CK-11", "CK-16", "CK-21", "CK-56"}
    checks_planted = {planted_for(example) for example in STEP_T3_EXAMPLES}
    assert checks_planted == set(TIMELINE_BUILT)
    checks_planted = {planted_for(example) for example in STEP_T5_EXAMPLES}
    assert checks_planted == {"CK-11", "CK-27", "TL-05", "TL-08"}
    # TL-08 has an example for each way its second part refuses.
    assert [example for example in STEP_T5_EXAMPLES if example.startswith("TL-08-copied-")] == [
        "TL-08-copied-field-not-named",
        "TL-08-copied-file-of-left-out-register",
        "TL-08-copied-key-not-listed",
        "TL-08-copied-table-on-left-out-register",
    ]
    # The example for CK-52 is refused only when it is validated as a release.
    assert validate(PLANTED / "CK-52-no-comparison").refusals == []


@pytest.mark.parametrize("example", EXAMPLES)
def test_each_planted_example_alone_is_refused_by_its_own_check_and_no_other(
    example: str,
) -> None:
    result = validated(example)
    assert {refusal.check for refusal in result.refusals} == {planted_for(example)}
    assert len(result.refusals) == 1


@pytest.mark.parametrize("example", EXAMPLES)
def test_each_planted_example_is_a_copy_of_the_good_fixture_with_one_thing_broken(
    example: str,
) -> None:
    root = PLANTED / example
    names = [path.relative_to(GOOD).as_posix() for path in all_files(GOOD)]
    held = [path.relative_to(root).as_posix() for path in all_files(root)]
    changed = [
        name
        for name in names
        if name in held and (root / name).read_bytes() != (GOOD / name).read_bytes()
    ]
    (refusal,) = validated(example).refusals
    if example in REMOVES_A_FILE:
        # One file is removed. The one other file that differs says what was
        # broken, in a comment, and holds what it held.
        removed, marked, refused = REMOVES_A_FILE[example]
        assert sorted(held) == sorted(name for name in names if name != removed)
        assert changed == [marked]
        good = tomllib.loads((GOOD / marked).read_text(encoding="utf-8"))
        assert tomllib.loads((root / marked).read_text(encoding="utf-8")) == good
        assert refusal.file == refused
        return
    if example in ADDS_A_FILE:
        # One file is added, and no file of the good fixture is changed.
        added = ADDS_A_FILE[example]
        assert sorted(held) == sorted([*names, added])
        assert changed == []
        assert refusal.file == added
        return
    assert held == names
    assert len(changed) == 1, changed
    good = tomllib.loads((GOOD / changed[0]).read_text(encoding="utf-8"))
    broken = tomllib.loads((root / changed[0]).read_text(encoding="utf-8"))
    parted = differences(good, broken)
    assert len(parted) == 1, parted
    if example in REFUSED_ELSEWHERE:
        assert (changed[0], refusal.file) == REFUSED_ELSEWHERE[example]
        return
    # The one refusal names the file that was changed. It names the field
    # that was broken or the list that holds it, or the file as a whole.
    assert refusal.file == changed[0]
    place = fields.show(parted[0])
    assert (
        refusal.field == "-"
        or place.startswith(refusal.field)
        or refusal.field.startswith(place)
    ), (place, refusal.field)


def test_the_examples_that_are_not_one_changed_field_of_one_refused_file_exist() -> None:
    assert set(ADDS_A_FILE) | set(REMOVES_A_FILE) | set(REFUSED_ELSEWHERE) <= set(EXAMPLES)


@pytest.mark.parametrize("example", EXAMPLES)
def test_each_planted_example_says_what_it_is_and_what_was_broken(example: str) -> None:
    root = PLANTED / example
    check = next(check for check in CHECKS if check.id == planted_for(example))
    marked = [
        path
        for path in all_files(root)
        if f"# Planted bad example for {check.id} ({check.name})." in path.read_text("utf-8")
    ]
    assert len(marked) == 1
    lines = marked[0].read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("# Invented example.")
    assert lines[1].startswith(f"# Planted bad example for {check.id} ({check.name}). ")
    assert "a copy of tests/fixtures/good with one thing broken: " in lines[1]


def test_the_command_runs_as_python_m_fleetrecord_and_exits_zero() -> None:
    ran = run_command("planted")
    assert ran.returncode == 0, ran.stdout
    assert ran.stdout.splitlines()[-1].endswith("0 failed")
    assert ran.stdout.count("\nok      ") + ran.stdout.startswith("ok      ") == len(EXAMPLES)
    assert "FAILED" not in ran.stdout


def test_one_planted_example_alone_makes_validate_exit_non_zero() -> None:
    # An example for a check that holds only for a release is seen with
    # `--release`. Its refusal names the folder that lacks what a release
    # needs, and that folder is not in the example.
    for example in EXAMPLES:
        release = ["--release"] if planted_for(example) in RELEASE_ONLY else []
        ran = run_command("validate", *release, "--root", str(PLANTED / example))
        assert ran.returncode == 1, example
        (line,) = ran.stdout.splitlines()
        check, file = line.split(" ")[:2]
        assert check == planted_for(example), line
        if release:
            assert file.endswith("/") and not (PLANTED / example / file).exists(), line
            assert run_command("validate", "--root", str(PLANTED / example)).returncode == 0
        else:
            assert (PLANTED / example / file).is_file(), line


# The command, where a condition does not hold. Each test works on a copy.


def copy_planted(folder: Path) -> Path:
    root = folder / "copy"
    shutil.copytree(PLANTED, root / "tests" / "planted")
    return root


def plant(root: Path, name: str) -> Path:
    """One more example in a copy: the good fixture, with nothing broken yet."""
    example = root / "tests" / "planted" / name
    shutil.copytree(GOOD, example)
    return example


def failed(root: Path) -> list[str]:
    outcome = run_planted(root)
    assert not outcome.passed
    return [line for line in outcome.lines if line.startswith("FAILED")]


def test_the_copy_passes_before_anything_is_changed(tmp_path: Path) -> None:
    assert run_planted(copy_planted(tmp_path)).passed


def test_planted_fails_when_a_check_has_no_example(tmp_path: Path) -> None:
    # Until the correction after step E5 withdrew CK-44, this test removed
    # that check's example. It now removes the one example of CK-43.
    root = copy_planted(tmp_path)
    shutil.rmtree(root / "tests" / "planted" / "CK-43-fetch-after-left-out")
    assert failed(root) == ["FAILED  CK-43 no-data-from-unused: no planted example"]
    # One of two examples of a check is enough for the command.
    shutil.rmtree(root / "tests" / "planted" / "CK-07-ipv6")
    assert failed(root) == ["FAILED  CK-43 no-data-from-unused: no planted example"]


def test_planted_fails_on_an_example_for_the_withdrawn_check(tmp_path: Path) -> None:
    # An example planted for CK-44 now names a check the validator does not
    # make, and the command says so.
    root = copy_planted(tmp_path)
    plant(root, "CK-44-second-fetch-within-a-day")
    assert failed(root) == [
        "FAILED  CK-44-second-fetch-within-a-day: planted for CK-44, which the validator "
        "does not build"
    ]


def test_planted_fails_when_there_are_no_examples_at_all(tmp_path: Path) -> None:
    lines = failed(tmp_path)
    assert lines[0] == "FAILED  tests/planted: no such folder"
    assert lines[1:] == [f"FAILED  {check.id} {check.name}: no planted example" for check in CHECKS]
    (tmp_path / "tests" / "planted").mkdir(parents=True)
    assert failed(tmp_path) == lines[1:]


def test_planted_fails_when_an_example_is_not_refused(tmp_path: Path) -> None:
    root = copy_planted(tmp_path)
    plant(root, "CK-27-nothing-broken")
    assert failed(root) == ["FAILED  CK-27-nothing-broken: not refused"]


def test_planted_fails_when_an_example_is_refused_by_another_check_too(tmp_path: Path) -> None:
    root = copy_planted(tmp_path)
    example = plant(root, "CK-27-two-things-broken")
    change(example, INCIDENTS, 'format = "csv"\n', 'format = "csv"\nnotes = "Invented."\n')
    change(example, INCIDENTS, "open_licence = true\n", "open_licence = false\n")
    assert failed(root) == [
        "FAILED  CK-27-two-things-broken: refused by CK-27, and also by CK-39"
    ]


def test_planted_fails_when_an_example_is_refused_only_by_another_check(tmp_path: Path) -> None:
    root = copy_planted(tmp_path)
    example = plant(root, "CK-27-wrong-check")
    change(example, INCIDENTS, "open_licence = true\n", "open_licence = false\n")
    assert failed(root) == ["FAILED  CK-27-wrong-check: refused by CK-39, and not by CK-27"]


def test_planted_fails_on_an_example_for_a_check_that_is_not_built(tmp_path: Path) -> None:
    root = copy_planted(tmp_path)
    plant(root, "CK-15-not-built-yet")
    assert failed(root) == [
        "FAILED  CK-15-not-built-yet: planted for CK-15, which the validator does not build"
    ]


@pytest.mark.parametrize("name", ["ipv4", "ck-07-lower-case", "CK-07", "CK-07_ipv4", "CK-7-ipv4"])
def test_planted_fails_on_a_folder_not_named_for_a_check(tmp_path: Path, name: str) -> None:
    root = copy_planted(tmp_path)
    plant(root, name)
    assert failed(root) == [
        f"FAILED  {name}: its name does not start with a check's ID and a hyphen"
    ]


def test_a_file_beside_the_example_folders_is_not_an_example(tmp_path: Path) -> None:
    root = copy_planted(tmp_path)
    (root / "tests" / "planted" / "note.txt").write_text("an invented note\n", encoding="utf-8")
    assert run_planted(root).passed


def test_the_command_exits_one_when_a_condition_does_not_hold(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = copy_planted(tmp_path)
    assert main(["planted", "--root", str(root)]) == 0
    capsys.readouterr()
    plant(root, "CK-27-nothing-broken")
    assert main(["planted", "--root", str(root)]) == 1
    printed = capsys.readouterr().out.splitlines()
    assert "FAILED  CK-27-nothing-broken: not refused" in printed
    assert printed[-1] == (
        f"planted: {len(CHECKS)} checks built, {len(EXAMPLES) + 1} example folders, 1 failed"
    )
    assert main(["planted", "--root", str(tmp_path / "missing")]) == 2


# What the fixtures and the planted examples hold

INVENTED_FILES = all_files(GOOD) + all_files(PLANTED)


def dates_in(value: object) -> list[datetime.date]:
    if isinstance(value, dict):
        return [found for inner in value.values() for found in dates_in(inner)]
    if isinstance(value, list):
        return [found for inner in value for found in dates_in(inner)]
    return [value] if isinstance(value, datetime.date) else []


def test_there_are_fixtures_and_examples_to_look_at() -> None:
    # The record file, two registers, two count files and the fetch log. Step
    # E6 added a third register, two charts, a comparison and four page texts.
    # Step E7 added the list of updates and the email's fixed words. Step T3
    # added ten events and a wave. Step T5 added a second wave.
    assert len(toml_files(GOOD)) == 6 + 8 + 2 + 12 == len(all_files(GOOD))
    # Step T5's examples that add a file add a TOML file. The example for
    # CK-48 adds a module.
    added_toml = [name for name in ADDS_A_FILE.values() if name.endswith(".toml")]
    assert len(added_toml) == len(ADDS_A_FILE) - 1 == 6
    assert len(toml_files(PLANTED)) == 28 * len(EXAMPLES) + len(added_toml) - len(REMOVES_A_FILE)
    assert len(all_files(PLANTED)) == 28 * len(EXAMPLES) + len(ADDS_A_FILE) - len(REMOVES_A_FILE)


@pytest.mark.parametrize(
    "path", INVENTED_FILES, ids=[path.relative_to(REPO_ROOT).as_posix() for path in INVENTED_FILES]
)
def test_every_fixture_and_planted_file_is_labelled_invented_and_set_in_2031(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("# Invented example."), path
    # The one file that is not TOML is the planted module, which holds no date.
    found = dates_in(tomllib.loads(text)) if path.suffix == ".toml" else []
    assert all(date.year == 2031 for date in found), found
    # Every web address is on a host under `.example`.
    hosts = re.findall(r"://(?:[^/\s\"@]*@)?([^/\s\":]+)", text)
    assert all(host.endswith(".example") for host in hosts), hosts
    # None of the parties in the record's first drafts is named.
    assert refused_names(text) == []


def test_only_the_planted_ip_examples_hold_an_ip_address_and_it_is_a_documentation_one() -> None:
    holding = {}
    for path in INVENTED_FILES:
        text = path.read_text(encoding="utf-8")
        found = detect.ipv4_addresses(text) + detect.ipv6_addresses(text)
        if found:
            holding[path.relative_to(PLANTED).parts[0]] = found
    assert sorted(holding) == ["CK-07-ipv4", "CK-07-ipv6"]
    for found in holding.values():
        assert len(found) == 1
        address = ipaddress.ip_address(found[0])
        assert any(address in block for block in DOCUMENTATION_BLOCKS), found


def test_only_the_planted_credential_example_is_credential_shaped_and_it_says_fake() -> None:
    # The run rule is looked at through the validator, because the spec lifts
    # it for the hashes that the count files and the fetch log hold.
    refused_for_it = [
        root.name
        for root in [GOOD, *(PLANTED / example for example in EXAMPLES)]
        if any(refusal.check == "CK-10" for refusal in validate(root).refusals)
    ]
    assert refused_for_it == ["CK-10-named-secret"]
    # The other three shapes are looked for in the whole text, comments included.
    holding = []
    for path in INVENTED_FILES:
        text = path.read_text(encoding="utf-8")
        if detect.credential_shapes(text, run_rule=False):
            holding.append(path.relative_to(PLANTED).parts[0])
            assert "FAKE" in text
    assert holding == ["CK-10-named-secret"]


def test_the_only_long_runs_in_the_fixtures_are_the_hashes_and_paths_the_spec_names() -> None:
    lifted = {"copy_sha256", "counts_sha256", "counts_file"}
    for path in INVENTED_FILES:
        if path.suffix != ".toml":
            assert not detect.has_long_run(path.read_text(encoding="utf-8")), path
            continue
        content = tomllib.loads(path.read_text(encoding="utf-8"))
        holding = {
            place[-1] for place, text in fields.strings(content) if detect.has_long_run(text)
        }
        assert holding <= lifted, (path, holding - lifted)


def test_the_package_and_its_tests_hold_no_ip_address_and_name_no_refused_party() -> None:
    sources = sorted((REPO_ROOT / "fleetrecord").glob("*.py"))
    sources += [
        REPO_ROOT / "tests" / name
        for name in (
            "conftest.py",
            "netblock.py",
            "standins.py",
            "support.py",
            "test_counting.py",
            "test_counts.py",
            "test_data.py",
            "test_detect.py",
            "test_fetch.py",
            "test_frame.py",
            "test_formats.py",
            "test_network.py",
            "test_planted.py",
            "test_charts.py",
            "test_build.py",
            "test_sitecheck.py",
            "test_timeline.py",
            # Since step T5.
            "test_copied.py",
            "blocked/sitecustomize.py",
        )
    ]
    assert len(sources) >= 40
    for path in sources:
        text = path.read_text(encoding="utf-8")
        assert detect.ipv4_addresses(text) == [], path.name
        assert detect.ipv6_addresses(text) == [], path.name
        assert refused_names(text) == [], path.name
