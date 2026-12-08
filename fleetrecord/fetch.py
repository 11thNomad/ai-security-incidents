"""The fetch command: `python -m fleetrecord fetch <register>`.

`SPEC.md`, "Fetching and counts", says what a fetch is. This module is the
only part of the project that touches the network, and the only module of the
package that imports a module that opens connections. CK-48 holds every other
module to that.

A fetch is one run against one register. In this order, the command:

1. refuses unless the register's `use` is `data`, its licence is open, its
   licence and its terms each have a `full_text` reading, and `fetch_allowed`
   is `true`;
2. was withdrawn on 2026-11-23, after step E5. It refused a fetch less than
   24 hours after the last fetch of that register. The owner removed that
   limit. The step keeps its number, so that the steps after it keep theirs;
3. reads the robots file of the host of each address in `data_urls`, and
   stops if any of those files cannot be read, or does not allow the
   command's own user agent to fetch an address on its host. It does not stop
   for a host that has no robots file, which is a host whose server answers
   the request for that file with status 404 or 410;
4. fetches each address in `data_urls` once, and nothing else;
5. counts by the register file's `series`, and writes one dated count file.
   Since step T5, where the register's file gives a `copied` table, it also
   writes the fields of each record that the table names, in a file of
   copied fields beside the count file. It writes both or neither;
6. appends one line to the fetch log.

A count file is named by the date of its fetch. A second fetch of the same
register on the same day writes `<date>-2.toml`, a third `<date>-3.toml`, and
so on. The command never writes over a count file, and never edits one. The
correction after step E5 added this, with the withdrawal of step 2. Until
then the command refused a fetch when a count file for that day was there.

The door to the network is narrow, and it is built here and nowhere else:

- It opens `https` addresses only. It has no handler for a file on this
  machine, for `ftp`, for `data:` addresses or for plain `http`. So no
  register's file can make the command read a local file.
- It follows no redirect. An answer that points elsewhere is an answer that
  did not return the file.
- It uses no proxy, whatever the environment says.
- It sends one user agent: the one `data/record.toml` gives as `fetch_agent`.
  The standard library's own user agent is never sent.
- It asks for the robots files itself, with that user agent. It does not use
  `RobotFileParser.read()`, which sends the library's user agent, follows
  redirects, and reads more answers than the spec allows as leave to fetch
  everything: the tests show it for status 400 and 429, beside 404 and 410.
  The command goes on for two statuses only, 404 and 410, and
  `has_no_robots_file` is the one place that says so. The library's parser
  is used only to read the text and to give one answer on whether an
  address may be fetched.
- It reads each robots file twice: once with the library's parser, and once
  with `fleetrecord.robots`, which follows RFC 9309's own rules for groups
  and for matching. It fetches an address only when both readings allow it.
  The library's parser alone can allow a fetch that the file forbids.

How the tests reach the command without the network: `run` takes the handler
that opens an `https` address as a Python argument. The tests pass a stand-in
that answers from memory. Nothing else chooses the handler: the command line
has no option for it, no data file names it, and no environment variable is
read. A person who runs the command gets the real handler.

Written by an AI builder session (Claude) in step E3. The correction after
step E3 changed step 3: until then the command also stopped for a host that
has no robots file. The correction after step E4 added the second reading of
a robots file, and the key of the list in a JSON copy. The correction after
step E5 withdrew step 2, and gave a later fetch on the same day a count file
of its own. Step T5 added the file of copied fields. The copy itself is
still written nowhere.
"""

from __future__ import annotations

import datetime
import hashlib
import http.client
import re
import urllib.error
import urllib.request
import urllib.robotparser
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from fleetrecord import copied, counts, fetchlog, formats, robots
from fleetrecord.checks import CHECKS, Refusal, Tree
from fleetrecord.hashing import content_hash
from fleetrecord.registers import (
    first_read_in_full,
    host_of,
    hosts_of,
    is_written,
    read_in_full,
    texts,
    to_read_in_full,
)
from fleetrecord.tree import File, read_tree
from fleetrecord.validator import validate

# How long the command waits for a server, in seconds.
TIMEOUT = 30
# The largest robots file the command reads, in bytes. A larger one is taken
# as one that cannot be read.
ROBOTS_LIMIT = 500 * 1024
# The largest copy the command reads, in bytes. A larger one is not counted.
COPY_LIMIT = 64 * 1024 * 1024
# The statuses with which a server says that a host has no robots file.
# `SPEC.md` names these two and no other. For any other status from 400 to
# 599 the command stops.
NO_ROBOTS_FILE = (404, 410)

# A register's key becomes the name of a folder, so it is held to plain names.
_KEY = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?")
# A user agent or an address: visible ASCII characters. A user agent may also
# hold spaces.
_VISIBLE = re.compile(r"[\x21-\x7e]+")
_VISIBLE_AND_SPACES = re.compile(r"[\x20-\x7e]+")

Clock = Callable[[], datetime.datetime]


@dataclass(frozen=True)
class Outcome:
    """What one run did: its exit code, and the lines it prints."""

    code: int
    lines: list[str]


@dataclass(frozen=True)
class Answer:
    """What one request brought back.

    `status` is the server's status code, or `None` when no answer came.
    `problem` says in words why the answer is not the file asked for. It is
    empty when the server returned the file.
    """

    status: int | None
    body: bytes = b""
    problem: str = ""

    @property
    def returned(self) -> bool:
        return not self.problem


@dataclass
class Robots:
    """What the robots check found.

    `hosts` are the hosts asked, in order. `unread` are those whose robots
    file could not be read. `absent` are those that have no robots file: the
    server answered so. `refused` are the addresses that a robots file does
    not allow this command to fetch. No host is in both `unread` and
    `absent`.
    """

    hosts: list[str]
    unread: list[str] = field(default_factory=list)
    absent: list[str] = field(default_factory=list)
    refused: list[str] = field(default_factory=list)

    @property
    def allows(self) -> bool:
        # A host with no robots file forbids nothing, so `absent` is not asked.
        return not self.unread and not self.refused


def utc_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def door(transport: urllib.request.BaseHandler | None = None) -> urllib.request.OpenerDirector:
    """The one way out to the network.

    It is put together by hand, and not by `urllib.request.build_opener`,
    which would add a handler for redirects, for proxies, for files on this
    machine, for `ftp` and for `data:` addresses. This door has three
    handlers: one that opens an `https` address, and two that turn any
    status but success into an error.

    `transport` is the handler that opens an `https` address. A test passes a
    stand-in. Left out, it is the standard library's own.
    """
    director = urllib.request.OpenerDirector()
    # The library would add its own user agent to a request that has none.
    director.addheaders = []
    director.add_handler(transport if transport is not None else urllib.request.HTTPSHandler())
    director.add_handler(urllib.request.HTTPErrorProcessor())
    director.add_handler(urllib.request.HTTPDefaultErrorHandler())
    return director


def ask(director: urllib.request.OpenerDirector, address: str, agent: str, limit: int) -> Answer:
    """Ask for one address, once. Follow nothing, and try nothing a second time.

    Only an `https` address is asked for. The door has no handler for any
    other kind, and this function does not hand it one.
    """
    if not_fetchable(address) is not None:
        return Answer(None, problem="the command has no way to open this address")
    request = urllib.request.Request(address, headers={"User-Agent": agent}, method="GET")
    try:
        response = director.open(request, timeout=TIMEOUT)
    except urllib.error.HTTPError as error:
        status = error.code
        error.close()
        if 300 <= status < 400:
            return Answer(status, problem=f"the server answered with a redirect, status {status}")
        return Answer(status, problem=f"the server answered with status {status}")
    except (OSError, http.client.HTTPException):
        return Answer(None, problem="the server did not answer")
    if response is None:
        return Answer(None, problem="the command has no way to open this address")
    try:
        with response:
            status = response.status
            body = response.read(limit + 1)
    except (OSError, http.client.HTTPException):
        return Answer(None, problem="the server's answer broke off")
    if status != 200:
        return Answer(status, problem=f"the server answered with status {status}")
    if len(body) > limit:
        return Answer(status, problem=f"the answer is larger than {limit} bytes")
    return Answer(status, body)


def has_no_robots_file(answer: Answer) -> bool:
    """Whether a server's answer to the request for a robots file says that
    the host has none.

    `SPEC.md`, "Fetching and counts", step 3: the fetch does not stop for a
    host whose server answers the request for its robots file with status 404
    or 410. That is narrower than RFC 9309, which lets a crawler go on for
    every status from 400 to 499. Every other answer that does not return the
    file still stops the fetch: any other status, a redirect, and no answer
    at all, for which `answer.status` is `None`.
    """
    return answer.status in NO_ROBOTS_FILE


def read_robots(director: urllib.request.OpenerDirector, agent: str, addresses: list[str]) -> Robots:
    """Ask for the robots file of each host the addresses name, and read it.

    Every host is asked before the command stops, so that the line in the
    fetch log names every host whose file could not be read.

    A host has no robots file when its server answers so, as
    `has_no_robots_file` reads the answer. No rule of that host forbids the
    fetch, so the host does not stop it. Until the correction after step E3,
    it did.

    A robots file cannot be read when the server neither returns it nor
    answers that there is none: the server answers with another error or a
    redirect, or does not answer. It also cannot be read when it is not UTF-8
    or is larger than the command reads. In each of those cases the command
    stops.
    """
    found = Robots(hosts_of(addresses))
    for host in found.hosts:
        answer = ask(director, f"https://{host}/robots.txt", agent, ROBOTS_LIMIT)
        if has_no_robots_file(answer):
            found.absent.append(host)
            continue
        if not answer.returned:
            found.unread.append(host)
            continue
        try:
            # A byte-order mark is not part of the text. Left in, it would
            # hide the first line of the file from the parser.
            text = answer.body.decode("utf-8-sig")
        except UnicodeDecodeError:
            found.unread.append(host)
            continue
        parser = urllib.robotparser.RobotFileParser()
        parser.parse(text.splitlines())
        for address in addresses:
            if host_of(address) == host and not both_allow(parser, text, agent, address):
                found.refused.append(address)
    return found


def both_allow(
    parser: urllib.robotparser.RobotFileParser, text: str, agent: str, address: str
) -> bool:
    """Whether both readings of a robots file allow the fetch of an address.

    The first reading is the standard library's parser, which has read the
    file's lines. The second is `robots.allows`, which reads the text by RFC
    9309's own rules. Each can refuse alone, and an address is fetched only
    when neither does. Until the correction after step E4 the first reading
    decided alone.
    """
    return parser.can_fetch(agent, address) and robots.allows(text, agent, address)


def not_fetchable(address: str) -> str | None:
    """Why the command will not ask for an address, or `None` if it will."""
    if not _VISIBLE.fullmatch(address):
        return "holds a space or a character that is not plain ASCII"
    try:
        parts = urlsplit(address)
        # Reading the port is what finds a port that is not a number.
        host, _ = parts.hostname, parts.port
    except ValueError:
        return "cannot be read as an address"
    if parts.scheme != "https":
        return "is not an `https` address"
    if not host:
        return "names no host"
    if parts.username is not None or parts.password is not None:
        return "holds a user name before the host"
    if parts.fragment:
        return "holds a fragment"
    return None


def _refused(*lines: str) -> Outcome:
    return Outcome(1, [f"fetch: refused: {lines[0]}", *lines[1:]])


def run(
    root: Path,
    key: str,
    *,
    transport: urllib.request.BaseHandler | None = None,
    clock: Clock | None = None,
) -> Outcome:
    """Fetch one register once, and write its counts and a line of the log.

    `transport` and `clock` are for the tests: the handler that opens an
    `https` address, and what gives the time. Left out, they are the
    standard library's handler and the machine's clock.
    """
    now = clock if clock is not None else utc_now
    started = now().replace(microsecond=0)

    # The files the fetch relies on, read as the validator reads them.
    if not _KEY.fullmatch(key):
        return _refused(
            "that is not a register's key: the command takes a key of letters, digits, "
            "hyphens and underscores"
        )
    tree = Tree(read_tree(root))
    register = tree.register(key)
    if register is None:
        return _refused(f"there is no readable file `{formats.register_path(key)}`")
    relied_on = {formats.RECORD_PATH, register.path, formats.FETCH_LOG_PATH}
    faults = [refusal for refusal in validate(root).refusals if refusal.file in relied_on]
    if faults:
        return _refused(
            "the validator refuses a file that the fetch relies on",
            *(refusal.line() for refusal in faults),
        )
    record = next((file for file in tree.of_format(formats.RECORD)), None)
    agent = record.content.get("fetch_agent") if record else None
    if not is_written(agent):
        return _refused(
            f"`{formats.RECORD_PATH}` gives no `fetch_agent`, and the command sends no other "
            "user agent"
        )
    if not _VISIBLE_AND_SPACES.fullmatch(agent) or agent != agent.strip():
        return _refused(
            "`fetch_agent` holds a character that is not plain ASCII, or a space at either end"
        )

    # Step 1.
    content = register.content
    if content.get("use") != "data":
        return _refused("the register's `use` is not `data`")
    if content.get("open_licence") is not True:
        return _refused("the register's licence is not marked open")
    for thing in to_read_in_full(content):
        if not read_in_full(content, thing, tree.readers):
            return _refused(
                f"no reader the record file lists has read the register's {thing} in full"
            )
        first = first_read_in_full(content, thing, tree.readers)
        if first is None or first > started.date():
            return _refused(
                f"the register's {thing} is not recorded as read in full on or before today"
            )
    if content.get("fetch_allowed") is not True:
        return _refused("the register's file does not say `fetch_allowed = true`")
    addresses = texts(content.get("data_urls")) or []
    if not addresses:
        return _refused("the register's `data_urls` names no address")
    for position, address in enumerate(addresses, start=1):
        reason = not_fetchable(address)
        if reason:
            return _refused(f"address {position} of the register's `data_urls` {reason}")
    if len(addresses) != 1:
        # `SPEC.md` gives a count file the size and the hash of one copy, and
        # does not say what they are when a register has several addresses.
        return _refused(
            "the register's `data_urls` names more than one address, and `SPEC.md` does not "
            "say what the size and the hash of the copy are then"
        )

    # Step 2 was withdrawn on 2026-11-23, after step E5. Until then the
    # command refused here a fetch less than 24 hours after the last one, and
    # a fetch on a day that already had a count file. The log is still read
    # here, to number the line this run will write.
    log_path = root / formats.FETCH_LOG_PATH
    log_text = log_path.read_bytes().decode("utf-8") if log_path.is_file() else None
    log_file = next((file for file in tree.of_format(formats.FETCH_LOG)), None)
    lines = fetchlog.lines_of(log_file.content if log_file else None)
    number = fetchlog.next_number(lines)
    # Nothing is sent unless the result can be written down afterwards.
    try:
        fetchlog.with_line(log_text, _line(number, key, started, started, Robots([])))
    except ValueError as error:
        return _refused(str(error))

    # Step 3. From here on the command has asked a server for something, so
    # every way out writes a line in the fetch log.
    director = door(transport)
    robots = read_robots(director, agent, addresses)
    robots_at = now().replace(microsecond=0)
    at = now().replace(microsecond=0)
    line = _line(number, key, at, robots_at, robots)
    if not robots.allows:
        _append(log_path, log_text, line)
        if robots.unread:
            stopped = (
                f"the robots file of {len(robots.unread)} of {len(robots.hosts)} hosts could "
                "not be read"
            )
        else:
            stopped = "a robots file does not allow this command to fetch the register's data"
        return Outcome(
            1,
            [
                f"fetch: stopped: {stopped}",
                f"fetch: no address was fetched. Line {number} of the fetch log says so.",
            ],
        )

    # Step 4.
    address = addresses[0]
    answer = ask(director, address, agent, COPY_LIMIT)
    if not answer.returned:
        _append(log_path, log_text, line)
        return Outcome(
            1,
            [
                f"fetch: failed: the register's data could not be fetched: {answer.problem}",
                f"fetch: no count file was written. Line {number} of the fetch log records "
                "the try.",
            ],
        )
    copy = answer.body
    line["addresses"] = [address]
    line["copy_bytes"] = len(copy)
    line["copy_sha256"] = hashlib.sha256(copy).hexdigest()

    # Step 5. The copy is counted and then let go. It is written nowhere.
    counts_name = next_counts_name(root, key, at.date())
    counts_file = root / formats.counts_path(key, counts_name)
    not_written = (
        f"fetch: no count file was written. Line {number} of the fetch log records the try."
    )
    try:
        counted = counts.count_file(
            key,
            content["series"],
            content["format"],
            copy,
            line["copy_sha256"],
            at.date(),
            items_key=content.get("items_key"),
        )
        counts_text = counts.written(counted)
    except (counts.Uncountable, ValueError) as error:
        _append(log_path, log_text, line)
        return Outcome(1, [f"fetch: failed: the copy could not be counted: {error}", not_written])

    # Since step T5: the fields of each record that the register's `copied`
    # table names, from the same copy, in a file beside the count file. A
    # register whose file gives no `copied` table gets no such file, and its
    # fetch is what it was before step T5. The two files are written
    # together or not at all.
    copied_path = formats.counts_path(key, formats.copied_name(counts_name))
    copied_text = None
    if "copied" in content:
        try:
            kept = copied.copied_file(
                key,
                content["copied"],
                content["credit"],
                content["format"],
                copy,
                line["copy_sha256"],
                at.date(),
                items_key=content.get("items_key"),
            )
            copied_text = copied.written(kept)
        except (counts.Uncountable, ValueError) as error:
            _append(log_path, log_text, line)
            return Outcome(
                1, [f"fetch: failed: the register's fields could not be copied: {error}", not_written]
            )
        # A field of the register's records is held to the checks before it
        # is written, so that a file the validator refuses is never written.
        faults = refused_before_writing(tree, copied_path, kept)
        if faults:
            _append(log_path, log_text, line)
            return Outcome(
                1,
                [
                    "fetch: failed: the validator refuses the register's fields as copied",
                    *(refusal.line() for refusal in faults),
                    not_written,
                ],
            )
    if counts_file.exists() or (copied_text is not None and (root / copied_path).exists()):
        _append(log_path, log_text, line)
        return Outcome(
            1,
            [
                "fetch: failed: a count file of the same name appeared while the command ran",
                not_written,
            ],
        )

    # Step 6. The line goes first, so that a fetch is on record even if the
    # count file cannot be written.
    under_data = formats.counts_path(key, counts_name).removeprefix("data/")
    line["counts_file"] = under_data
    line["counts_sha256"] = content_hash(counted)
    _append(log_path, log_text, line)
    counts_file.parent.mkdir(parents=True, exist_ok=True)
    with open(counts_file, "x", encoding="utf-8", newline="\n") as file:
        file.write(counts_text)
    written = {formats.FETCH_LOG_PATH, formats.counts_path(key, counts_name)}
    if copied_text is not None:
        with open(root / copied_path, "x", encoding="utf-8", newline="\n") as file:
            file.write(copied_text)
        written.add(copied_path)

    # What the command wrote is held to the same checks as any file.
    faults = [refusal for refusal in validate(root).refusals if refusal.file in written]
    if faults:
        return Outcome(
            1,
            [
                "fetch: failed: the validator refuses what the fetch wrote",
                *(refusal.line() for refusal in faults),
            ],
        )
    if copied_text is None:
        return Outcome(0, [f"fetch: wrote `{under_data}` and line {number} of the fetch log"])
    return Outcome(
        0,
        [
            f"fetch: wrote `{under_data}`, `{copied_path.removeprefix('data/')}` and line "
            f"{number} of the fetch log"
        ],
    )


def refused_before_writing(tree: Tree, path: str, content: dict) -> list[Refusal]:
    """What the validator would refuse in a file of copied fields, before it
    is written.

    The file is checked beside the files of the tree as they were read at the
    start of the run. Added by step T5: a count file holds only numbers, and
    a file of copied fields holds what the register gives.
    """
    beside = Tree([*tree.files, File(path, content)])
    return sorted(
        {
            refusal
            for check in CHECKS
            if not check.release
            for refusal in check.run(beside)
            if refusal.file == path
        }
    )


def next_counts_name(root: Path, key: str, day: datetime.date) -> str:
    """The name of the count file that a fetch of a register on a day writes.

    It is the date alone for the first fetch of that day. For a later fetch on
    the same day it is the date, a hyphen and a number one higher than the
    highest that a count file of that day already has. So no count file is
    written over, and the number goes up in the order the fetches were made.
    Added by the correction after step E5.
    """
    folder = root.joinpath(*formats.COUNT_FILES, key)
    taken = [
        order[1]
        for path in (folder.iterdir() if folder.is_dir() else [])
        if (order := formats.counts_order(path.name)) is not None and order[0] == day.isoformat()
    ]
    return formats.counts_name(day, max(taken, default=0) + 1)


def _line(
    number: int, key: str, at: datetime.datetime, robots_at: datetime.datetime, robots: Robots
) -> dict:
    """A line of the fetch log for a run that has fetched no address yet."""
    return {
        "n": number,
        "register": key,
        "at": at,
        "robots_at": robots_at,
        "robots_hosts": list(robots.hosts),
        "robots_unread": list(robots.unread),
        "robots_absent": list(robots.absent),
        "robots_allows": robots.allows,
        "addresses": [],
    }


def _append(path: Path, existing: str | None, line: dict) -> None:
    """Append one line to the fetch log, and make the log if there is none."""
    addition, _ = fetchlog.with_line(existing, line)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "ab") as file:
        file.write(addition.encode("utf-8"))
