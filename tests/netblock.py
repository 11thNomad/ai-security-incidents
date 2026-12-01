"""Block the network for a test run.

`SPEC.md`, "Fetching and counts", says the tests run with the network blocked.
This module is the block. It replaces the calls through which Python's
standard library opens a connection or looks a host name up. Each replacement
notes the attempt and raises `NetworkBlocked`.

Two things make a blocked attempt fail a test, and not only stop it:

- `NetworkBlocked` is not an `OSError`. Code that treats a network error as
  "the server did not answer" does not catch it.
- The attempt is noted. `tests/conftest.py` looks at the notes after each
  test, so a test fails even when its code swallowed the error.

A process that the tests start is blocked too. `tests/blocked/` holds a
`sitecustomize.py`, which Python imports by itself when it starts. The tests
put that folder on the path of every process they start.

The block is put on when `socket` is imported, and not before, so that a
process which never imports `socket` never loads it. A test relies on that to
show that the package's modules, other than the fetch command, load no module
that opens connections.

The block only refuses. It offers no stand-in for the network. The tests of
the fetch command hand their stand-in to the command as a Python argument.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

import importlib.abc
import importlib.machinery
import importlib.util
import os
import sys
from types import ModuleType

# Every attempt this process made, by the name of the call.
ATTEMPTS: list[str] = []

# A process the tests start is told, in this variable, where to note its attempts.
ATTEMPTS_FILE = "FLEETRECORD_TESTS_NETWORK_ATTEMPTS"

# The calls that open a connection, send to an address, or look a name up.
SOCKET_METHODS = ("connect", "connect_ex", "sendto")
SOCKET_FUNCTIONS = (
    "create_connection",
    "getaddrinfo",
    "gethostbyname",
    "gethostbyname_ex",
    "gethostbyaddr",
)


class NetworkBlocked(RuntimeError):
    """Something tried to use the network during a test run."""


def _refusing(name: str):
    def refuse(*args: object, **kwargs: object) -> None:
        ATTEMPTS.append(name)
        noted = os.environ.get(ATTEMPTS_FILE)
        if noted:
            with open(noted, "a", encoding="utf-8") as file:
                file.write(name + "\n")
        raise NetworkBlocked(f"the tests block the network, and something called {name}")

    refuse.blocks_the_network = True
    return refuse


def _block(module: ModuleType) -> None:
    """Replace the calls of the `socket` module that reach the network."""
    for name in SOCKET_METHODS:
        setattr(module.socket, name, _refusing(f"socket.socket.{name}"))
    for name in SOCKET_FUNCTIONS:
        setattr(module, name, _refusing(f"socket.{name}"))


class _BlockingLoader(importlib.abc.Loader):
    """Load `socket` as usual, then block it before anything can use it."""

    def __init__(self, inner: importlib.abc.Loader) -> None:
        self.inner = inner

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType | None:
        return self.inner.create_module(spec)

    def exec_module(self, module: ModuleType) -> None:
        self.inner.exec_module(module)
        _block(module)


class _BlockOnImport(importlib.abc.MetaPathFinder):
    """Find `socket` the usual way, and hand it to the blocking loader."""

    def find_spec(
        self, name: str, path: object = None, target: object = None
    ) -> importlib.machinery.ModuleSpec | None:
        if name != "socket":
            return None
        # Step aside first, so that the usual finders are asked and not this one.
        sys.meta_path.remove(self)
        spec = importlib.util.find_spec(name)
        if spec is None or spec.loader is None:
            raise NetworkBlocked("the tests could not find `socket` to block it")
        spec.loader = _BlockingLoader(spec.loader)
        return spec


def install() -> None:
    """Block the network in this process. Calling it twice changes nothing."""
    if any(isinstance(finder, _BlockOnImport) for finder in sys.meta_path):
        return
    loaded = sys.modules.get("socket")
    if loaded is None:
        sys.meta_path.insert(0, _BlockOnImport())
    elif not is_blocked(loaded):
        _block(loaded)


def is_blocked(module: ModuleType | None = None) -> bool:
    """Whether every call the block covers is replaced in `socket`.

    A `socket` module that is not loaded yet is blocked when the block waits
    for its import.
    """
    module = module if module is not None else sys.modules.get("socket")
    if module is None:
        return any(isinstance(finder, _BlockOnImport) for finder in sys.meta_path)
    methods = [getattr(module.socket, name, None) for name in SOCKET_METHODS]
    functions = [getattr(module, name, None) for name in SOCKET_FUNCTIONS]
    return all(getattr(call, "blocks_the_network", False) for call in methods + functions)
