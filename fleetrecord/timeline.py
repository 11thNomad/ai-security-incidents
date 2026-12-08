"""What a timeline event's file gives, worked out with no judgement.

`SPEC.md`, "The timeline", defines an event and a wave. Step T3 built their
formats in the validator, and five of their six mechanical checks. This module
holds what those checks work out, so that the build can use the same code
when step T6 writes the timeline's pages:

- the fixed lists of values that "Timeline point 1" and "Timeline point 2"
  give;
- the line on AI's part, `ai_line`, by the three rules of "Timeline point
  2";
- the days that an event's date covers, by its precision;
- the events that carry the `maker_named` line, by "Timeline point 8" and the
  owner's decision TQ-11.

The rules of "Timeline point 2" leave three points open. Step T3 took a
reading of each, and its report puts each to the owner:

- Where a hedge applies, the spec gives the words of one line alone: "The
  source says, with a hedge, that AI was used." The other two are written
  here in the same way: "The source says, with a hedge, that an AI system was
  affected." and "The source names, with a hedge, AI as a reason."
- Where two or more primary sources say one thing, the line carries the hedge
  only when each of them says it with a hedge. Where one says it without a
  hedge, the line says what that source says.
- Where rule 1 gives two or three lines, they are joined with one space, in
  the order the rule gives.

TL-09 is not built. The event's file has no field for the `maker_named` line,
and the line is printed on the event's page, which step T6 builds. So this
module works out which events need the line, and no check refuses one that
lacks it yet. Step T3's report puts that to the owner.

Written by an AI builder session (Claude) in step T3. Step T5 added the role
whose sources name a register's key, and the note on the length of a
`responds_to` quote.
"""

from __future__ import annotations

import datetime
from collections.abc import Mapping

from fleetrecord import fields

# "Timeline point 1": the five kinds, the two kinds of date and the three
# precisions.
KINDS = ("incident", "vulnerability", "research", "guidance", "legal")
DATE_IS = ("disclosed", "happened")
PRECISIONS = ("day", "month", "year")

# "Timeline point 1": who is speaking in a source.
ROLES = ("primary", "register", "secondary")
PRIMARY = "primary"
# Since step T5, a source of this role names its register's key in a field of
# its own, `register`. That is the owner's answer 3 of 2026-12-05. The owner
# accepted the field's name on 2026-12-07.
REGISTER_ROLE = "register"

# "Timeline point 2": what a source says about AI.
SAYS = ("used", "affected", "reason", "not_mentioned")
NOT_MENTIONED = "not_mentioned"

# "Timeline point 4": the seven inclusion rules, by number, as approved on
# 2026-12-04.
FIRST_RULE = 1
LAST_RULE = 7

# "Timeline point 2": a quote is "at most one short phrase of no more than 15
# words". "Timeline point 3" gives a `responds_to` quote the same limit. TL-02
# refuses a longer `ai` quote. Since step T5, TL-05 refuses a longer
# `responds_to` quote, by the owner's answer 8 of 2026-12-05.
QUOTE_WORDS = 15

# The lines of rule 1, in the order the rule gives them: what a source says,
# the line without a hedge, and the line with one. The spec gives the first
# hedged line. The other two are step T3's reading, as the note above says.
RULE_ONE = (
    ("used", "The source says AI was used.", "The source says, with a hedge, that AI was used."),
    (
        "affected",
        "The source says an AI system was affected.",
        "The source says, with a hedge, that an AI system was affected.",
    ),
    (
        "reason",
        "The source names AI as a reason.",
        "The source names, with a hedge, AI as a reason.",
    ),
)
OTHERS = "Others link it to AI."
NOT_MENTIONED_LINE = "The source does not mention AI."

# The key of the line in `pages/notices.toml` that an event naming the maker
# carries.
MAKER_LINE = "maker_named"


def ai_line(event: Mapping) -> str | None:
    """The line on AI's part that the rules of "Timeline point 2" give for an
    event's `ai` items.

    1. Where a primary source says `used`, `affected` or `reason`, one line
       for each that applies, in that order, each with the hedge where it
       applies.
    2. Otherwise, where a register or a secondary source says any of the
       three, "Others link it to AI."
    3. Otherwise, "The source does not mention AI."

    `None` when the file does not give what the rules read: a source without
    a key or a role from the list, or an item whose source is not a source of
    the event, whose `says` is not from the list, or whose `hedged` is not
    `true` or `false`. The checks that own those faults refuse them.
    """
    sources, items = event.get("sources"), event.get("ai")
    if not isinstance(sources, list) or not isinstance(items, list):
        return None
    roles: dict[str, str] = {}
    for source in sources:
        if not isinstance(source, dict):
            return None
        key, role = source.get("key"), source.get("role")
        if not isinstance(key, str) or role not in ROLES:
            return None
        roles[key] = role
    said: list[tuple[str, str, bool]] = []
    for item in items:
        if not isinstance(item, dict):
            return None
        source, says, hedged = item.get("source"), item.get("says"), item.get("hedged")
        if not isinstance(source, str) or source not in roles:
            return None
        if says not in SAYS or not isinstance(hedged, bool):
            return None
        said.append((roles[source], says, hedged))
    lines = []
    for says, plain, with_hedge in RULE_ONE:
        hedges = [hedged for role, one, hedged in said if role == PRIMARY and one == says]
        if hedges:
            lines.append(with_hedge if all(hedges) else plain)
    if lines:
        return " ".join(lines)
    if any(role != PRIMARY and says != NOT_MENTIONED for role, says, _ in said):
        return OTHERS
    return NOT_MENTIONED_LINE


def first_of_period(day: datetime.date, precision: str) -> bool:
    """Whether a date is the first day of its month or year, where the
    precision is `month` or `year`. A date of precision `day` always is."""
    if precision == "month":
        return day.day == 1
    if precision == "year":
        return (day.month, day.day) == (1, 1)
    return True


def period(day: datetime.date, precision: str) -> tuple[datetime.date, datetime.date] | None:
    """The first and the last day that an event's date covers: the day
    itself, its month or its year. `None` for a precision not in the list."""
    if precision == "day":
        return day, day
    if precision == "month":
        following = datetime.date(day.year + day.month // 12, day.month % 12 + 1, 1)
        return day, following - datetime.timedelta(days=1)
    if precision == "year":
        return day, datetime.date(day.year, 12, 31)
    return None


def event_period(event: Mapping) -> tuple[datetime.date, datetime.date] | None:
    """The days an event's `date` covers, or `None` when the file does not
    give a date and a precision from the list."""
    day, precision = event.get("date"), event.get("precision")
    if type(day) is not datetime.date or precision not in PRECISIONS:
        return None
    return period(day, precision)


def _names(text: object, names: tuple[str, ...]) -> bool:
    """Whether a text holds one of the names, in any case."""
    return isinstance(text, str) and any(name.casefold() in text.casefold() for name in names)


def names_maker(event: Mapping, names: tuple[str, ...]) -> str | None:
    """Where an event names the company or the AI system that the record
    file names: as a party, as a source's publisher, or in an attribution.
    `None` when it names neither in those places.

    A name counts wherever it stands in the text of one of those fields, in
    any case. That errs towards the line: an event that holds the name
    carries it. An attribution names it when any text of the attribution
    holds the name, or when the party it points to does.
    """
    if not names:
        return None
    parties = event.get("parties")
    party_names: dict[str, object] = {}
    for party in parties if isinstance(parties, list) else []:
        if not isinstance(party, dict):
            continue
        if isinstance(party.get("key"), str):
            party_names[party["key"]] = party.get("name")
        if _names(party.get("name"), names):
            return "as a party"
    sources = event.get("sources")
    for source in sources if isinstance(sources, list) else []:
        if isinstance(source, dict) and _names(source.get("publisher"), names):
            return "as a source's publisher"
    attributions = event.get("attributions")
    for attribution in attributions if isinstance(attributions, list) else []:
        if not isinstance(attribution, dict):
            continue
        party = attribution.get("party")
        named_party = party_names.get(party) if isinstance(party, str) else None
        if _names(named_party, names) or any(
            _names(text, names) for _, text in fields.strings(attribution)
        ):
            return "in an attribution"
    return None


def maker_events(events: Mapping[str, Mapping], compiled_with: object) -> dict[str, str]:
    """The events that carry the `maker_named` line, each with the reason.

    An event carries it where it names the company or the AI system that the
    record file's `compiled_with` names, as `names_maker` finds. An event
    whose `responds_to` names such an event carries it too. The line goes one
    link down a chain, and no further, as the owner decided on 2026-12-04
    (TQ-11): an event that names only an event of that second kind does not
    carry it.
    """
    names: tuple[str, ...] = ()
    if isinstance(compiled_with, Mapping):
        names = tuple(
            value.strip()
            for value in (compiled_with.get("maker"), compiled_with.get("system"))
            if isinstance(value, str) and value.strip()
        )
    direct = {}
    for key, event in events.items():
        where = names_maker(event, names)
        if where is not None:
            direct[key] = f"names the maker or the AI system that the record file names, {where}"
    found = dict(direct)
    for key, event in events.items():
        if key in found:
            continue
        links = event.get("responds_to")
        for link in links if isinstance(links, list) else []:
            earlier = link.get("event") if isinstance(link, dict) else None
            if isinstance(earlier, str) and earlier in direct:
                found[key] = f"names {earlier} in its `responds_to`, one link down"
                break
    return dict(sorted(found.items()))
