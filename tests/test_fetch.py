"""Check the fetch command, against local stand-ins and nothing else.

No address is fetched here. The command takes the handler that opens an
`https` address as a Python argument, and every test passes the stand-in from
`tests/standins.py`, which answers from memory. The network is blocked for
the whole test run besides, so a test that reached past the stand-in would
fail.

Three groups of tests show what Python's standard library does when it is
left to itself: with a robots file it cannot get, with a redirect, and with
robots rules its parser does not read as RFC 9309 means them. The fetch
command does not rely on the first two. The third was a gap that step E3 left
open. The correction after step E4 closed it: the command reads each robots
file a second time, by the RFC's own rules, and fetches only when both
readings allow it. `tests/test_robots.py` checks that second reading.

Every register, host, copy and user agent here is invented. The dates are in
2031. The tests make no model calls.

Written by an AI builder session (Claude) in step E3. The correction after
step E3 changed one case: the fetch goes on when a host's server answers the
request for its robots file with status 404 or 410. The tests of step 3 hold
the command to that, and to stopping for every other answer that stopped it
before. The correction after step E4 added the tests of a JSON copy whose
items sit under a key, and turned round the three tests of the gap. The
correction after step E5 withdrew step 2, the limit of one fetch of a
register in 24 hours. The tests of that step now show that a later fetch goes
ahead, and that a later fetch on the same day writes a count file of its own.
"""

from __future__ import annotations

import ast
import dataclasses
import datetime
import hashlib
import http.client
import inspect
import json
import shutil
import socket
import tomllib
import urllib.error
import urllib.request
import urllib.robotparser
from pathlib import Path

import pytest

import netblock
from fleetrecord import cli, counts, fetch, formats, robots
from fleetrecord.validator import validate
from standins import UTC, Clock, StandIn
from support import (
    GOOD,
    INCIDENT_COUNTS,
    INCIDENTS,
    LOG,
    OBSERVATORY,
    RECORD,
    REPO_ROOT,
    change,
    copy_good,
    copy_registers,
    run_command,
    write,
)
from test_spec import content_hash as spec_content_hash
from test_spec import count_examples, fetch_log_example

AGENT = tomllib.loads((GOOD / RECORD).read_text(encoding="utf-8"))["fetch_agent"]

CSV_ADDRESS = "https://register.example/data/incidents.csv"
CSV_ROBOTS = "https://register.example/robots.txt"
JSON_ADDRESS = "https://data.observatory.example/list.json"
JSON_ROBOTS = "https://data.observatory.example/robots.txt"
ELSEWHERE = "https://elsewhere.example/moved"

# An address with a user name and a password before the host. Both are
# invented, and the address is put together here so that this file holds none.
WITH_A_LOGIN = CSV_ADDRESS.replace("//", "//" + "reader" + ":" + "FAKE-word" + "@")

ALLOWS = b"User-agent: *\nDisallow:\n"
FORBIDS = b"User-agent: *\nDisallow: /\n"

# The three fields of a line of the fetch log that name hosts.
ROBOTS_HOST_FIELDS = ("robots_hosts", "robots_unread", "robots_absent")

# After every line of the good fixture's log, by more than a day.
LATER = "2031-06-01T06:00:00"


def incidents_csv() -> bytes:
    """An invented copy that holds the counts of the spec's first count file."""
    wanted = {"2031-01": (14, 0), "2031-02": (9, 2), "2031-03": (17, 1), "2031-04": (12, 3), "2031-05": (1, 0)}
    rows, number = ["id,reported,tags,title"], 0
    for month, (total, tagged) in wanted.items():
        for place in range(total):
            number += 1
            tag = "AI agent" if place < tagged else "other"
            rows.append(f"{number},{month}-{place % 28 + 1:02d},{tag},Invented incident {number}")
    return ("\n".join(rows) + "\n").encode("utf-8")


def observatory_json(in_may: int = 0) -> bytes:
    """An invented copy that holds the counts of the spec's second count file.

    With two items in May, it holds the counts of the spec's third count
    file: the same register, fetched four weeks later.
    """
    wanted = {"2031-01": 1, "2031-02": 2, "2031-03": 4, "2031-04": 3}
    if in_may:
        wanted["2031-05"] = in_may
    items = []
    for month, total in wanted.items():
        for place in range(total):
            items.append({"confirmed_on": f"{month}-{place + 3:02d}", "category": "agent-led"})
        items.append({"confirmed_on": f"{month}-20", "category": "other"})
    return json.dumps(items).encode("utf-8")


CSV_ANSWERS = {CSV_ROBOTS: (200, ALLOWS), CSV_ADDRESS: (200, incidents_csv())}
JSON_ANSWERS = {JSON_ROBOTS: (200, ALLOWS), JSON_ADDRESS: (200, observatory_json())}


def snapshot(root: Path) -> dict[str, bytes]:
    """Every file under a root, with its bytes."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def fetch_once(
    root: Path, key: str, answers: dict[str, object], start: str = LATER
) -> tuple[fetch.Outcome, StandIn]:
    stand_in = StandIn(answers)
    outcome = fetch.run(root, key, transport=stand_in, clock=Clock(start))
    return outcome, stand_in


def log_lines(root: Path) -> list[dict]:
    return tomllib.loads((root / LOG).read_text(encoding="utf-8"))["fetch"]


def moment(text: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(text).replace(tzinfo=UTC)


# A whole fetch, start to end


def test_a_fetch_of_a_csv_register_writes_the_counts_and_one_line(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, "example-incidents", CSV_ANSWERS, "2031-05-02T06:09:57")
    assert outcome == fetch.Outcome(
        0, ["fetch: wrote `counts/example-incidents/2031-05-02.toml` and line 1 of the fetch log"]
    )
    # It asked for the robots file and then for the one address, each once.
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    after = snapshot(root)
    assert set(after) - set(before) == {LOG, INCIDENT_COUNTS}
    assert {name for name in before if before[name] != after[name]} == set()
    # The counts are those of the spec's own example.
    example = next(e for e in count_examples() if e["register"] == "example-incidents")
    written = tomllib.loads(after[INCIDENT_COUNTS].decode("utf-8"))
    copy = incidents_csv()
    assert written == {
        **example,
        "copy_bytes": len(copy),
        "copy_sha256": hashlib.sha256(copy).hexdigest(),
    }
    # The line is the spec's first line, with this copy's size and hashes.
    (line,) = log_lines(root)
    assert line == {
        **fetch_log_example()[0],
        "at": moment("2031-05-02T06:09:59"),
        "robots_at": moment("2031-05-02T06:09:58"),
        "copy_bytes": len(copy),
        "copy_sha256": hashlib.sha256(copy).hexdigest(),
        "counts_sha256": spec_content_hash(written),
    }
    assert validate(root).refusals == []


def test_a_fetch_of_a_json_register_writes_the_counts_and_one_line(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    outcome, stand_in = fetch_once(root, "example-observatory", JSON_ANSWERS, "2031-05-03T06:09:58")
    assert outcome.code == 0, outcome.lines
    assert stand_in.addresses == [JSON_ROBOTS, JSON_ADDRESS]
    name = "data/counts/example-observatory/2031-05-03.toml"
    written = tomllib.loads((root / name).read_text(encoding="utf-8"))
    example = next(e for e in count_examples() if e["register"] == "example-observatory")
    assert written["series"] == example["series"]
    assert (written["fetched"], written["bucket"], written["complete_through"]) == (
        example["fetched"],
        "month",
        "2031-04",
    )
    (line,) = log_lines(root)
    assert line["robots_hosts"] == ["data.observatory.example"]
    assert line["addresses"] == [JSON_ADDRESS]
    assert line["counts_sha256"] == spec_content_hash(written)
    assert validate(root).refusals == []


def test_a_fetch_adds_to_a_log_and_to_counts_that_are_there_already(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    before = snapshot(root)
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS)
    assert outcome.lines == [
        "fetch: wrote `counts/example-incidents/2031-06-01.toml` and line 5 of the fetch log"
    ]
    after = snapshot(root)
    added = "data/counts/example-incidents/2031-06-01.toml"
    assert set(after) - set(before) == {added}
    # The log is added to. What it held before is left as it was, byte for byte.
    assert after[LOG].startswith(before[LOG])
    assert [name for name in before if name != LOG and before[name] != after[name]] == []
    lines = log_lines(root)
    # The fixture's log is the first four lines of the spec's example.
    assert lines[:4] == fetch_log_example()[:4] and lines[4]["n"] == 5
    counted = tomllib.loads(after[added].decode("utf-8"))
    # June was still open at the fetch, and May is now the last complete month.
    assert counted["complete_through"] == "2031-05"
    assert list(counted["series"]["all"])[-2:] == ["2031-05", "2031-06"]
    assert counted["series"]["all"]["2031-06"] == 0
    assert validate(root).refusals == []


def test_the_copy_is_kept_nowhere(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    marked = incidents_csv().replace(b"Invented incident 7\n", b"Invented incident WITH-A-MARK\n")
    outcome, _ = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ADDRESS: (200, marked)})
    assert outcome.code == 0
    for name, content in snapshot(tmp_path).items():
        assert b"WITH-A-MARK" not in content, name
        assert b"Invented incident" not in content, name
    # Its size and its hash are kept, in the count file and in the log.
    (line,) = log_lines(root)
    assert (line["copy_bytes"], line["copy_sha256"]) == (len(marked), hashlib.sha256(marked).hexdigest())


def test_what_the_command_prints_holds_no_address_and_nothing_from_the_copy(tmp_path: Path) -> None:
    for answers in (
        CSV_ANSWERS,
        {CSV_ROBOTS: (200, FORBIDS)},
        {CSV_ROBOTS: (403, b"SERVER-TEXT")},
        {**CSV_ANSWERS, CSV_ROBOTS: (404, b"SERVER-TEXT")},
        {CSV_ROBOTS: (200, ALLOWS), CSV_ADDRESS: (500, b"SERVER-TEXT")},
        {CSV_ROBOTS: (200, ALLOWS), CSV_ADDRESS: (200, b"id,reported\nCOPY-TEXT,x\n")},
    ):
        shutil.rmtree(tmp_path / "copy", ignore_errors=True)
        outcome, _ = fetch_once(copy_registers(tmp_path), "example-incidents", answers)
        printed = "\n".join(outcome.lines)
        assert "https://" not in printed and "register.example" not in printed
        assert "SERVER-TEXT" not in printed and "COPY-TEXT" not in printed
        assert printed.isascii() and all(line.startswith("fetch: ") for line in outcome.lines)


# What the command sends


def test_every_request_is_a_get_with_the_one_user_agent_and_a_time_limit(tmp_path: Path) -> None:
    _, stand_in = fetch_once(copy_registers(tmp_path), "example-incidents", CSV_ANSWERS)
    assert len(stand_in.asked) == 2
    for asked in stand_in.asked:
        assert asked.method == "GET"
        assert asked.headers == {"User-agent": AGENT}
        assert asked.timeout == fetch.TIMEOUT == 30
        assert asked.host == "register.example"
    # The standard library's own user agent is never sent.
    assert "Python-urllib" not in AGENT
    assert not AGENT.lower().startswith("mozilla")


def test_the_door_has_three_handlers_and_no_way_round() -> None:
    stand_in = StandIn()
    director = fetch.door(stand_in)
    assert [type(handler) for handler in director.handlers] == [
        StandIn,
        urllib.request.HTTPDefaultErrorHandler,
        urllib.request.HTTPErrorProcessor,
    ]
    assert director.addheaders == []
    assert sorted(director.handle_open) == ["https"]
    for kind in (
        urllib.request.HTTPRedirectHandler,
        urllib.request.ProxyHandler,
        urllib.request.FileHandler,
        urllib.request.FTPHandler,
        urllib.request.DataHandler,
        urllib.request.HTTPHandler,
        urllib.request.UnknownHandler,
    ):
        assert not any(isinstance(handler, kind) for handler in director.handlers), kind
    # Without a stand-in, the one handler that opens an address is the library's for `https`.
    real = fetch.door()
    assert [type(handler) for handler in real.handlers][0] is urllib.request.HTTPSHandler
    assert sorted(real.handle_open) == ["https"] and real.addheaders == []


def test_the_door_uses_no_proxy_whatever_the_environment_says(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("https_proxy", "HTTPS_PROXY", "all_proxy", "ALL_PROXY", "http_proxy"):
        monkeypatch.setenv(name, "https://proxy.example:8443")
    outcome, stand_in = fetch_once(copy_registers(tmp_path), "example-incidents", CSV_ANSWERS)
    assert outcome.code == 0
    assert [asked.host for asked in stand_in.asked] == ["register.example", "register.example"]


@pytest.mark.parametrize(
    "address",
    [
        "http://register.example/data/incidents.csv",
        "ftp://register.example/data/incidents.csv",
        "data:text/plain,invented",
        "file:///invented/incidents.csv",
    ],
)
def test_the_real_door_opens_nothing_but_https(address: str) -> None:
    # No stand-in here. The door is the one a person's run gets, and it has no
    # handler for these, so it opens no connection and reads no file.
    answer = fetch.ask(fetch.door(), address, AGENT, 1000)
    assert answer == fetch.Answer(None, problem="the command has no way to open this address")


def test_the_real_door_cannot_read_a_file_on_this_machine(tmp_path: Path) -> None:
    local = tmp_path / "local.csv"
    local.write_text("LOCAL-FILE-TEXT\n", encoding="utf-8")
    answer = fetch.ask(fetch.door(), local.as_uri(), AGENT, 1000)
    assert not answer.returned and answer.body == b""
    # The standard library's default opener would have read it.
    with urllib.request.build_opener().open(local.as_uri()) as response:
        assert b"LOCAL-FILE-TEXT" in response.read()


@pytest.mark.parametrize(
    ("address", "reason"),
    [
        ("http://register.example/data.csv", "is not an `https` address"),
        ("ftp://register.example/data.csv", "is not an `https` address"),
        ("file:///invented/data.csv", "is not an `https` address"),
        ("file://register.example/data.csv", "is not an `https` address"),
        ("data:text/plain,invented", "is not an `https` address"),
        ("register.example/data.csv", "is not an `https` address"),
        ("//register.example/data.csv", "is not an `https` address"),
        ("HTTPS://register.example/data.csv", None),
        ("https:///data.csv", "names no host"),
        ("https://", "names no host"),
        ("https://user@register.example/data.csv", "holds a user name before the host"),
        ("https://register.example/data.csv#part", "holds a fragment"),
        ("https://register.example/a b.csv", "holds a space or a character that is not plain ASCII"),
        ("https://register.example/café.csv", "holds a space or a character that is not plain ASCII"),
        ("https://register.example/data.csv\n", "holds a space or a character that is not plain ASCII"),
        ("", "holds a space or a character that is not plain ASCII"),
        ("https://register.example:port/data.csv", "cannot be read as an address"),
        ("https://[register.example/data.csv", "cannot be read as an address"),
        ("https://register.example/data.csv", None),
        ("https://register.example:8443/data.csv?year=2031", None),
    ],
)
def test_an_address_the_command_will_not_ask_for(address: str, reason: str | None) -> None:
    assert fetch.not_fetchable(address) == reason


# One request: what comes back


def one_answer(answer: object, limit: int = 1000) -> tuple[fetch.Answer, StandIn]:
    stand_in = StandIn({CSV_ADDRESS: answer})
    return fetch.ask(fetch.door(stand_in), CSV_ADDRESS, AGENT, limit), stand_in


def test_a_file_that_is_returned_is_read() -> None:
    answer, stand_in = one_answer((200, b"invented"))
    assert answer == fetch.Answer(200, b"invented") and answer.returned
    assert stand_in.addresses == [CSV_ADDRESS]


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_a_redirect_is_not_followed(status: int) -> None:
    answer, stand_in = one_answer((status, b"moved", {"Location": ELSEWHERE}))
    assert answer == fetch.Answer(
        status, problem=f"the server answered with a redirect, status {status}"
    )
    # One request was made, and the address the answer points to was never asked.
    assert stand_in.addresses == [CSV_ADDRESS]


@pytest.mark.parametrize("status", [201, 204, 206, 300, 304, 400, 401, 403, 404, 410, 429, 500, 502, 503])
def test_any_status_but_200_is_not_the_file(status: int) -> None:
    answer, stand_in = one_answer((status, b"invented"))
    assert not answer.returned and answer.status == status and answer.body == b""
    assert str(status) in answer.problem
    assert stand_in.addresses == [CSV_ADDRESS]


@pytest.mark.parametrize(
    "error",
    [
        urllib.error.URLError("invented: no such host"),
        TimeoutError("invented: timed out"),
        ConnectionRefusedError("invented: refused"),
        ConnectionResetError("invented: reset"),
        OSError("invented: unreachable"),
        http.client.RemoteDisconnected("invented: closed"),
        http.client.BadStatusLine("invented"),
        http.client.IncompleteRead(b"part"),
    ],
)
def test_a_server_that_does_not_answer_is_asked_once_and_not_again(error: BaseException) -> None:
    answer, stand_in = one_answer(error)
    assert answer == fetch.Answer(None, problem="the server did not answer")
    assert stand_in.addresses == [CSV_ADDRESS]


def test_an_answer_larger_than_the_limit_is_not_read_as_the_file() -> None:
    answer, _ = one_answer((200, b"x" * 1000), limit=1000)
    assert answer.returned and len(answer.body) == 1000
    answer, _ = one_answer((200, b"x" * 1001), limit=1000)
    assert answer == fetch.Answer(200, problem="the answer is larger than 1000 bytes")
    assert fetch.ROBOTS_LIMIT == 500 * 1024 and fetch.COPY_LIMIT == 64 * 1024 * 1024


# What the standard library does with a redirect when it is left to itself.
# The fetch command does not rely on this: its door has no handler for one.


class LibraryStandIn(StandIn, urllib.request.HTTPSHandler):
    """A stand-in that the library's own opener takes in place of its handler
    for `https`. With it, the library's default opener opens no connection."""


def library_opener(stand_in: LibraryStandIn) -> urllib.request.OpenerDirector:
    """The standard library's default opener, with the stand-in and no proxy."""
    return urllib.request.build_opener(stand_in, urllib.request.ProxyHandler({}))


def test_the_librarys_default_opener_follows_a_redirect_to_another_host() -> None:
    stand_in = LibraryStandIn(
        {CSV_ADDRESS: (302, b"", {"Location": ELSEWHERE}), ELSEWHERE: (200, b"from elsewhere")}
    )
    opener = library_opener(stand_in)
    assert any(isinstance(h, urllib.request.HTTPRedirectHandler) for h in opener.handlers)
    request = urllib.request.Request(CSV_ADDRESS, headers={"User-Agent": AGENT})
    with opener.open(request) as response:
        assert response.read() == b"from elsewhere"
    # Two requests: the second went to a host whose robots file nobody read,
    # and it carried the same user agent.
    assert stand_in.addresses == [CSV_ADDRESS, ELSEWHERE]
    assert stand_in.asked[1].host == "elsewhere.example"
    assert stand_in.asked[1].headers["User-agent"] == AGENT


def test_the_librarys_default_opener_sends_its_own_user_agent_and_sets_no_time_limit() -> None:
    stand_in = LibraryStandIn({CSV_ADDRESS: (200, b"invented")})
    with library_opener(stand_in).open(CSV_ADDRESS):
        pass
    assert stand_in.asked[0].timeout is socket._GLOBAL_DEFAULT_TIMEOUT
    assert stand_in.asked[0].headers["User-agent"].startswith("Python-urllib/")


# What the standard library does with a robots file it cannot get, when it is
# left to itself. The fetch command does not rely on this either: it asks for
# the robots file itself, and gives the library's parser the text only.


def library_reads(monkeypatch: pytest.MonkeyPatch, answer: object) -> tuple:
    stand_in = LibraryStandIn({CSV_ROBOTS: answer, ELSEWHERE: (200, FORBIDS)})
    monkeypatch.setattr(urllib.request, "_opener", library_opener(stand_in))
    parser = urllib.robotparser.RobotFileParser(CSV_ROBOTS)
    parser.read()
    return parser, stand_in


@pytest.mark.parametrize("status", [404, 410, 400, 429])
def test_the_library_reads_a_missing_robots_file_as_leave_to_fetch_everything(
    monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    parser, _ = library_reads(monkeypatch, (status, b""))
    assert parser.allow_all is True and parser.disallow_all is False
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is True


@pytest.mark.parametrize("status", [401, 403])
def test_the_library_reads_a_refused_robots_file_as_leave_to_fetch_nothing(
    monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    parser, _ = library_reads(monkeypatch, (status, b""))
    assert parser.disallow_all is True and parser.allow_all is False
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is False


@pytest.mark.parametrize("status", [500, 502, 503])
def test_the_library_notes_nothing_on_a_server_error_and_then_allows_nothing(
    monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    parser, _ = library_reads(monkeypatch, (status, b""))
    assert parser.allow_all is False and parser.disallow_all is False
    # It was never marked as read, and an unread file allows nothing.
    assert parser.mtime() == 0
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is False


def test_the_library_lets_the_error_out_when_the_server_does_not_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(urllib.error.URLError):
        library_reads(monkeypatch, urllib.error.URLError("invented: no such host"))
    with pytest.raises(TimeoutError):
        library_reads(monkeypatch, TimeoutError("invented: timed out"))


def test_the_library_follows_a_redirect_and_reads_another_hosts_robots_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parser, stand_in = library_reads(monkeypatch, (301, b"", {"Location": ELSEWHERE}))
    assert stand_in.addresses == [CSV_ROBOTS, ELSEWHERE]
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is False


def test_the_library_stops_on_a_robots_file_that_is_not_utf8(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(UnicodeDecodeError):
        library_reads(monkeypatch, (200, "User-agent: café\n".encode("latin-1")))


# What the fetch command does with a robots file: it stops unless each host
# either has no robots file, or has one that was read and allows the fetch.
#
# Since the correction after step E3, a host has no robots file when its
# server answers the request for it with status 404 or 410. Until then those
# two answers were the first two of the list below, and stopped the fetch.


def robots_for(answer: object, addresses: list[str] | None = None) -> tuple[fetch.Robots, StandIn]:
    stand_in = StandIn({CSV_ROBOTS: answer})
    found = fetch.read_robots(fetch.door(stand_in), AGENT, addresses or [CSV_ADDRESS])
    return found, stand_in


NO_ROBOTS_FILE = [
    ("there is none, 404", (404, b"")),
    ("it is gone, 410", (410, b"")),
    ("there is none, said with a page of text", (404, b"<title>Invented: not found</title>\n")),
    ("it is gone, said with rules that would forbid the fetch", (410, FORBIDS)),
]

CANNOT_BE_READ = [
    ("a bad request, 400", (400, b"")),
    ("it is refused, 401", (401, b"")),
    ("it is refused, 403", (403, b"")),
    ("a method that is not allowed, 405", (405, b"")),
    ("the server gave up waiting, 408", (408, b"")),
    ("too many requests", (429, b"")),
    ("withheld for a legal reason, 451", (451, b"")),
    ("a status that says nothing, 499", (499, b"")),
    ("a server error, 500", (500, b"")),
    ("a server error, 502", (502, b"")),
    ("a server error, 503", (503, b"")),
    ("a server error, 504", (504, b"")),
    ("a server error, 599", (599, b"")),
    ("a redirect, 301", (301, b"", {"Location": ELSEWHERE})),
    ("a redirect, 302", (302, b"", {"Location": "/robots2.txt"})),
    ("a redirect, 307", (307, b"", {"Location": ELSEWHERE})),
    ("a redirect, 308", (308, b"", {"Location": ELSEWHERE})),
    ("an answer with no content", (204, b"")),
    ("a part of the file, 206", (206, ALLOWS)),
    ("no answer", urllib.error.URLError("invented: no such host")),
    ("no answer in time", TimeoutError("invented: timed out")),
    ("a connection that is refused", ConnectionRefusedError("invented")),
    ("a connection that breaks off", http.client.IncompleteRead(b"User-agent")),
    ("a file that is not UTF-8", (200, "User-agent: café\nDisallow:\n".encode("latin-1"))),
    ("a file larger than the command reads", (200, b"#" * (fetch.ROBOTS_LIMIT + 1))),
]


@pytest.mark.parametrize("answer", [case[1] for case in CANNOT_BE_READ], ids=[case[0] for case in CANNOT_BE_READ])
def test_a_robots_file_that_cannot_be_read_is_noted_as_unread(answer: object) -> None:
    found, stand_in = robots_for(answer)
    assert (found.hosts, found.unread, found.refused) == (["register.example"], ["register.example"], [])
    # It is not taken for a host that has no robots file.
    assert found.absent == []
    assert found.allows is False
    # The robots file was asked for once, and nothing else was.
    assert stand_in.addresses == [CSV_ROBOTS]


@pytest.mark.parametrize("answer", [case[1] for case in NO_ROBOTS_FILE], ids=[case[0] for case in NO_ROBOTS_FILE])
def test_a_host_that_answers_that_it_has_no_robots_file_is_noted_as_absent(answer: object) -> None:
    found, stand_in = robots_for(answer)
    assert (found.hosts, found.absent) == (["register.example"], ["register.example"])
    # It is not listed as unread too, and nothing forbids the fetch.
    assert (found.unread, found.refused) == ([], [])
    assert found.allows is True
    # The robots file was asked for once, and nothing else was. What the
    # server sent with its answer was not read as a robots file.
    assert stand_in.addresses == [CSV_ROBOTS]


def test_the_fetch_goes_on_for_two_statuses_and_for_no_other_from_400_to_599() -> None:
    # The spec names 404 and 410. RFC 9309 would let a crawler go on for every
    # status from 400 to 499, and the spec says it is narrower than that.
    goes_on = []
    for status in range(400, 600):
        found, _ = robots_for((status, b""))
        assert found.hosts == ["register.example"], status
        # Each host is in one list and never in both.
        assert sorted([*found.absent, *found.unread]) == ["register.example"], status
        assert found.allows is bool(found.absent), status
        if found.absent:
            goes_on.append(status)
    assert goes_on == [404, 410] == list(fetch.NO_ROBOTS_FILE)


@pytest.mark.parametrize(
    ("answer", "said"),
    [
        (fetch.Answer(404, problem="the server answered with status 404"), True),
        (fetch.Answer(410, problem="the server answered with status 410"), True),
        (fetch.Answer(400, problem="the server answered with status 400"), False),
        (fetch.Answer(401, problem="the server answered with status 401"), False),
        (fetch.Answer(403, problem="the server answered with status 403"), False),
        (fetch.Answer(429, problem="the server answered with status 429"), False),
        (fetch.Answer(500, problem="the server answered with status 500"), False),
        (fetch.Answer(503, problem="the server answered with status 503"), False),
        (fetch.Answer(301, problem="the server answered with a redirect, status 301"), False),
        (fetch.Answer(204, problem="the server answered with status 204"), False),
        (fetch.Answer(None, problem="the server did not answer"), False),
        (fetch.Answer(None, problem="the server's answer broke off"), False),
        (fetch.Answer(200, problem="the answer is larger than 512000 bytes"), False),
        # A file that was returned is a file the host has.
        (fetch.Answer(200, b""), False),
        (fetch.Answer(200, ALLOWS), False),
    ],
)
def test_what_says_that_a_host_has_no_robots_file(answer: fetch.Answer, said: bool) -> None:
    assert fetch.has_no_robots_file(answer) is said


def test_the_librarys_own_reading_goes_on_where_the_command_stops(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Left to itself, the library takes status 400 and 429 as leave to fetch
    # everything. The command stops for both. That is why the command reads
    # the answer itself, and does not use the library's `read()`.
    for status in (400, 429):
        parser, _ = library_reads(monkeypatch, (status, b""))
        assert parser.can_fetch(AGENT, CSV_ADDRESS) is True
        found, _ = robots_for((status, b""))
        assert (found.allows, found.unread, found.absent) == (False, ["register.example"], [])


ALLOWING = [
    ("an empty file", b""),
    ("comments only", b"# An invented robots file.\n"),
    ("nothing disallowed", b"User-agent: *\nDisallow:\n"),
    ("another folder disallowed", b"User-agent: *\nDisallow: /private/\n"),
    ("everything allowed", b"User-agent: *\nAllow: /\n"),
    ("another agent disallowed", b"User-agent: other-bot\nDisallow: /\n"),
    ("this agent allowed by name", b"User-agent: *\nDisallow: /\n\nUser-agent: example-study-fetch\nDisallow:\n"),
    ("the data folder allowed first", b"User-agent: *\nAllow: /data/\nDisallow: /\n"),
    ("a file of the largest size read", b"User-agent: *\nDisallow:\n" + b"#" * (fetch.ROBOTS_LIMIT - 25)),
]

FORBIDDING = [
    ("everything disallowed", b"User-agent: *\nDisallow: /\n"),
    ("the data folder disallowed", b"User-agent: *\nDisallow: /data/\n"),
    ("the file itself disallowed", b"User-agent: *\nDisallow: /data/incidents.csv\n"),
    ("this agent disallowed by name", b"User-agent: *\nDisallow:\n\nUser-agent: example-study-fetch\nDisallow: /\n"),
    ("this agent named in capitals", b"User-agent: Example-Study-Fetch\nDisallow: /data/\n"),
    ("windows line ends", b"User-agent: *\r\nDisallow: /\r\n"),
    ("a byte-order mark before the first line", b"\xef\xbb\xbfUser-agent: *\nDisallow: /\n"),
]


@pytest.mark.parametrize("text", [case[1] for case in ALLOWING], ids=[case[0] for case in ALLOWING])
def test_a_robots_file_that_allows_the_fetch(text: bytes) -> None:
    found, stand_in = robots_for((200, text))
    assert (found.unread, found.refused, found.allows) == ([], [], True)
    assert stand_in.addresses == [CSV_ROBOTS]


@pytest.mark.parametrize("text", [case[1] for case in FORBIDDING], ids=[case[0] for case in FORBIDDING])
def test_a_robots_file_that_does_not_allow_the_fetch(text: bytes) -> None:
    found, _ = robots_for((200, text))
    assert (found.unread, found.refused, found.allows) == ([], [CSV_ADDRESS], False)


def test_the_library_would_not_see_a_first_line_behind_a_byte_order_mark() -> None:
    # This is why the command strips the mark before it hands the text over.
    marked = "﻿User-agent: *\nDisallow: /\n"
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(marked.splitlines())
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is True


def test_every_host_is_asked_before_the_command_stops() -> None:
    addresses = [
        "https://one.example/a.csv",
        "https://two.example/b.csv",
        "https://one.example/c.csv",
        "https://three.example/d.csv",
        "https://Two.Example/e.csv",
    ]
    stand_in = StandIn(
        {
            "https://one.example/robots.txt": (404, b""),
            "https://two.example/robots.txt": (200, b"User-agent: *\nDisallow: /e.csv\n"),
        }
    )
    found = fetch.read_robots(fetch.door(stand_in), AGENT, addresses)
    # One robots file for each host, each host once, in the order first met.
    assert stand_in.addresses == [
        "https://one.example/robots.txt",
        "https://two.example/robots.txt",
        "https://three.example/robots.txt",
    ]
    assert found.hosts == ["one.example", "two.example", "three.example"]
    # The first host has no robots file. The third did not answer.
    assert found.absent == ["one.example"]
    assert found.unread == ["three.example"]
    assert found.refused == ["https://Two.Example/e.csv"]
    assert found.allows is False


def test_a_host_with_no_robots_file_does_not_excuse_another_host() -> None:
    addresses = ["https://one.example/a.csv", "https://two.example/b.csv"]
    answers = {"https://one.example/robots.txt": (404, b"")}
    # The second host's robots file cannot be read.
    stand_in = StandIn({**answers, "https://two.example/robots.txt": (403, b"")})
    found = fetch.read_robots(fetch.door(stand_in), AGENT, addresses)
    assert (found.absent, found.unread, found.allows) == (["one.example"], ["two.example"], False)
    # The second host's robots file forbids its address.
    stand_in = StandIn({**answers, "https://two.example/robots.txt": (200, FORBIDS)})
    found = fetch.read_robots(fetch.door(stand_in), AGENT, addresses)
    assert (found.absent, found.unread) == (["one.example"], [])
    assert (found.refused, found.allows) == (["https://two.example/b.csv"], False)
    # Both hosts have no robots file, and the second says so with 410.
    stand_in = StandIn({**answers, "https://two.example/robots.txt": (410, b"")})
    found = fetch.read_robots(fetch.door(stand_in), AGENT, addresses)
    assert (found.absent, found.unread, found.refused) == (["one.example", "two.example"], [], [])
    assert found.allows is True


def test_a_robots_file_is_asked_for_on_the_port_the_data_is_on() -> None:
    stand_in = StandIn({"https://register.example:8443/robots.txt": (200, ALLOWS)})
    found = fetch.read_robots(
        fetch.door(stand_in), AGENT, ["https://register.example:8443/data/incidents.csv"]
    )
    assert found.hosts == ["register.example:8443"] and found.allows


# A gap that step E3 left open, and that the correction after step E4 closed.
# `SPEC.md` says the robots file is the one that RFC 9309 describes. The
# standard library's parser does not read every file as the RFC means it. In
# each of the three cases below it answers by itself that the fetch is
# allowed, where by the RFC it is not. Until the correction these tests were
# named `open_gap`, and held that the command went on. Now the command reads
# each robots file a second time, by the RFC's own rules, and fetches only
# when both readings allow it. So in each case the command stops.

CLOSED_GAP = [
    (
        "the first rule that matches wins, and not the longest",
        b"User-agent: *\nAllow: /\nDisallow: /data/\n",
    ),
    ("a `*` or a `$` in a rule is read as plain text", b"User-agent: *\nDisallow: /*.csv$\n"),
    (
        "a second group for every agent is dropped",
        b"User-agent: *\nDisallow: /private/\n\nUser-agent: *\nDisallow: /data/\n",
    ),
]


@pytest.mark.parametrize("text", [case[1] for case in CLOSED_GAP], ids=[case[0] for case in CLOSED_GAP])
def test_closed_gap_the_librarys_parser_by_itself_still_allows_the_fetch(text: bytes) -> None:
    # What the library does when it is left to itself has not changed.
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(text.decode("utf-8").splitlines())
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is True
    assert robots.allows(text.decode("utf-8"), AGENT, CSV_ADDRESS) is False


@pytest.mark.parametrize("text", [case[1] for case in CLOSED_GAP], ids=[case[0] for case in CLOSED_GAP])
def test_closed_gap_the_command_now_stops_where_the_librarys_parser_alone_would_go_on(
    text: bytes,
) -> None:
    found, stand_in = robots_for((200, text))
    assert (found.unread, found.refused, found.allows) == ([], [CSV_ADDRESS], False)
    assert stand_in.addresses == [CSV_ROBOTS]


@pytest.mark.parametrize("text", [case[1] for case in CLOSED_GAP], ids=[case[0] for case in CLOSED_GAP])
def test_closed_gap_a_whole_fetch_stops_and_says_so_in_the_log(tmp_path: Path, text: bytes) -> None:
    root = copy_registers(tmp_path)
    outcome, stand_in = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ROBOTS: (200, text)})
    assert outcome.lines[0] == (
        "fetch: stopped: a robots file does not allow this command to fetch the register's data"
    )
    # The data address was never asked for.
    assert stand_in.addresses == [CSV_ROBOTS]
    (line,) = log_lines(root)
    assert (line["robots_unread"], line["robots_allows"], line["addresses"]) == ([], False, [])
    assert not (root / "data" / "counts").exists()
    assert validate(root).refusals == []


def test_the_librarys_parser_matches_an_agents_name_anywhere_in_ours() -> None:
    # A group for an agent called `study` applies to `example-study-fetch`.
    # Here that errs towards stopping. The RFC's reading does not apply that
    # group, and allows the fetch. The command stops, because one reading
    # refuses.
    text = b"User-agent: study\nDisallow: /\n"
    found, _ = robots_for((200, text))
    assert found.refused == [CSV_ADDRESS]
    assert robots.allows(text.decode("utf-8"), AGENT, CSV_ADDRESS) is True


# Every case found where the two readings give different answers, for the
# fetch of the data address with the fixture's user agent. Each case gives
# the robots file, then what the library's parser says, then what the RFC's
# reading says. The command stops in every one of them, because it fetches
# only when both readings allow it.

DISAGREE = [
    # The library allows, and the RFC's reading does not.
    ("the first rule that matches wins", b"User-agent: *\nAllow: /\nDisallow: /data/\n", True, False),
    ("a `*` is plain text to the library", b"User-agent: *\nDisallow: /*.csv\n", True, False),
    ("a pattern that starts with `*`", b"User-agent: *\nDisallow: *.csv\n", True, False),
    ("a `$` is plain text to the library", b"User-agent: *\nDisallow: /data/incidents.csv$\n", True, False),
    (
        "a second group for every agent is dropped",
        b"User-agent: *\nDisallow: /private/\n\nUser-agent: *\nDisallow: /data/\n",
        True,
        False,
    ),
    (
        "a second group for this agent is dropped",
        b"User-agent: example-study-fetch\nDisallow: /private/\n\n"
        b"User-agent: example-study-fetch\nDisallow: /data/\n",
        True,
        False,
    ),
    ("a blank line after the user-agent line ends the group", b"User-agent: *\n\nDisallow: /\n", True, False),
    (
        "a blank line after another record ends the group",
        b"User-agent: *\nCrawl-delay: 5\n\nDisallow: /data/\n",
        True,
        False,
    ),
    (
        "a group named by a part of this agent's name is taken for it",
        b"User-agent: *\nDisallow: /\n\nUser-agent: study\nAllow: /\n",
        True,
        False,
    ),
    # The RFC's reading allows, and the library does not.
    ("the longest rule wins", b"User-agent: *\nDisallow: /\nAllow: /data/\n", False, True),
    ("a group named by a part of this agent's name", b"User-agent: study\nDisallow: /\n", False, True),
    (
        "a group whose user-agent line is followed by a blank line",
        b"User-agent: example-study-fetch\n\nAllow: /\n\nUser-agent: *\nDisallow: /\n",
        False,
        True,
    ),
]


@pytest.mark.parametrize(
    ("text", "library", "rfc"),
    [case[1:] for case in DISAGREE],
    ids=[case[0] for case in DISAGREE],
)
def test_where_the_two_readings_disagree_the_command_stops(text: bytes, library: bool, rfc: bool) -> None:
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(text.decode("utf-8").splitlines())
    assert parser.can_fetch(AGENT, CSV_ADDRESS) is library
    assert robots.allows(text.decode("utf-8"), AGENT, CSV_ADDRESS) is rfc
    found, _ = robots_for((200, text))
    assert (found.refused, found.allows) == ([CSV_ADDRESS], False)


@pytest.mark.parametrize(
    ("library_text", "rfc_text", "fetched"),
    [
        ("User-agent: *\nDisallow:\n", "User-agent: *\nDisallow:\n", True),
        ("User-agent: *\nDisallow: /b\n", "User-agent: *\nDisallow:\n", False),
        ("User-agent: *\nDisallow:\n", "User-agent: *\nDisallow: /b\n", False),
        ("User-agent: *\nDisallow: /b\n", "User-agent: *\nDisallow: /b\n", False),
    ],
    ids=["both allow", "only the library refuses", "only the rfc refuses", "both refuse"],
)
def test_each_reading_can_refuse_alone(library_text: str, rfc_text: str, fetched: bool) -> None:
    # Each reading is handed its own text here, so that one can refuse while
    # the other allows. The command hands both the same text.
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(library_text.splitlines())
    assert fetch.both_allow(parser, rfc_text, AGENT, "https://one.example/b") is fetched


# Step 1: the command refuses before it sends anything


def refused_before_sending(root: Path, key: str, start: str = LATER) -> list[str]:
    """Run a fetch that must be refused. Check that it asked for nothing and
    wrote nothing, and give the lines it printed."""
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, key, {**CSV_ANSWERS, **JSON_ANSWERS}, start)
    assert outcome.code == 1
    assert stand_in.asked == []
    assert snapshot(root) == before
    assert outcome.lines[0].startswith("fetch: refused: ")
    return [outcome.lines[0].removeprefix("fetch: refused: "), *outcome.lines[1:]]


@pytest.mark.parametrize("key", ["", ".", "..", "../registers/example-incidents", "a/b", "a\\b", "example incidents", "-x", "x-", "example-incidents.toml", "café"])
def test_a_key_that_is_not_a_plain_name_is_refused(tmp_path: Path, key: str) -> None:
    assert refused_before_sending(copy_registers(tmp_path), key) == [
        "that is not a register's key: the command takes a key of letters, digits, hyphens "
        "and underscores"
    ]


def test_a_register_with_no_file_is_refused(tmp_path: Path) -> None:
    assert refused_before_sending(copy_registers(tmp_path), "example-archive") == [
        "there is no readable file `data/registers/example-archive.toml`"
    ]
    # The key is matched as it is written, on every system.
    assert refused_before_sending(copy_registers(tmp_path / "again"), "Example-Incidents") == [
        "there is no readable file `data/registers/Example-Incidents.toml`"
    ]


@pytest.mark.parametrize(
    ("old", "new", "said"),
    [
        ('use = "data"', 'use = "linked_only"', "the register's `use` is not `data`"),
        ('use = "data"', 'use = "left_out"\nleft_out_on = 2031-05-30', "the register's `use` is not `data`"),
        ("fetch_allowed = true", "fetch_allowed = false", "the register's file does not say `fetch_allowed = true`"),
        ('data_urls = ["https://register.example/data/incidents.csv"]', "data_urls = []", "the register's `data_urls` names no address"),
        ("https://register.example/data/incidents.csv", "http://register.example/data/incidents.csv", "address 1 of the register's `data_urls` is not an `https` address"),
        ("https://register.example/data/incidents.csv", "file:///invented/incidents.csv", "address 1 of the register's `data_urls` is not an `https` address"),
        ("https://register.example/data/incidents.csv", "ftp://register.example/data/incidents.csv", "address 1 of the register's `data_urls` is not an `https` address"),
        ("https://register.example/data/incidents.csv", "https://reader@register.example/data/incidents.csv", "address 1 of the register's `data_urls` holds a user name before the host"),
        ("https://register.example/data/incidents.csv", "https://register.example/data/in cidents.csv", "address 1 of the register's `data_urls` holds a space or a character that is not plain ASCII"),
        (
            'data_urls = ["https://register.example/data/incidents.csv"]',
            'data_urls = ["https://register.example/data/incidents.csv", "https://register.example/data/more.csv"]',
            "the register's `data_urls` names more than one address, and `SPEC.md` does not say what the size and the hash of the copy are then",
        ),
        ("on = 2031-04-20\nhow = \"full_text\"\ncovered = \"the whole licence text\"", "on = 2031-06-02\nhow = \"full_text\"\ncovered = \"the whole licence text\"", "the register's licence is not recorded as read in full on or before today"),
        ("on = 2031-04-20\nhow = \"full_text\"\ncovered = \"the whole terms page", "on = 2031-06-02\nhow = \"full_text\"\ncovered = \"the whole terms page", "the register's terms is not recorded as read in full on or before today"),
    ],
)
def test_a_register_the_command_must_not_fetch_is_refused(
    tmp_path: Path, old: str, new: str, said: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, old, new)
    assert refused_before_sending(root, "example-incidents") == [said]


@pytest.mark.parametrize(
    ("old", "new", "check"),
    [
        ("open_licence = true", "open_licence = false", "CK-39"),
        ('how = "full_text"\ncovered = "the whole licence text"', 'how = "extracts"\ncovered = "the whole licence text"', "CK-40"),
        ('how = "full_text"\ncovered = "the whole terms page', 'how = "tool_summary"\ncovered = "the whole terms page', "CK-40"),
        ('credit = "Contains data from the Example Incident Register, Example Institute, under the Example Open Data Licence 1.0."', 'credit = ""', "CK-42"),
        ("fetch_allowed = true\n", "", "CK-27"),
        (CSV_ADDRESS, WITH_A_LOGIN, "CK-10"),
    ],
)
def test_a_register_whose_file_the_validator_refuses_is_not_fetched(
    tmp_path: Path, old: str, new: str, check: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, old, new)
    said = refused_before_sending(root, "example-incidents")
    assert said[0] == "the validator refuses a file that the fetch relies on"
    assert len(said) > 1 and all(line.startswith(f"{check} {INCIDENTS} ") for line in said[1:])


def test_the_terms_are_asked_for_only_where_the_register_publishes_terms(tmp_path: Path) -> None:
    # The second register publishes no terms, and its licence is read in full.
    root = copy_registers(tmp_path)
    outcome, _ = fetch_once(root, "example-observatory", JSON_ANSWERS)
    assert outcome.code == 0
    register = tomllib.loads((root / OBSERVATORY).read_text(encoding="utf-8"))
    assert register["terms_url"] == "none"
    assert [reading["of"] for reading in register["readings"]] == ["licence"]


def test_a_fault_in_another_registers_file_does_not_stop_the_fetch(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, "open_licence = true", "open_licence = false")
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS)
    assert outcome.code == 0, outcome.lines


@pytest.mark.parametrize(
    ("line", "said"),
    [
        ("", "`data/record.toml` gives no `fetch_agent`, and the command sends no other user agent"),
        ('fetch_agent = ""\n', "`data/record.toml` gives no `fetch_agent`, and the command sends no other user agent"),
        ('fetch_agent = "   "\n', "`data/record.toml` gives no `fetch_agent`, and the command sends no other user agent"),
        ('fetch_agent = " example-study-fetch/1"\n', "`fetch_agent` holds a character that is not plain ASCII, or a space at either end"),
        ('fetch_agent = "example-study-fetch/1\\nX-Invented: 1"\n', "`fetch_agent` holds a character that is not plain ASCII, or a space at either end"),
        ('fetch_agent = "example-study-fetch/1\\r\\n"\n', "`fetch_agent` holds a character that is not plain ASCII, or a space at either end"),
        ('fetch_agent = "café-fetch/1"\n', "`fetch_agent` holds a character that is not plain ASCII, or a space at either end"),
    ],
)
def test_the_command_sends_no_request_without_a_usable_user_agent(
    tmp_path: Path, line: str, said: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, RECORD, f'fetch_agent = "{AGENT}"\n', line)
    assert refused_before_sending(root, "example-incidents") == [said]


def test_the_command_refuses_when_there_is_no_record_file(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    (root / RECORD).unlink()
    said = refused_before_sending(root, "example-incidents")
    # With no record file there is no listed reader, so the readings do not count.
    assert said[0] == "the validator refuses a file that the fetch relies on"
    assert any(line.startswith(f"CK-28 {INCIDENTS} ") for line in said[1:])


# Step 2 was withdrawn on 2026-11-23, after step E5. Until then the command
# refused a fetch less than 24 hours after the last fetch of the register, and
# a fetch on a day that already had a count file of it. The owner removed the
# limit. A later fetch on the same day now writes a count file of its own, and
# never writes over one.


@pytest.mark.parametrize(
    "start",
    [
        # The cases that step 2 refused. The last line for this register is
        # dated 2031-05-16T06:10:00Z, and it fetched nothing.
        "2031-05-16T06:10:00",
        "2031-05-16T06:10:01",
        "2031-05-17T06:09:59",
        # A line dated after now.
        "2031-05-10T00:00:00",
        "2031-05-01T00:00:00",
        # The cases it let through.
        "2031-05-17T06:10:00",
        "2031-05-17T06:10:01",
    ],
)
def test_a_second_fetch_inside_24_hours_goes_ahead(tmp_path: Path, start: str) -> None:
    root = copy_good(tmp_path)
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, "example-incidents", CSV_ANSWERS, start)
    name = f"counts/example-incidents/{start[:10]}.toml"
    assert outcome == fetch.Outcome(0, [f"fetch: wrote `{name}` and line 5 of the fetch log"])
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    # What was there before is as it was. The log is added to.
    after = snapshot(root)
    assert set(after) - set(before) == {f"data/{name}"}
    assert [path for path in before if path != LOG and before[path] != after[path]] == []
    assert after[LOG].startswith(before[LOG])
    assert validate(root).refusals == []


def test_a_second_fetch_on_the_same_day_writes_a_count_file_of_its_own(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    first = "data/counts/example-incidents/2031-06-01.toml"
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS, "2031-06-01T06:00:00")
    assert outcome.lines == ["fetch: wrote `counts/example-incidents/2031-06-01.toml` and line 1 of the fetch log"]
    kept = (root / first).read_bytes()
    # Five minutes later the register lists one more item, in June.
    more = incidents_csv() + b"200,2031-06-01,AI agent,Invented incident 200\n"
    outcome, stand_in = fetch_once(
        root, "example-incidents", {**CSV_ANSWERS, CSV_ADDRESS: (200, more)}, "2031-06-01T06:05:00"
    )
    assert outcome == fetch.Outcome(
        0, ["fetch: wrote `counts/example-incidents/2031-06-01-2.toml` and line 2 of the fetch log"]
    )
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    # The first count file is as it was, byte for byte.
    assert (root / first).read_bytes() == kept
    second = "data/counts/example-incidents/2031-06-01-2.toml"
    earlier = tomllib.loads(kept.decode("utf-8"))
    later = tomllib.loads((root / second).read_text(encoding="utf-8"))
    assert earlier["fetched"] == later["fetched"] == datetime.date(2031, 6, 1)
    assert (earlier["series"]["all"]["2031-06"], later["series"]["all"]["2031-06"]) == (0, 1)
    assert later["copy_sha256"] == hashlib.sha256(more).hexdigest() != earlier["copy_sha256"]
    # Each line names its own count file, with that file's hash.
    first_line, second_line = log_lines(root)
    assert (first_line["counts_file"], second_line["counts_file"]) == (
        first.removeprefix("data/"),
        second.removeprefix("data/"),
    )
    assert first_line["counts_sha256"] == spec_content_hash(earlier)
    assert second_line["counts_sha256"] == spec_content_hash(later)
    # A third fetch that day writes a third count file.
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS, "2031-06-01T23:59:00")
    assert outcome.lines == ["fetch: wrote `counts/example-incidents/2031-06-01-3.toml` and line 3 of the fetch log"]
    assert (root / first).read_bytes() == kept
    names = sorted(path.name for path in (root / "data/counts/example-incidents").iterdir())
    assert names == ["2031-06-01-2.toml", "2031-06-01-3.toml", "2031-06-01.toml"]
    assert validate(root).refusals == []


def test_the_latest_count_file_is_the_one_the_last_fetch_wrote(tmp_path: Path) -> None:
    # A chart is drawn from the latest count file. With two fetches on one
    # day, that is the second, which the last line of the log names.
    root = copy_registers(tmp_path)
    for start in ("2031-06-01T06:00:00", "2031-06-01T07:00:00", "2031-06-02T06:00:00", "2031-06-02T09:00:00"):
        assert fetch_once(root, "example-incidents", CSV_ANSWERS, start)[0].code == 0
    names = [path.name for path in (root / "data/counts/example-incidents").iterdir()]
    latest = max(names, key=formats.counts_order)
    assert latest == "2031-06-02-2.toml"
    assert log_lines(root)[-1]["counts_file"] == f"counts/example-incidents/{latest}"
    # Sorted as text, the last name is not the latest.
    assert sorted(names)[-1] == "2031-06-02.toml"


def test_a_fetch_of_another_register_on_the_same_day_names_its_count_file_by_the_date(tmp_path: Path) -> None:
    # The number counts the fetches of one register on one day. Another
    # register's count files do not move it.
    root = copy_registers(tmp_path)
    assert fetch_once(root, "example-incidents", CSV_ANSWERS, "2031-06-01T06:00:00")[0].code == 0
    outcome, _ = fetch_once(root, "example-observatory", JSON_ANSWERS, "2031-06-01T06:00:10")
    assert outcome.lines == [
        "fetch: wrote `counts/example-observatory/2031-06-01.toml` and line 2 of the fetch log"
    ]


def test_a_later_run_the_same_day_goes_ahead_whatever_the_first_try_did(tmp_path: Path) -> None:
    # Each first try, and whether it wrote a count file.
    tries = [
        (CSV_ANSWERS, True),
        # The host has no robots file, and the fetch went on.
        ({**CSV_ANSWERS, CSV_ROBOTS: (404, b"")}, True),
        # The robots file could not be read, and the fetch stopped.
        ({CSV_ROBOTS: (403, b"")}, False),
        ({CSV_ROBOTS: (200, FORBIDS)}, False),
        ({CSV_ROBOTS: (200, ALLOWS), CSV_ADDRESS: (503, b"")}, False),
        ({CSV_ROBOTS: (200, ALLOWS), CSV_ADDRESS: (200, b"not,a,copy\n")}, False),
    ]
    for place, (answers, wrote) in enumerate(tries):
        root = copy_registers(tmp_path / str(place))
        fetch_once(root, "example-incidents", answers, "2031-06-01T06:00:00")
        outcome, stand_in = fetch_once(root, "example-incidents", CSV_ANSWERS, "2031-06-01T06:01:00")
        name = "2031-06-01-2.toml" if wrote else "2031-06-01.toml"
        assert outcome.lines == [
            f"fetch: wrote `counts/example-incidents/{name}` and line 2 of the fetch log"
        ], place
        assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS], place
        assert [line["n"] for line in log_lines(root)] == [1, 2], place
        assert validate(root).refusals == [], place


def test_a_count_file_already_there_for_today_is_never_written_over(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    made = "data/counts/example-incidents/2031-06-01.toml"
    write(root, made, "# Invented example. A file put here by hand.\n")
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS)
    # The command writes the next name of the day, and leaves the file there alone.
    assert outcome.lines == [
        "fetch: wrote `counts/example-incidents/2031-06-01-2.toml` and line 1 of the fetch log"
    ]
    assert (root / made).read_text(encoding="utf-8") == "# Invented example. A file put here by hand.\n"
    # The validator still refuses the file put there by hand, and nothing the command wrote.
    assert {refusal.file for refusal in validate(root).refusals} == {made}


@pytest.mark.parametrize(
    ("there", "written"),
    [
        ([], "2031-06-01.toml"),
        (["2031-06-01.toml"], "2031-06-01-2.toml"),
        (["2031-06-01.toml", "2031-06-01-2.toml"], "2031-06-01-3.toml"),
        # The number goes one past the highest, and fills no gap.
        (["2031-06-01.toml", "2031-06-01-3.toml"], "2031-06-01-4.toml"),
        (["2031-06-01-2.toml"], "2031-06-01-3.toml"),
        (["2031-06-01.toml", "2031-06-01-9.toml"], "2031-06-01-10.toml"),
        # Files of other days, and names that are not a count file's, do not count.
        (["2031-05-31.toml", "2031-05-31-2.toml", "2031-06-02.toml"], "2031-06-01.toml"),
        (["2031-06-01-1.toml", "2031-06-01-02.toml", "2031-06-01-x.toml", "notes.txt"], "2031-06-01.toml"),
    ],
)
def test_the_name_of_the_next_count_file_of_a_day(tmp_path: Path, there: list[str], written: str) -> None:
    folder = tmp_path / "data" / "counts" / "example-incidents"
    folder.mkdir(parents=True)
    for name in there:
        (folder / name).write_text("# Invented example.\n", encoding="utf-8")
    assert fetch.next_counts_name(tmp_path, "example-incidents", datetime.date(2031, 6, 1)) == written
    # Asking writes nothing.
    assert sorted(path.name for path in folder.iterdir()) == sorted(there)


def test_the_name_of_the_first_count_file_of_a_register_with_no_folder_yet(tmp_path: Path) -> None:
    assert fetch.next_counts_name(tmp_path, "example-incidents", datetime.date(2031, 6, 1)) == "2031-06-01.toml"
    assert not (tmp_path / "data").exists()


def test_the_withdrawn_limit_is_gone_from_the_code() -> None:
    from fleetrecord import checks, fetchlog

    assert not hasattr(checks, "A_DAY") and not hasattr(fetchlog, "last_fetch")
    assert "fetch_a_day_apart" not in vars(checks)
    source = (REPO_ROOT / "fleetrecord" / "fetch.py").read_text(encoding="utf-8")
    run = ast.get_source_segment(source, next(
        node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == "run"
    ))
    assert "last_fetch" not in run and "A_DAY" not in run
    assert "less than 24 hours ago, at" not in run and "already a count file for today" not in run


def test_a_log_that_cannot_take_another_line_stops_the_fetch_before_it_sends(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    write(root, LOG, "# Invented example. A log with no line, written as a plain list.\nfetch = []\n")
    assert validate(root).refusals == []
    assert refused_before_sending(root, "example-incidents") == [
        "the fetch log cannot take another line as it is written"
    ]


def test_a_log_the_validator_refuses_stops_the_fetch_before_it_sends(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, LOG, "n = 4\n", 'n = 4\nnote = "Invented."\n')
    said = refused_before_sending(root, "example-incidents")
    assert said == [
        "the validator refuses a file that the fetch relies on",
        f"CK-27 {LOG} fetch[4].note: unknown field",
    ]


# Step 3: the robots file stops the fetch, and a host with no robots file
# does not


@pytest.mark.parametrize("answer", [case[1] for case in CANNOT_BE_READ], ids=[case[0] for case in CANNOT_BE_READ])
def test_the_fetch_stops_when_a_robots_file_cannot_be_read(tmp_path: Path, answer: object) -> None:
    root = copy_registers(tmp_path)
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ROBOTS: answer})
    assert outcome == fetch.Outcome(
        1,
        [
            "fetch: stopped: the robots file of 1 of 1 hosts could not be read",
            "fetch: no address was fetched. Line 1 of the fetch log says so.",
        ],
    )
    # The data address was never asked for.
    assert stand_in.addresses == [CSV_ROBOTS]
    assert set(snapshot(root)) - set(before) == {LOG}
    assert log_lines(root) == [
        {
            "n": 1,
            "register": "example-incidents",
            "at": moment("2031-06-01T06:00:02"),
            "robots_at": moment("2031-06-01T06:00:01"),
            "robots_hosts": ["register.example"],
            "robots_unread": ["register.example"],
            "robots_absent": [],
            "robots_allows": False,
            "addresses": [],
        }
    ]
    assert validate(root).refusals == []


@pytest.mark.parametrize("text", [case[1] for case in FORBIDDING], ids=[case[0] for case in FORBIDDING])
def test_the_fetch_stops_when_a_robots_file_does_not_allow_it(tmp_path: Path, text: bytes) -> None:
    root = copy_registers(tmp_path)
    outcome, stand_in = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ROBOTS: (200, text)})
    assert outcome == fetch.Outcome(
        1,
        [
            "fetch: stopped: a robots file does not allow this command to fetch the register's data",
            "fetch: no address was fetched. Line 1 of the fetch log says so.",
        ],
    )
    assert stand_in.addresses == [CSV_ROBOTS]
    (line,) = log_lines(root)
    assert (line["robots_unread"], line["robots_allows"], line["addresses"]) == ([], False, [])
    assert not {"copy_bytes", "copy_sha256", "counts_file", "counts_sha256"} & set(line)
    assert not (root / "data" / "counts").exists()
    assert validate(root).refusals == []


def test_the_two_ways_a_fetch_stops_are_the_third_and_fourth_lines_of_the_specs_example(tmp_path: Path) -> None:
    not_allowed, unread = fetch_log_example()[2:4]
    assert (not_allowed["robots_allows"], not_allowed["robots_unread"]) == (False, [])
    assert (unread["robots_allows"], unread["robots_unread"]) == (False, unread["robots_hosts"])
    root = copy_registers(tmp_path)
    fetch_once(root, "example-incidents", {CSV_ROBOTS: (200, FORBIDS)}, "2031-05-16T06:09:56")
    # Until the correction after step E3, this second fetch stopped at an
    # answer of 404. That answer no longer stops a fetch, so the server here
    # fails with 503.
    fetch_once(root, "example-observatory", {JSON_ROBOTS: (503, b"")}, "2031-05-17T06:09:57")
    first, second = log_lines(root)
    assert {**first, "n": 3} == {**not_allowed, "at": first["at"], "robots_at": first["robots_at"]}
    assert {**second, "n": 4} == {**unread, "at": second["at"], "robots_at": second["robots_at"]}


@pytest.mark.parametrize("answer", [case[1] for case in NO_ROBOTS_FILE], ids=[case[0] for case in NO_ROBOTS_FILE])
def test_the_fetch_goes_on_when_a_host_has_no_robots_file(tmp_path: Path, answer: object) -> None:
    root = copy_registers(tmp_path)
    before = snapshot(root)
    outcome, stand_in = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ROBOTS: answer})
    assert outcome == fetch.Outcome(
        0, ["fetch: wrote `counts/example-incidents/2031-06-01.toml` and line 1 of the fetch log"]
    )
    # The robots file was asked for once, and then the one address, once.
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    added = "data/counts/example-incidents/2031-06-01.toml"
    assert set(snapshot(root)) - set(before) == {LOG, added}
    (line,) = log_lines(root)
    # The line says why the fetch went on: the host has no robots file. It
    # does not say that a robots file was read, or that one could not be.
    assert (line["robots_hosts"], line["robots_absent"]) == (["register.example"], ["register.example"])
    assert (line["robots_unread"], line["robots_allows"]) == ([], True)
    assert line["addresses"] == [CSV_ADDRESS]
    copy = incidents_csv()
    assert (line["copy_bytes"], line["copy_sha256"]) == (len(copy), hashlib.sha256(copy).hexdigest())
    counted = tomllib.loads((root / added).read_text(encoding="utf-8"))
    assert line["counts_file"] == added.removeprefix("data/")
    assert line["counts_sha256"] == spec_content_hash(counted)
    # The counts are those of a fetch whose robots file was read.
    example = next(e for e in count_examples() if e["register"] == "example-incidents")
    assert {key: counted["series"][key]["2031-04"] for key in counted["series"]} == {
        key: example["series"][key]["2031-04"] for key in example["series"]
    }
    assert validate(root).refusals == []


def test_a_fetch_that_went_on_for_a_host_with_no_robots_file_is_the_fifth_line_of_the_specs_example(
    tmp_path: Path,
) -> None:
    fourth, fifth = fetch_log_example()[3:5]
    assert fourth["robots_unread"] == fifth["robots_absent"] == ["data.observatory.example"]
    root = copy_good(tmp_path)
    # The good fixture's log ends with the fourth line: a fetch of this
    # register that stopped, because the robots file could not be read. Two
    # weeks later the same host answers that it has none.
    copy = observatory_json(in_may=2)
    outcome, stand_in = fetch_once(
        root,
        "example-observatory",
        {JSON_ROBOTS: (404, b""), JSON_ADDRESS: (200, copy)},
        "2031-05-31T06:09:57",
    )
    assert outcome == fetch.Outcome(
        0, ["fetch: wrote `counts/example-observatory/2031-05-31.toml` and line 5 of the fetch log"]
    )
    assert stand_in.addresses == [JSON_ROBOTS, JSON_ADDRESS]
    lines = log_lines(root)
    assert lines[:4] == fetch_log_example()[:4]
    written = tomllib.loads((root / "data" / fifth["counts_file"]).read_text(encoding="utf-8"))
    # The line is the spec's fifth line, with this copy's size and hashes.
    assert lines[4] == {
        **fifth,
        "at": moment("2031-05-31T06:09:59"),
        "robots_at": moment("2031-05-31T06:09:58"),
        "copy_bytes": len(copy),
        "copy_sha256": hashlib.sha256(copy).hexdigest(),
        "counts_sha256": spec_content_hash(written),
    }
    # The counts are those of the spec's third count file.
    example = next(e for e in count_examples() if str(e["fetched"]) == "2031-05-31")
    assert written == {
        **example,
        "copy_bytes": len(copy),
        "copy_sha256": hashlib.sha256(copy).hexdigest(),
    }
    assert validate(root).refusals == []


def test_a_host_with_no_robots_file_is_asked_again_at_the_next_fetch(tmp_path: Path) -> None:
    # The command keeps nothing of what a host answered. A host that had no
    # robots file one day is asked again the next time, and its rules are
    # followed once it has some.
    root = copy_registers(tmp_path)
    outcome, _ = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ROBOTS: (404, b"")})
    assert outcome.code == 0
    outcome, stand_in = fetch_once(
        root, "example-incidents", {**CSV_ANSWERS, CSV_ROBOTS: (200, FORBIDS)}, "2031-06-15T06:00:00"
    )
    assert outcome.code == 1 and stand_in.addresses == [CSV_ROBOTS]
    first, second = log_lines(root)
    assert (first["robots_absent"], first["robots_allows"]) == (["register.example"], True)
    assert (second["robots_absent"], second["robots_allows"]) == ([], False)
    assert second["addresses"] == []
    assert validate(root).refusals == []


# Step 4: the address itself cannot be fetched. `SPEC.md` does not say what
# the log holds then. The command writes a line, because it asked a server for
# something, and the line names no address as fetched. Until the correction
# after step E5 the line also kept the command from trying again that day.

NOT_FETCHED = [
    ("a redirect", (302, b"", {"Location": ELSEWHERE}), "the server answered with a redirect, status 302"),
    ("a missing file", (404, b""), "the server answered with status 404"),
    ("a server error", (500, b""), "the server answered with status 500"),
    ("no answer", urllib.error.URLError("invented"), "the server did not answer"),
    ("no answer in time", TimeoutError("invented"), "the server did not answer"),
]


@pytest.mark.parametrize(("answer", "problem"), [case[1:] for case in NOT_FETCHED], ids=[case[0] for case in NOT_FETCHED])
def test_a_fetch_whose_address_cannot_be_fetched_writes_a_line_and_no_counts(
    tmp_path: Path, answer: object, problem: str
) -> None:
    root = copy_registers(tmp_path)
    outcome, stand_in = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ADDRESS: answer, ELSEWHERE: (200, incidents_csv())})
    assert outcome == fetch.Outcome(
        1,
        [
            f"fetch: failed: the register's data could not be fetched: {problem}",
            "fetch: no count file was written. Line 1 of the fetch log records the try.",
        ],
    )
    # The address was asked for once. Nothing was followed, and nothing was tried again.
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    (line,) = log_lines(root)
    assert (line["robots_allows"], line["robots_unread"], line["addresses"]) == (True, [], [])
    assert not {"copy_bytes", "copy_sha256", "counts_file", "counts_sha256"} & set(line)
    assert not (root / "data" / "counts").exists()
    assert validate(root).refusals == []


def test_a_copy_larger_than_the_command_reads_is_not_counted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(fetch, "COPY_LIMIT", len(incidents_csv()) - 1)
    root = copy_registers(tmp_path)
    outcome, _ = fetch_once(root, "example-incidents", CSV_ANSWERS)
    assert outcome.code == 1 and "is larger than" in outcome.lines[0]
    assert log_lines(root)[0]["addresses"] == []
    assert not (root / "data" / "counts").exists()


# Step 5: the copy cannot be counted

UNCOUNTABLE = [
    ("not a table with a header", b"", "the copy has no header row"),
    ("a web page in place of the data", b"<!doctype html>\n<title>Invented</title>\n", 'the copy has no field named "reported"'),
    ("no field for the date", b"id,tags,title\n1,x,y\n", 'the copy has no field named "reported"'),
    ("a row with a field too few", b"id,reported,tags,title\n1,2031-04-01,x\n", "row 2 of the copy has 3 fields, and the header row has 4"),
    ("an item with no date", b"id,reported,tags,title\n1,,x,y\n", 'item 1 of the copy has no date the command can read in the field "reported"'),
    ("a date in another form", b"id,reported,tags,title\n1,01/04/2031,x,y\n", 'item 1 of the copy has no date the command can read in the field "reported"'),
    ("text that is not UTF-8", "id,reported,tags,title\n1,2031-04-01,x,café\n".encode("latin-1"), "the copy is not UTF-8"),
]


@pytest.mark.parametrize(("copy", "reason"), [case[1:] for case in UNCOUNTABLE], ids=[case[0] for case in UNCOUNTABLE])
def test_a_copy_that_cannot_be_counted_writes_a_line_and_no_counts(
    tmp_path: Path, copy: bytes, reason: str
) -> None:
    root = copy_registers(tmp_path)
    outcome, stand_in = fetch_once(root, "example-incidents", {**CSV_ANSWERS, CSV_ADDRESS: (200, copy)})
    assert outcome == fetch.Outcome(
        1,
        [
            f"fetch: failed: the copy could not be counted: {reason}",
            "fetch: no count file was written. Line 1 of the fetch log records the try.",
        ],
    )
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS]
    (line,) = log_lines(root)
    # The address was fetched, so the line names it, with the copy's size and hash.
    assert line["addresses"] == [CSV_ADDRESS]
    assert (line["copy_bytes"], line["copy_sha256"]) == (len(copy), hashlib.sha256(copy).hexdigest())
    assert not {"counts_file", "counts_sha256"} & set(line)
    assert not (root / "data" / "counts").exists()
    assert validate(root).refusals == []


def test_a_json_register_whose_copy_is_not_a_list_is_not_counted(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    wrapped = json.dumps({"items": json.loads(observatory_json())}).encode("utf-8")
    outcome, _ = fetch_once(root, "example-observatory", {**JSON_ANSWERS, JSON_ADDRESS: (200, wrapped)})
    assert outcome.lines[0] == "fetch: failed: the copy could not be counted: the copy is not one list of items"


# A register whose file gives `items_key`, which the correction after step E4
# added: its JSON copy holds the items in a list inside a table.

WITH_A_KEY = ('format = "json"\n', 'format = "json"\nitems_key = "entries"\n')


def wrapped_copy(**lists: list) -> bytes:
    """An invented copy: a table with a count, a note, and the lists given."""
    return json.dumps({"count": 3, "note": "An invented feed.", **lists}).encode("utf-8")


def test_a_fetch_counts_the_list_under_the_key_the_register_names(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, *WITH_A_KEY)
    items = json.loads(observatory_json())
    # A decoy list stands first, with other counts.
    decoy = [{"confirmed_on": "2031-02-11", "category": "agent-led"}] * 9
    copy = wrapped_copy(older=decoy, entries=items)
    outcome, stand_in = fetch_once(
        root, "example-observatory", {**JSON_ANSWERS, JSON_ADDRESS: (200, copy)}, "2031-05-03T06:09:58"
    )
    assert outcome.code == 0, outcome.lines
    assert stand_in.addresses == [JSON_ROBOTS, JSON_ADDRESS]
    written = tomllib.loads((root / "data/counts/example-observatory/2031-05-03.toml").read_text(encoding="utf-8"))
    # The counts are those of the spec's count file, from the list under the key.
    example = next(e for e in count_examples() if e["register"] == "example-observatory")
    assert written["series"] == example["series"]
    # The size and the hash are those of the whole copy that was fetched.
    (line,) = log_lines(root)
    assert (line["copy_bytes"], line["copy_sha256"]) == (len(copy), hashlib.sha256(copy).hexdigest())
    assert validate(root).refusals == []


@pytest.mark.parametrize(
    ("copy", "reason"),
    [
        (observatory_json(), 'the copy is not a table that holds its items under the key "entries"'),
        (wrapped_copy(items=[]), 'the copy has no key "entries" at its top level'),
        (wrapped_copy(entries={"first": {}}), 'what the copy holds under the key "entries" is not one list of items'),
        (wrapped_copy(entries=["one", "two"]), "item 1 of the copy is not a table of fields"),
    ],
    ids=["one list and no table", "no such key", "a table under the key", "a list of texts"],
)
def test_a_copy_with_no_list_of_tables_under_the_key_writes_a_line_and_no_counts(
    tmp_path: Path, copy: bytes, reason: str
) -> None:
    root = copy_registers(tmp_path)
    change(root, OBSERVATORY, *WITH_A_KEY)
    outcome, _ = fetch_once(root, "example-observatory", {**JSON_ANSWERS, JSON_ADDRESS: (200, copy)})
    assert outcome.code == 1
    assert outcome.lines[0] == f"fetch: failed: the copy could not be counted: {reason}"
    (line,) = log_lines(root)
    assert line["addresses"] == [JSON_ADDRESS] and "counts_file" not in line
    assert not (root / "data" / "counts").exists()
    assert validate(root).refusals == []


def test_a_register_whose_key_stands_beside_csv_is_not_fetched(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    change(root, INCIDENTS, 'format = "csv"\n', 'format = "csv"\nitems_key = "entries"\n')
    lines = refused_before_sending(root, "example-incidents")
    assert lines[0] == "the validator refuses a file that the fetch relies on"
    assert lines[1].startswith("CK-27 data/registers/example-incidents.toml items_key: ")


# The command's own files pass the checks it is held to


def test_three_fetches_on_three_days_leave_a_tree_the_validator_passes(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    for start in ("2031-06-01T06:00:00", "2031-06-02T06:00:10", "2031-06-15T09:30:00"):
        assert fetch_once(root, "example-incidents", CSV_ANSWERS, start)[0].code == 0
        assert fetch_once(root, "example-observatory", JSON_ANSWERS, start)[0].code == 0
    lines = log_lines(root)
    assert [line["n"] for line in lines] == [1, 2, 3, 4, 5, 6]
    assert len(list((root / "data" / "counts").rglob("*.toml"))) == 6
    result = validate(root)
    assert result.refusals == [] and result.files == 3 + 1 + 6


def test_a_count_file_the_command_wrote_is_refused_once_it_is_changed_by_hand(tmp_path: Path) -> None:
    root = copy_registers(tmp_path)
    fetch_once(root, "example-incidents", CSV_ANSWERS, "2031-05-02T06:09:57")
    assert validate(root).refusals == []
    change(root, INCIDENT_COUNTS, '"2031-03" = 17', '"2031-03" = 71')
    assert [(r.check, r.file) for r in validate(root).refusals] == [("CK-47", INCIDENT_COUNTS)]


LONG_LABEL = "invented0" * 4


def on_a_host_with_a_long_label(root: Path) -> tuple[str, dict[str, object]]:
    """Move the first register's data to a host whose label holds a run that
    the run rule refuses, and give the answers for it."""
    address = f"https://{LONG_LABEL}.example/data/incidents.csv"
    change(root, INCIDENTS, CSV_ADDRESS, address)
    answers = {f"https://{LONG_LABEL}.example/robots.txt": (200, ALLOWS), address: (200, incidents_csv())}
    return address, answers


def test_a_register_whose_data_is_on_a_host_with_a_long_label_is_fetched(tmp_path: Path) -> None:
    # Since the correction after step E4, the run rule of CK-10 is lifted in
    # the fields of the fetch log that name hosts. Until then the line this
    # fetch writes was refused, and the test below used it to show that.
    root = copy_registers(tmp_path)
    address, answers = on_a_host_with_a_long_label(root)
    outcome, _ = fetch_once(root, "example-incidents", answers)
    assert outcome.code == 0, outcome.lines
    assert log_lines(root)[0]["robots_hosts"] == [f"{LONG_LABEL}.example"]
    assert validate(root).refusals == []


def test_the_command_says_so_when_the_validator_refuses_what_it_wrote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The command holds what it wrote to the checks, and says so. It takes
    # nothing back: the fetch happened, and the line is the record of it.
    # Since the correction after step E4, no input these tests know makes the
    # validator refuse what the command writes. So this test puts back, for
    # its own run, the run rule as it held in the host fields until then.
    before = tuple(
        field for field in formats.FETCH_LOG.run_rule_lifted if field[-1] not in ROBOTS_HOST_FIELDS
    )
    assert len(before) == len(formats.FETCH_LOG.run_rule_lifted) - 3
    monkeypatch.setattr(formats, "FETCH_LOG", dataclasses.replace(formats.FETCH_LOG, run_rule_lifted=before))
    root = copy_registers(tmp_path)
    address, answers = on_a_host_with_a_long_label(root)
    assert validate(root).refusals == []
    outcome, stand_in = fetch_once(root, "example-incidents", answers)
    assert outcome == fetch.Outcome(
        1,
        [
            "fetch: failed: the validator refuses what the fetch wrote",
            f"CK-10 {LOG} fetch[1].robots_hosts[1]: holds an unbroken run of 32 or more "
            "characters that holds a letter and a digit",
        ],
    )
    assert len(stand_in.asked) == 2
    assert log_lines(root)[0]["addresses"] == [address]
    assert (root / "data" / "counts" / "example-incidents" / "2031-06-01.toml").is_file()


# The way in for the tests, and what cannot use it


def test_with_no_stand_in_the_command_goes_for_the_network_and_the_block_stops_it(tmp_path: Path) -> None:
    # This is a run as a person would make it, apart from the clock. Nothing
    # stands in for the network, so the block on the test run is what stops it.
    root = copy_registers(tmp_path)
    before = snapshot(root)
    blocked_before = len(netblock.ATTEMPTS)
    with pytest.raises(netblock.NetworkBlocked):
        fetch.run(root, "example-incidents", clock=Clock(LATER))
    made = netblock.ATTEMPTS[blocked_before:]
    # The attempt was made on purpose, so its note is cleared.
    del netblock.ATTEMPTS[blocked_before:]
    assert made == ["socket.create_connection"]
    assert snapshot(root) == before


def test_the_stand_in_and_the_clock_are_python_arguments_and_nothing_else_sets_them() -> None:
    parameters = inspect.signature(fetch.run).parameters
    assert list(parameters) == ["root", "key", "transport", "clock"]
    for name in ("transport", "clock"):
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
        assert parameters[name].default is None
    # The package calls the command in one place, and passes neither.
    calls = []
    for path in sorted((REPO_ROOT / "fleetrecord").glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "run" and getattr(node.func.value, "id", "") == "fetch":
                    calls.append((path.name, len(node.args), [k.arg for k in node.keywords]))
    assert calls == [("cli.py", 2, [])]


def test_the_fetch_module_reads_no_environment_variable_and_no_setting_from_a_file() -> None:
    source = (REPO_ROOT / "fleetrecord" / "fetch.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module)
    assert "os" not in imported and "sys" not in imported and "importlib" not in imported
    named = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    named |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not named & {"environ", "getenv", "getproxies", "os", "sys", "__import__"}
    # Inside `run`, the handler is used in one place: it is handed to the door.
    run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run")
    calls = [
        node
        for node in ast.walk(run)
        if isinstance(node, ast.Call)
        and any(isinstance(arg, ast.Name) and arg.id == "transport" for arg in node.args)
    ]
    uses = [n for n in ast.walk(run) if isinstance(n, ast.Name) and n.id == "transport"]
    assert len(uses) == 1 and [call.func.id for call in calls] == ["door"]


def test_the_command_line_has_no_option_for_the_handler_or_for_the_time() -> None:
    top = cli.parser()
    subparsers = next(a for a in top._actions if a.dest == "command")
    options = {
        option
        for action in subparsers.choices["fetch"]._actions
        for option in (action.option_strings or [action.dest])
    }
    assert options == {"-h", "--help", "register", "--root"}


def test_no_field_of_a_data_file_names_a_handler_a_time_or_a_local_file() -> None:
    for file_format in formats.FORMATS:
        names = set(file_format.table.fields)
        assert not names & {"transport", "handler", "opener", "clock", "now", "today", "proxy", "path", "file"}
    assert "fetch_agent" in formats.RECORD.table.fields


# The command line


def test_the_command_runs_from_the_command_line_and_prints_what_it_did(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = copy_registers(tmp_path)
    stand_in = StandIn(CSV_ANSWERS)
    real_door = fetch.door
    monkeypatch.setattr(fetch, "door", lambda transport=None: real_door(stand_in))
    monkeypatch.setattr(fetch, "utc_now", Clock(LATER))
    assert cli.main(["fetch", "example-incidents", "--root", str(root)]) == 0
    assert capsys.readouterr().out == (
        "fetch: wrote `counts/example-incidents/2031-06-01.toml` and line 1 of the fetch log\n"
    )
    # Until the correction after step E5, a second run the same day was
    # refused. It now writes a count file of its own.
    assert cli.main(["fetch", "example-incidents", "--root", str(root)]) == 0
    assert capsys.readouterr().out == (
        "fetch: wrote `counts/example-incidents/2031-06-01-2.toml` and line 2 of the fetch log\n"
    )
    assert stand_in.addresses == [CSV_ROBOTS, CSV_ADDRESS] * 2


def test_a_wrong_command_line_exits_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for wrong in (["fetch"], ["fetch", "a", "b"], ["fetch", "a", "--transport", "x"], ["fetch", "a", "--today", "2031-06-01"]):
        with pytest.raises(SystemExit) as stopped:
            cli.main(wrong)
        assert stopped.value.code == 2
        capsys.readouterr()
    assert cli.main(["fetch", "example-incidents", "--root", str(tmp_path / "missing")]) == 2


def test_run_as_a_person_would_the_fixture_is_refused_before_anything_is_sent(tmp_path: Path) -> None:
    # The fixtures are set in 2031, so by the machine's own clock the licence
    # is not read yet. The command stops there and reaches for no network.
    root = copy_registers(tmp_path)
    before = snapshot(root)
    ran = run_command("fetch", "example-incidents", "--root", str(root))
    assert ran.returncode == 1
    assert ran.stdout == (
        "fetch: refused: the register's licence is not recorded as read in full on or "
        "before today\n"
    )
    assert snapshot(root) == before
    # The good fixture is refused in the same way, and nothing in it changes.
    before = snapshot(GOOD)
    ran = run_command("fetch", "example-incidents", "--root", str(GOOD))
    assert ran.returncode == 1 and ran.stdout.startswith("fetch: refused: ")
    assert snapshot(GOOD) == before


def test_the_help_says_that_the_command_touches_the_network() -> None:
    ran = run_command("fetch", "--help")
    assert ran.returncode == 0
    said = " ".join(ran.stdout.split())
    assert "This is the only command that touches the network." in said
    assert "A builder session runs it only when its step says to." in said
    assert "Keep no copy." in said
    # Since the correction after step E5 the help gives no daily limit, and
    # says what a second fetch on one day does.
    assert "24 hours" not in said and "once a day" not in said
    assert (
        "A later fetch on the same day writes a count file of its own, and never writes over one."
    ) in said


def test_the_counts_module_is_the_one_the_command_counts_with() -> None:
    assert fetch.counts is counts and counts.BUCKET == "month" == formats.BUCKETS[0]
