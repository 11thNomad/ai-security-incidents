"""Block the network for the whole test run.

`SPEC.md` asks two things of the tests: that they run with the network
blocked, and that a test run which opens a connection fails (CK-48). pytest
reads this file before it reads any test, so the block is on before any test
module is imported.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest

import netblock

netblock.install()


@pytest.fixture(autouse=True)
def no_test_uses_the_network() -> Iterator[None]:
    """Fail a test that tried to use the network, even if its code hid the error."""
    before = len(netblock.ATTEMPTS)
    yield
    attempts = netblock.ATTEMPTS[before:]
    assert not attempts, f"this test tried to use the network: {', '.join(attempts)}"
