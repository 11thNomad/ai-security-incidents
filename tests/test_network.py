"""Check that the tests run with the network blocked.

`SPEC.md`, "Fetching and counts": the tests run with the network blocked.
CK-48 refuses a test run that opens a connection. These tests show that the
block is on, that a blocked attempt fails the test that made it, and that a
process the tests start is blocked as well.

The same check has a part the validator can make: it refuses a module of the
package, other than the fetch command, that imports a module that opens
connections. The second half of this file tests that part.

No test here reaches the network. Each attempt it makes on purpose is stopped
by the block before any name is looked up. The one host named is invented and
ends in `.example`.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

import shutil
import socket
import urllib.request
from pathlib import Path

import pytest

import netblock
import support
from fleetrecord import imports
from fleetrecord.validator import validate
from support import GOOD, REPO_ROOT, V4, refused, run_blocked, write

HOST = "register.example"


def blocked_attempts(call) -> list[str]:
    """Make one attempt on purpose. Give what the block noted, and clear the note.

    The note is cleared so that the test which made the attempt on purpose is
    not failed for it afterwards.
    """
    before = len(netblock.ATTEMPTS)
    with pytest.raises(netblock.NetworkBlocked):
        call()
    made = netblock.ATTEMPTS[before:]
    del netblock.ATTEMPTS[before:]
    return made


def test_the_block_is_on_in_the_test_run() -> None:
    assert netblock.is_blocked()
    assert netblock.is_blocked(socket)


@pytest.mark.parametrize(
    ("name", "call"),
    [
        ("socket.create_connection", lambda: socket.create_connection((HOST, 443))),
        ("socket.getaddrinfo", lambda: socket.getaddrinfo(HOST, 443)),
        ("socket.gethostbyname", lambda: socket.gethostbyname(HOST)),
        ("socket.gethostbyname_ex", lambda: socket.gethostbyname_ex(HOST)),
        ("socket.gethostbyaddr", lambda: socket.gethostbyaddr(HOST)),
        ("socket.socket.connect", lambda: socket.socket().connect((HOST, 443))),
        ("socket.socket.connect_ex", lambda: socket.socket().connect_ex((HOST, 443))),
        ("socket.socket.sendto", lambda: socket.socket().sendto(b"", (HOST, 443))),
    ],
)
def test_each_way_out_is_refused_and_noted(name: str, call) -> None:
    assert blocked_attempts(call) == [name]


def test_the_block_is_not_a_network_error_so_no_code_takes_it_for_a_silent_server() -> None:
    # Code that reads "no answer" from an `OSError` must not swallow the block.
    assert not issubclass(netblock.NetworkBlocked, OSError)


def test_the_standard_librarys_own_opener_cannot_get_out() -> None:
    made = blocked_attempts(lambda: urllib.request.urlopen(f"https://{HOST}/", timeout=1))
    assert made and all(name.startswith("socket.") for name in made)


def test_putting_the_block_on_twice_changes_nothing() -> None:
    before = socket.create_connection
    netblock.install()
    assert socket.create_connection is before


# A test that opens a connection fails. Each of these runs pytest in its own
# process, on a folder that holds one invented test.

HIDES_THE_ERROR = '''\
import socket


def test_that_hides_what_it_did():
    try:
        socket.create_connection(("register.example", 443), timeout=1)
    except BaseException:
        pass
'''

USES_NO_NETWORK = '''\
def test_that_uses_no_network():
    assert 1 + 1 == 2
'''


def run_one_test(folder: Path, text: str) -> tuple[int, str, list[str]]:
    shutil.copy(REPO_ROOT / "tests" / "conftest.py", folder / "conftest.py")
    (folder / "test_invented.py").write_text(text, encoding="utf-8")
    ran, attempts = run_blocked("-m", "pytest", "-q", "-p", "no:cacheprovider", cwd=folder)
    return ran.returncode, ran.stdout, attempts


def test_a_test_that_opens_a_connection_fails_even_when_it_hides_the_error(
    tmp_path: Path,
) -> None:
    code, printed, attempts = run_one_test(tmp_path, HIDES_THE_ERROR)
    assert code == 1, printed
    assert "this test tried to use the network: socket.create_connection" in printed
    assert attempts == ["socket.create_connection"]


def test_a_test_that_uses_no_network_passes_under_the_same_block(tmp_path: Path) -> None:
    code, printed, attempts = run_one_test(tmp_path, USES_NO_NETWORK)
    assert code == 0, printed
    assert attempts == []


# A process that the tests start


def test_a_started_process_is_blocked_too() -> None:
    ran, attempts = run_blocked(
        "-c", f"import socket; socket.create_connection(({HOST!r}, 443), timeout=1)"
    )
    assert ran.returncode != 0
    assert "NetworkBlocked" in ran.stderr
    assert attempts == ["socket.create_connection"]


def test_a_started_process_is_blocked_before_it_runs_any_other_code() -> None:
    ran, attempts = run_blocked(
        "-c", "import socket, netblock; print(netblock.is_blocked(socket))"
    )
    assert (ran.returncode, ran.stdout.strip(), attempts) == (0, "True", [])


def test_a_started_process_that_never_imports_socket_never_loads_it() -> None:
    ran, attempts = run_blocked(
        "-c", "import sys, netblock; print('socket' in sys.modules, netblock.is_blocked())"
    )
    assert (ran.returncode, ran.stdout.strip(), attempts) == (0, "False True", [])


def test_the_command_helper_fails_a_test_whose_process_used_the_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ran, _ = run_blocked("-c", "pass")
    monkeypatch.setattr(support, "run_blocked", lambda *args, **kwargs: (ran, ["socket.connect"]))
    with pytest.raises(AssertionError, match="the command tried to use the network"):
        support.run_command("validate")


# CK-48: only the fetch command imports a module that opens connections.
#
# Each test writes invented modules into a temporary root and runs the
# validator on it. The modules are read as text and are never run.

FETCH = "fleetrecord/fetch.py"
OTHER = "fleetrecord/other.py"
MESSAGE = "imports `{}`, a module that opens network connections: only the fetch command may"


def refusals_for(root: Path, source: str, name: str = OTHER) -> list[tuple[str, str]]:
    write(root, name, source)
    result = validate(root)
    assert {refusal.check for refusal in result.refusals} <= {"CK-48"}
    assert {refusal.file for refusal in result.refusals} <= {name}
    return [(refusal.field, refusal.message) for refusal in result.refusals]


@pytest.mark.parametrize(
    ("source", "named"),
    [
        ("import socket\n", "socket"),
        ("import socket as plain\n", "socket"),
        ("import os, socket\n", "socket"),
        ("from socket import create_connection\n", "socket"),
        ("import ssl\n", "ssl"),
        ("import urllib.request\n", "urllib.request"),
        ("from urllib import request\n", "urllib.request"),
        ("from urllib import parse, request\n", "urllib.request"),
        ("from urllib.request import urlopen\n", "urllib.request"),
        ("import urllib.robotparser\n", "urllib.robotparser"),
        ("from urllib.robotparser import RobotFileParser\n", "urllib.robotparser"),
        ("import http.client\n", "http.client"),
        ("from http import client\n", "http.client"),
        ("from http.client import HTTPSConnection\n", "http.client"),
        ("import http.server\n", "http.server"),
        ("import xmlrpc.client\n", "xmlrpc.client"),
        ("from xmlrpc import client\n", "xmlrpc"),
        ("import asyncio\n", "asyncio"),
        ("import asyncio.streams\n", "asyncio.streams"),
        ("import ftplib\n", "ftplib"),
        ("import smtplib\n", "smtplib"),
        ("import webbrowser\n", "webbrowser"),
        ("import _socket\n", "_socket"),
        ("import requests\n", "requests"),
        ("import httpx\n", "httpx"),
        ("import urllib3.util\n", "urllib3.util"),
        ('__import__("socket")\n', "socket"),
        ('import importlib\nimportlib.import_module("ssl")\n', "ssl"),
        ('from importlib import import_module\nimport_module("http.client")\n', "http.client"),
    ],
)
def test_a_module_that_imports_a_module_that_opens_connections_is_refused(
    tmp_path: Path, source: str, named: str
) -> None:
    line = len(source.splitlines())
    assert refusals_for(tmp_path, source) == [(f"line {line}", MESSAGE.format(named))]


def test_an_import_inside_a_function_or_under_a_condition_is_found_too(tmp_path: Path) -> None:
    source = (
        '"""An invented module."""\n'
        "\n"
        "def reach():\n"
        "    import socket\n"
        "    return socket\n"
        "\n"
        "if True:\n"
        "    try:\n"
        "        from urllib import request\n"
        "    except ImportError:\n"
        "        request = None\n"
    )
    assert refusals_for(tmp_path, source) == [
        ("line 4", MESSAGE.format("socket")),
        ("line 9", MESSAGE.format("urllib.request")),
    ]


@pytest.mark.parametrize(
    "source",
    [
        "import urllib.parse\n",
        "from urllib.parse import urlsplit\n",
        "from urllib import parse\n",
        "import urllib\n",
        "import http\n",
        "from http import HTTPStatus\n",
        "import csv, json, hashlib, ipaddress, tomllib\n",
        "import socketlike\n",
        "import sockets\n",
        "from . import socket\n",
        "from .socket import create_connection\n",
        "from .. import ssl\n",
        '"""This text says: import socket."""\n# import socket\nNAME = "import socket"\n',
        'NAMES = ("socket", "ssl", "urllib.request")\n',
        "import importlib\nimportlib.import_module(NAME)\n",
        "",
    ],
)
def test_a_module_that_imports_no_such_module_is_not_refused(tmp_path: Path, source: str) -> None:
    assert refusals_for(tmp_path, source) == []


def test_the_fetch_command_alone_may_import_them(tmp_path: Path) -> None:
    source = "import urllib.request\nimport urllib.robotparser\nimport ssl\n"
    assert refusals_for(tmp_path, source, FETCH) == []
    assert validate(tmp_path).files == 1
    # A module of the same name in an inner folder is not the fetch command.
    inner = "fleetrecord/inner/fetch.py"
    assert refusals_for(tmp_path, source, inner) == [
        ("line 1", MESSAGE.format("urllib.request")),
        ("line 2", MESSAGE.format("urllib.robotparser")),
        ("line 3", MESSAGE.format("ssl")),
    ]


@pytest.mark.parametrize(
    "content",
    [
        b"def broken(:\n",
        b"import socket\n  indented = 1\n",
        "caf\u00e9 = 1\n".encode("latin-1"),
        b"NAME = 1\x00\n",
    ],
)
def test_a_module_that_cannot_be_read_as_python_is_refused(tmp_path: Path, content: bytes) -> None:
    path = tmp_path / "fleetrecord" / "other.py"
    path.parent.mkdir()
    path.write_bytes(content)
    result = validate(tmp_path)
    assert [(r.check, r.file, r.field, r.message) for r in result.refusals] == [
        ("CK-48", OTHER, "-", "cannot be read as Python, so its imports cannot be checked")
    ]


def test_only_the_packages_own_folder_is_read_for_modules(tmp_path: Path) -> None:
    for name in ("tests/test_invented.py", "other/fleetrecord/x.py", "module.py", "data/x.py"):
        write(tmp_path, name, "import socket\n")
    result = validate(tmp_path)
    # The file under `data/` is refused as a file that is not TOML, and not for its import.
    assert refused(result) == {("CK-27", "data/x.py", "-")}
    write(tmp_path, "fleetrecord/notes.txt", "import socket\n")
    assert refused(validate(tmp_path)) == {("CK-27", "data/x.py", "-")}


def test_the_modules_count_as_files_checked_unless_one_folder_is_named(tmp_path: Path) -> None:
    write(tmp_path, OTHER, "import socket\n")
    write(tmp_path, FETCH, "import socket\n")
    write(tmp_path, "data/loose.toml", f'text = "seen from {V4}"\n')
    everything = validate(tmp_path)
    assert everything.files == 3
    assert {r.check for r in everything.refusals} == {"CK-07", "CK-27", "CK-48"}
    data = validate(tmp_path, "data")
    assert data.files == 1
    assert {r.check for r in data.refusals} == {"CK-07", "CK-27"}
    assert validate(tmp_path, "pages").files == 0


def test_the_good_fixture_holds_no_module_and_the_planted_example_adds_one() -> None:
    assert not (GOOD / "fleetrecord").exists()
    planted = REPO_ROOT / "tests" / "planted" / "CK-48-module-imports-network"
    assert [path.name for path in (planted / "fleetrecord").iterdir()] == ["tally.py"]
    (refusal,) = validate(planted).refusals
    assert refusal.line() == "CK-48 fleetrecord/tally.py line 3: " + MESSAGE.format("urllib.request")


def test_every_listed_name_is_covered_with_what_is_inside_it() -> None:
    assert len(set(imports.NETWORK_MODULES)) == len(imports.NETWORK_MODULES)
    for name in imports.NETWORK_MODULES:
        assert imports.opens_connections(name)
        assert imports.opens_connections(name + ".inner")
        assert not imports.opens_connections(name + "x")
    # The three modules the spec names for the fetch command, and what they rest on.
    for name in ("urllib.request", "urllib.robotparser", "socket", "ssl", "http.client"):
        assert name in imports.NETWORK_MODULES
    # These open no connection: one takes an address apart, one reads a table.
    for name in ("urllib", "urllib.parse", "urllib.error", "http", "csv", "json"):
        assert not imports.opens_connections(name)


# CK-48, on the package itself

PACKAGE = REPO_ROOT / "fleetrecord"
MODULES = sorted(path.relative_to(REPO_ROOT).as_posix() for path in PACKAGE.rglob("*.py"))


def test_the_packages_own_modules_pass_the_check() -> None:
    assert len(MODULES) >= 14
    result = validate(REPO_ROOT)
    assert [refusal.line() for refusal in result.refusals if refusal.check == "CK-48"] == []


@pytest.mark.parametrize("module", [name for name in MODULES if name != imports.FETCH_MODULE])
def test_no_module_but_the_fetch_command_imports_a_module_that_opens_connections(
    module: str,
) -> None:
    source = (REPO_ROOT / module).read_text(encoding="utf-8")
    assert imports.network_imports(source) == [], module


def test_the_fetch_command_is_the_one_module_that_does() -> None:
    assert imports.FETCH_MODULE in MODULES
    source = (REPO_ROOT / imports.FETCH_MODULE).read_text(encoding="utf-8")
    found = {name for _, name in imports.network_imports(source)}
    # The three modules the spec names for the command, and one for its errors.
    assert found == {"urllib.request", "urllib.robotparser", "http.client"}
    # The command line loads that module only inside the function that runs it.
    cli_source = (REPO_ROOT / "fleetrecord" / "cli.py").read_text(encoding="utf-8")
    assert cli_source.count("from fleetrecord import fetch") == 1
    assert "\n    from fleetrecord import fetch\n" in cli_source


LOADS_EVERY_MODULE_BUT_THE_FETCH_COMMAND = """
import importlib, pkgutil, sys
import fleetrecord
from fleetrecord.imports import opens_connections

names = [
    module.name
    for module in pkgutil.walk_packages(fleetrecord.__path__, "fleetrecord.")
    if module.name != "fleetrecord.fetch"
]
for name in names:
    importlib.import_module(name)
print(len(names))
print(",".join(sorted(name for name in sys.modules if opens_connections(name))))
print("fleetrecord.fetch" in sys.modules)
"""


def test_loading_every_other_module_loads_no_module_that_opens_connections() -> None:
    # The check above reads each module's own imports. This one also sees what
    # those imports bring in with them, and an import of the fetch command by
    # another module.
    ran, attempts = run_blocked("-c", LOADS_EVERY_MODULE_BUT_THE_FETCH_COMMAND)
    assert ran.returncode == 0, ran.stderr
    loaded, opening, fetch_loaded = ran.stdout.splitlines()
    assert int(loaded) == len(MODULES) - (imports.FETCH_MODULE in MODULES) - 1
    assert opening == ""
    assert fetch_loaded == "False"
    assert attempts == []
