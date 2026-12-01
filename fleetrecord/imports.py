"""Find where a module of the package imports a module that opens network
connections.

`SPEC.md` lets one part of the project touch the network: the fetch command.
CK-48 refuses any other module of the package that imports a module that
opens connections. This file reads a module's text and lists such imports. It
never runs the module.

What it finds is a shape. It finds an `import` statement, wherever it stands
in the module, and a call of `__import__` or `import_module` that names the
module in plain text. It cannot find a name put together at run time, and it
does not follow what an imported module imports in its turn. A test covers
that second gap: it loads every module but the fetch command in a process of
its own and looks at what was loaded.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

import ast

# The one module of the package that may import a module from the list below.
FETCH_MODULE = "fleetrecord/fetch.py"

# Modules that open network connections, or that exist to do so. A name here
# also covers every module inside it, so `http.client` covers nothing more and
# `xmlrpc` covers `xmlrpc.client`.
#
# The first group is in Python's standard library. The second holds packages
# that are often installed. This package installs none of them, and the names
# are here so that adding one does not go unseen.
NETWORK_MODULES = (
    "_socket",
    "_ssl",
    "asyncio",
    "ftplib",
    "http.client",
    "http.server",
    "imaplib",
    "nntplib",
    "poplib",
    "smtplib",
    "socket",
    "socketserver",
    "ssl",
    "telnetlib",
    "urllib.request",
    "urllib.robotparser",
    "webbrowser",
    "xmlrpc",
    "aiohttp",
    "httpx",
    "requests",
    "urllib3",
    "websockets",
)


def opens_connections(name: str) -> bool:
    """Whether a module's dotted name is on the list, or inside a module that is."""
    return any(name == listed or name.startswith(listed + ".") for listed in NETWORK_MODULES)


def _named_in_call(node: ast.Call) -> str | None:
    """The module a call imports, when the call is `__import__("name")` or
    `import_module("name")` with the name in plain text."""
    function = node.func
    called = function.id if isinstance(function, ast.Name) else getattr(function, "attr", None)
    if called not in ("__import__", "import_module") or not node.args:
        return None
    first = node.args[0]
    return first.value if isinstance(first, ast.Constant) and isinstance(first.value, str) else None


def network_imports(source: str) -> list[tuple[int, str]]:
    """Each import of a module that opens connections: its line and the name.

    Raises `SyntaxError` when the text is not Python, and `ValueError` when it
    holds a null character.
    """
    found = set()
    for node in ast.walk(ast.parse(source)):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level:
            # `from urllib import request` imports `urllib.request`. An import
            # that starts with a dot is of the package's own modules.
            module = node.module or ""
            names = [module]
            if not opens_connections(module):
                names = [f"{module}.{alias.name}" for alias in node.names]
        elif isinstance(node, ast.Call):
            named = _named_in_call(node)
            names = [named] if named else []
        for name in names:
            if opens_connections(name):
                found.add((node.lineno, name))
    return sorted(found)
