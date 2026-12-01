"""A second reading of a robots file, by RFC 9309's own rules.

`SPEC.md`, "Fetching and counts", step 3: the fetch command fetches an
address only when the robots file of its host allows it. The command reads
each robots file twice. The first reading is Python's own parser,
`urllib.robotparser`. It does not read every file as RFC 9309 means it: it
takes the first rule that matches and not the longest, it reads `*` and `$`
as plain text, it keeps only the first group for every crawler, and it ends a
group at a blank line. This module is the second reading. The command fetches
an address only when both readings allow it, so this reading can only make
the command stop more often.

This module reads text and nothing else. It opens no connection and imports
no module that opens one. It is given the robots file as text, decoded from
UTF-8 with any byte-order mark removed, and it reads that text as data and
never as instructions.

An AI builder session (Claude) opened RFC 9309 on 2026-11-23 and read it in
full before writing this module. Each rule below names the section of the RFC
it follows:

- The file is a list of lines. A line ends with a carriage return, a line
  feed, or both (2.2, `NL`). A `#` starts a comment that runs to the end of
  the line (2.2, `comment`; 2.2.3). Spaces and tabs around a key and a value
  are not part of them (2.2, `WS`).
- A line is a record when it holds a colon. Its key is matched without regard
  to case: the RFC's own text writes both `User-Agent` and `user-agent`.
- A group is one or more user-agent lines followed by rules. A user-agent
  line after a rule starts a new group (2.1; 2.2, `group`). Empty lines may
  stand anywhere in a group and do not end it (2.2, `group`).
- A record that is not a user-agent line or a rule is passed over. It does
  not end a group (2.2.4).
- A rule that comes before the first user-agent line is in no group, and is
  passed over (2.2.2).
- The command finds the groups that match its product token, without regard
  to case, and combines their rules into one group. If none matches, it
  combines the groups whose user-agent line is `*`. If there are none of
  those either, no rule applies (2.2.1).
- A rule matches when its path pattern matches the address's path from the
  path's first octet. The rule with the most octets wins. When an allow rule
  and a disallow rule are of equal length, the allow rule wins. When no rule
  matches, the address is allowed. `/robots.txt` is always allowed (2.2.2).
- A rule with an empty pattern matches nothing (2.2, `empty-pattern`).
- `*` in a pattern stands for any run of characters, of any length. `$` at
  the end of a pattern says that the path must end there (2.2.3).
- The address and the pattern are compared percent-encoded: a character
  outside ASCII is encoded as its UTF-8 octets, and an encoded octet of an
  unreserved character is decoded (2.2.2). In the address, a `*` or a `$` is
  encoded as `%2A` or `%24`, so a pattern matches it only when it is written
  so (2.2.3).
- The path to match is the address's path, with its query after a `?` when it
  has one, as the RFC's own table of examples gives it (2.2.2).

The RFC leaves some cases open. This module reads them as follows, and the
report of the correction after step E4 lists each:

- The command's product token is the start of its user agent, up to the
  first character that is not a letter, a hyphen or an underscore. The RFC
  says a product token holds only those characters, and should be a part of
  the user agent the crawler sends (2.2.1). A user agent that starts with any
  other character has no product token, and only a `*` group applies to it.
- A user-agent line names every crawler when its value is `*`. Otherwise its
  product token is the start of its value, read the same way. A value such as
  `ExampleBot/0.1` names `ExampleBot`, as the user agent in the RFC's first
  figure does.
- A `$` that is not the last character of a pattern is a plain `$`.
- The length of a rule is the number of octets in its pattern, once the
  pattern is percent-encoded as above. A `*`, and a `$` at the end, each
  count as one octet.
- The RFC says that equivalent allow and disallow rules give way to the allow
  rule. This module reads rules of equal length as equivalent.

The matching runs in time no worse than the length of the pattern times the
length of the path. It uses no regular expression for a pattern, because a
robots file is not to be trusted (3), and a pattern with many `*` could make
a regular expression run for a very long time.

Written by an AI builder session (Claude) for the correction after step E4.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

# What the RFC calls a line end: a carriage return, a line feed, or both.
_LINE_END = re.compile(r"\r\n|\r|\n")
# The spaces the RFC allows around a key and a value.
_SPACE = " \t"
# The start of a product token: letters, hyphens and underscores.
_TOKEN = re.compile(r"[A-Za-z_-]*")
_HEX = re.compile(r"[0-9A-Fa-f]{2}")
# RFC 3986's unreserved characters, which an encoded octet is decoded to.
_UNRESERVED = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")

EVERY_CRAWLER = "*"


@dataclass(frozen=True)
class Rule:
    """One allow or disallow line, with its pattern percent-encoded."""

    allow: bool
    pattern: str


@dataclass
class Group:
    """One group: the product tokens it names, in lower case, and its rules."""

    agents: list[str] = field(default_factory=list)
    rules: list[Rule] = field(default_factory=list)


def product_token(agent: str) -> str:
    """The product token of a user agent: its start, up to the first
    character that is not a letter, a hyphen or an underscore."""
    return _TOKEN.match(agent).group(0)


def _named(value: str) -> str:
    """Whom a user-agent line names: every crawler, or one product token,
    in lower case. An empty answer names no crawler."""
    return EVERY_CRAWLER if value == EVERY_CRAWLER else product_token(value).lower()


def _encoded(text: str, special: str) -> str:
    """A path or a pattern, percent-encoded as the RFC compares them.

    A character outside ASCII becomes its UTF-8 octets, each written `%XX`.
    An encoded octet of an unreserved character is decoded, and any other
    encoded octet is written with upper-case digits. A `*` or a `$` not in
    `special` is encoded, so that it is matched only as itself.
    """
    out: list[str] = []
    place = 0
    while place < len(text):
        char = text[place]
        if char == "%" and _HEX.fullmatch(text[place + 1 : place + 3]):
            octet = int(text[place + 1 : place + 3], 16)
            decoded = chr(octet)
            out.append(decoded if decoded in _UNRESERVED else f"%{octet:02X}")
            place += 3
            continue
        if ord(char) > 0x7F:
            out.append("".join(f"%{octet:02X}" for octet in char.encode("utf-8")))
        elif char in "*$" and char not in special:
            out.append(f"%{ord(char):02X}")
        else:
            out.append(char)
        place += 1
    return "".join(out)


def pattern_of(value: str) -> str:
    """A rule's path pattern as it is compared: percent-encoded, with `*`
    kept as a wildcard and a final `$` kept as the end of the path."""
    ends = value.endswith("$")
    body = value[:-1] if ends else value
    return _encoded(body, special="*") + ("$" if ends else "")


def path_of(address: str) -> str:
    """The part of an address a rule is matched against: its path, and its
    query after a `?`, percent-encoded. An address with no path has `/`."""
    parts = urlsplit(address)
    path = parts.path or "/"
    if parts.query:
        path += "?" + parts.query
    return _encoded(path, special="")


def _whole(pattern: str, text: str) -> bool:
    """Whether a pattern in which `*` stands for any run of characters, and
    every other character for itself, matches the whole of a text.

    It goes forward once, and goes back only to the last `*` it passed, so
    it takes no more steps than the two lengths multiplied.
    """
    at_pattern = at_text = 0
    star, resume = -1, 0
    while at_text < len(text):
        if at_pattern < len(pattern) and pattern[at_pattern] == "*":
            star, resume = at_pattern, at_text
            at_pattern += 1
        elif at_pattern < len(pattern) and pattern[at_pattern] == text[at_text]:
            at_pattern += 1
            at_text += 1
        elif star != -1:
            resume += 1
            at_pattern, at_text = star + 1, resume
        else:
            return False
    while at_pattern < len(pattern) and pattern[at_pattern] == "*":
        at_pattern += 1
    return at_pattern == len(pattern)


def matches(pattern: str, path: str) -> bool:
    """Whether a rule's pattern matches a path, from the path's first octet.

    Without a final `$`, the pattern need match only the start of the path.
    """
    if pattern.endswith("$"):
        return _whole(pattern[:-1], path)
    return _whole(pattern + "*", path)


def groups(text: str) -> list[Group]:
    """The groups of a robots file, in the order they stand."""
    found: list[Group] = []
    current: Group | None = None
    # True while the current group is still reading its user-agent lines.
    naming = False
    for line in _LINE_END.split(text):
        line = line.split("#", 1)[0].strip(_SPACE)
        if ":" not in line:
            # An empty line, a comment, or a line that is not a record.
            continue
        key, value = (part.strip(_SPACE) for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if current is None or not naming:
                current = Group()
                found.append(current)
                naming = True
            current.agents.append(_named(value))
        elif key in ("allow", "disallow"):
            if current is None:
                # A rule before the first user-agent line is in no group.
                continue
            naming = False
            if value:
                current.rules.append(Rule(key == "allow", pattern_of(value)))
        # Any other record is passed over, and does not end a group.
    return found


def rules_for(found: list[Group], agent: str) -> list[Rule] | None:
    """The rules that apply to a user agent, combined from every group that
    names its product token, or else from every `*` group. `None` when no
    group applies."""
    token = product_token(agent).lower()
    named = [group for group in found if token and token in group.agents]
    if not named:
        named = [group for group in found if EVERY_CRAWLER in group.agents]
    if not named:
        return None
    return [rule for group in named for rule in group.rules]


def allows(text: str, agent: str, address: str) -> bool:
    """Whether a robots file allows a user agent to fetch an address."""
    path = path_of(address)
    if path == "/robots.txt":
        return True
    rules = rules_for(groups(text), agent)
    if not rules:
        return True
    best: tuple[int, bool] | None = None
    for rule in rules:
        if matches(rule.pattern, path):
            # The longest pattern wins. At equal length, `True` sorts after
            # `False`, so an allow rule wins.
            candidate = (len(rule.pattern), rule.allow)
            if best is None or candidate > best:
                best = candidate
    return True if best is None else best[1]
