"""What a register's file says, read the same way by every part that asks.

Two parts ask the same questions of a register's file: the validator, in its
checks, and the fetch command, before it sends anything. This module holds
those questions, so that the two cannot drift apart.

Nothing here opens a connection. An address is only taken apart as text.

Written by an AI builder session (Claude) in step E3. The reading rule was
first written inside CK-40, in step E2.
"""

from __future__ import annotations

import datetime
from urllib.parse import urlsplit

# What a register's file gives for its terms when the register publishes none.
NO_TERMS = "none"


def is_written(value: object) -> bool:
    """Whether a value is a string that holds more than spaces."""
    return isinstance(value, str) and bool(value.strip())


def texts(value: object) -> list[str] | None:
    """A list of strings as it is, or `None` when the value is not one."""
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return list(value)
    return None


def to_read_in_full(content: dict) -> list[str]:
    """What must be read in full before a register is used for data: its
    licence, and its terms where it publishes terms."""
    wanted = ["licence"]
    terms = content.get("terms_url")
    if isinstance(terms, str) and terms.strip() not in ("", NO_TERMS):
        wanted.append("terms")
    return wanted


def read_in_full(content: dict, thing: str, readers: set[str]) -> list[dict]:
    """Each reading in full of a register's licence or terms, by a reader the
    record file lists. Empty when there is no such reading."""
    readings = content.get("readings")
    return [
        reading
        for reading in (readings if isinstance(readings, list) else [])
        if isinstance(reading, dict)
        and reading.get("of") == thing
        and reading.get("how") == "full_text"
        and isinstance(reading.get("by"), str)
        and reading["by"] in readers
    ]


def first_read_in_full(content: dict, thing: str, readers: set[str]) -> datetime.date | None:
    """The day a register's licence or terms were first read in full, or
    `None` when no such reading gives a day."""
    days = [
        reading.get("on")
        for reading in read_in_full(content, thing, readers)
        if type(reading.get("on")) is datetime.date
    ]
    return min(days) if days else None


def host_of(address: object) -> str | None:
    """The host an address names, in lower case, or `None` when it names none.

    A port the address gives is part of the answer, because a robots file
    belongs to a host and a port together.
    """
    if not isinstance(address, str):
        return None
    try:
        parts = urlsplit(address)
        host, port = parts.hostname, parts.port
    except ValueError:
        return None
    if not host:
        return None
    if port is None:
        return host
    return f"[{host}]:{port}" if ":" in host else f"{host}:{port}"


def hosts_of(addresses: list[str]) -> list[str]:
    """The host of each address, each host once, in the order first met."""
    hosts: list[str] = []
    for address in addresses:
        host = host_of(address)
        if host is not None and host not in hosts:
            hosts.append(host)
    return hosts
