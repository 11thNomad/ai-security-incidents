"""Find the shapes that must not appear in the text of a data file.

Each function takes one string and says what it found there. None of them
knows which file or field the string came from: the checks decide where each
rule holds.

The shapes are the ones `SPEC.md` gives under "The publishing rules as
checks": an IP address (CK-07), a credential-shaped string (CK-10), and a web
address or a percent-encoded sequence (CK-11). A detector catches a shape. It
cannot tell what a string means, so a false alarm is possible, and the fix for
one is to reword the text.

Written by an AI builder session (Claude) in step E2. Step E7 added the
reading of a link in a fixed page text.
"""

from __future__ import annotations

import ipaddress
import re

# IP addresses (CK-07)

_OCTET = r"\d{1,3}"
# A dot, or one of the ways a dot is disguised: in brackets, or as the word.
_DOT = (
    r"(?:\.|\[\.\]|\(\.\)|\{\.\}"
    r"|\s*\[dot\]\s*|\s*\(dot\)\s*|\s*\{dot\}\s*|\s+dot\s+)"
)
# Four numbers joined by dots. A fifth number on either side means a longer
# dotted run, such as a section number, and that is left alone. A letter on
# either side does not save it: the detector errs towards refusing.
_IPV4 = re.compile(
    rf"(?<![0-9.])({_OCTET}(?:{_DOT}{_OCTET}){{3}})(?![0-9])(?!\.[0-9])",
    flags=re.IGNORECASE,
)
_IPV6_CANDIDATE = re.compile(r"(?<![0-9A-Za-z:])[0-9A-Fa-f:]{2,}(?![0-9A-Za-z:])")
_COLON_DISGUISES = ("[:]", "(:)", "{:}")


def ipv4_addresses(text: str) -> list[str]:
    """Every IPv4 address in a text, plain or disguised, as it is written there.

    One followed by a port or by a prefix length is found too, because
    neither a colon nor a slash is part of what is matched.
    """
    found = []
    for match in _IPV4.finditer(text):
        octets = re.findall(r"\d{1,3}", match.group(1))
        if all(int(octet) <= 255 for octet in octets):
            found.append(match.group(1))
    return found


def _ipv6_forms(candidate: str) -> list[str]:
    """A run of hexadecimal digits and colons, and the same run without one
    stray colon at either end, such as the colon that ends a clause."""
    forms = [candidate]
    if candidate.endswith(":") and not candidate.endswith("::"):
        forms.append(candidate[:-1])
    if candidate.startswith(":") and not candidate.startswith("::"):
        forms.append(candidate[1:])
    return forms


def ipv6_addresses(text: str) -> list[str]:
    """Every IPv6 address in a text, plain or with its colons in brackets."""
    plain = text
    for disguise in _COLON_DISGUISES:
        plain = plain.replace(disguise, ":")
    found = []
    for match in _IPV6_CANDIDATE.finditer(plain):
        for form in _ipv6_forms(match.group(0)):
            if form.count(":") < 2 or not re.search(r"[0-9A-Fa-f]", form):
                continue
            try:
                ipaddress.IPv6Address(form)
            except ValueError:
                continue
            found.append(form)
            break
    return found


# Credential-shaped strings (CK-10)

PRIVATE_KEY_LINE = "a line with the words PRIVATE KEY between runs of hyphens"
NAMED_SECRET = "a word such as password or token, followed by a value"
ADDRESS_WITH_PASSWORD = "a web address with a user name and password before the host"
LONG_RUN = "an unbroken run of 32 or more characters that holds a letter and a digit"

_PRIVATE_KEY_LINE = re.compile(r"-{2,}[^\n]*PRIVATE KEY[^\n]*-{2,}", flags=re.IGNORECASE)
# The five words the spec names. `api key` is matched however it is joined.
# One more word and a space may stand before the value, as the scheme word
# does in an authorization line, so that the word does not hide the value.
# The spec gained that part on 2026-11-22, after step E2.
_NAMED_SECRET = re.compile(
    r"(?<![0-9A-Za-z])(?:password|secret|token|api[ _-]?key|authorization)(?![0-9A-Za-z])"
    r"[\"']?\s*[=:]\s*(?:[\"']?[A-Za-z][A-Za-z0-9_\-]*\s+)?\S{8,}",
    flags=re.IGNORECASE,
)
_ADDRESS_WITH_PASSWORD = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*://[^\s/?#@:]+:[^\s/?#@]+@")
_RUN = re.compile(r"[A-Za-z0-9+/_\-=]{32,}")


def has_long_run(text: str) -> bool:
    """Whether a text holds a run that the spec's run rule refuses."""
    return any(
        re.search(r"[A-Za-z]", run) and re.search(r"[0-9]", run) for run in _RUN.findall(text)
    )


def credential_shapes(text: str, *, run_rule: bool = True) -> list[str]:
    """The credential shapes a text holds, each named once, in a fixed order.

    The spec lifts the run rule for a few fields. `run_rule=False` leaves that
    one shape out, and the other three still apply.

    Step E2 adds no pattern for an issuer's own key format. The spec asks that
    each such pattern be taken from the issuer's documentation, with its
    address and the date it was opened, and step E2 opened no page.
    """
    shapes = []
    if _PRIVATE_KEY_LINE.search(text):
        shapes.append(PRIVATE_KEY_LINE)
    if _NAMED_SECRET.search(text):
        shapes.append(NAMED_SECRET)
    if _ADDRESS_WITH_PASSWORD.search(text):
        shapes.append(ADDRESS_WITH_PASSWORD)
    if run_rule and has_long_run(text):
        shapes.append(LONG_RUN)
    return shapes


# Web addresses and percent-encoding (CK-11)

SCHEME = "a scheme"
PATH = "a path"
QUERY = "a query"

_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*://")
# A host name: labels joined by dots, ending in a label of two or more letters.
_HOST = r"(?:[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}"
_HOST_THEN = rf"(?<![0-9A-Za-z.\-@]){_HOST}(?![0-9A-Za-z\-])(?::\d+)?"
# A slash and the start of a path. A slash that only ends a sentence is not one.
_HOST_PATH = re.compile(_HOST_THEN + r"/(?:[0-9A-Za-z_\-~%]|\.[0-9A-Za-z])")
# A question mark and the start of a query, with or without a path before it.
_HOST_QUERY = re.compile(_HOST_THEN + r"(?:/[^\s?#]*)?\?[0-9A-Za-z_\-.~%]")
_PERCENT_ENCODED = re.compile(r"%[0-9A-Fa-f]{2}")


def web_address_parts(text: str) -> list[str]:
    """Which parts of a web address a text holds: a scheme, a path, a query.

    A bare host name is none of the three, and it is allowed. So is a host
    name followed by a single slash and nothing more.
    """
    parts = []
    if _SCHEME.search(text):
        parts.append(SCHEME)
    if _HOST_PATH.search(text):
        parts.append(PATH)
    if _HOST_QUERY.search(text):
        parts.append(QUERY)
    return parts


def has_percent_encoding(text: str) -> bool:
    """Whether a text holds a percent sign followed by two hexadecimal digits."""
    return bool(_PERCENT_ENCODED.search(text))


# Links in a fixed page text (CK-11)
#
# `SPEC.md`, "Fixed page texts": the only markup a paragraph of a file under
# `pages/` may hold is a link, written `[words](address)`. The build writes
# that link, and this is the one reading of it that the build and CK-11 share.
# Step E7 moved it here from the build, so that the two cannot read a link in
# two ways.

LINK = re.compile(r"\[([^\[\]]+)\]\(([^()\s]+)\)")


def links(text: str) -> list[tuple[str, str]]:
    """Each link a text holds, written `[words](address)`: its words and its address."""
    return [(found.group(1), found.group(2)) for found in LINK.finditer(text)]


def without_link_addresses(text: str) -> str:
    """A text with the address of each link taken out, and its words left.

    CK-11 reads what is left, so that an address inside a link is not refused
    and an address anywhere else is.
    """
    return LINK.sub(lambda found: f"[{found.group(1)}]", text)
