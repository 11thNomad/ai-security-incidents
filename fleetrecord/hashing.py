"""The content hash, as `SPEC.md` defines it.

"Corrections, change log and withdrawal" gives the definition: the SHA-256
digest, in lower-case hexadecimal, of the content written as JSON with keys
sorted, `,` and `:` as the separators with no spaces, characters outside
ASCII left as they are, and dates written `YYYY-MM-DD`, encoded as UTF-8.

The hash changes when the content changes. It does not change when a comment
or the layout of the file does.

The fetch log records this hash for each count file, "computed as for an
entry", so that a count file made or changed by hand is refused (CK-47). A
count file has no `publication` table, so its content is the whole file.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

import datetime
import hashlib
import json


def _plain(value: object) -> str:
    """A date, or a date with a time, as TOML writes it."""
    if isinstance(value, (datetime.date, datetime.time)):
        return value.isoformat()
    raise TypeError(f"no canonical form for a value of type {type(value).__name__}")


def canonical(content: dict) -> str:
    """The content as the one JSON text that is hashed."""
    return json.dumps(
        content, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=_plain
    )


def content_hash(content: dict) -> str:
    """The content hash of a parsed file's content."""
    return hashlib.sha256(canonical(content).encode("utf-8")).hexdigest()
