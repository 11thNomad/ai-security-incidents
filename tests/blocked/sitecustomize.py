"""Block the network in a process that the tests start.

Python imports a module named `sitecustomize` by itself when it starts, if
one is on its path. The tests put this folder on the path of every process
they start, so the process is blocked before it runs any other code. The
command line of the process stays the one a person would type.

`tests/netblock.py` holds the block and says how it works.

Written by an AI builder session (Claude) in step E3.
"""

import sys
from pathlib import Path

_TESTS = str(Path(__file__).resolve().parent.parent)

sys.path.insert(0, _TESTS)
try:
    import netblock
finally:
    sys.path.remove(_TESTS)

netblock.install()
