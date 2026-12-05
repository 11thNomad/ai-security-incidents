"""What the tests of the validator share.

Every address and every credential-shaped string here is invented and is put
together at run time, so that this file holds none.

Written by an AI builder session (Claude) in step E2. Step E3 added the block
on the network for the processes that the tests start. Step T3 added the
invented events and the wave, and leaves them out of the smaller copies.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import netblock
from fleetrecord.validator import Result, validate

REPO_ROOT = Path(__file__).resolve().parent.parent

# The folder whose `sitecustomize.py` blocks the network in a started process.
BLOCKED = REPO_ROOT / "tests" / "blocked"

# Invented addresses from the blocks reserved for documentation.
V4 = ".".join(["192", "0", "2", "17"])
V6 = ":".join(["2001", "db8", "", "5"])

# An invented value for a named secret: no space, and too short for the run rule.
FAKE_VALUE = "-".join(["FAKE", "not", "real"])
NAMED_SECRET = "token" + "=" + FAKE_VALUE

ADDRESS = "https" + "://" + "register.example/data/incidents.csv"


# The small invented record that passes every check built so far.
GOOD = REPO_ROOT / "tests" / "fixtures" / "good"
RECORD = "data/record.toml"
INCIDENTS = "data/registers/example-incidents.toml"
OBSERVATORY = "data/registers/example-observatory.toml"
LOG = "data/fetches.toml"
INCIDENT_COUNTS = "data/counts/example-incidents/2031-05-02.toml"
OBSERVATORY_COUNTS = "data/counts/example-observatory/2031-05-03.toml"

# What step E6 added to the good fixture: a third register, which asked to be
# left out; two charts and a comparison, which draw on the first two
# registers; and the invented page texts that the build reads.
WATCH = "data/registers/example-watch.toml"
LINE_CHART = "data/charts/example-incidents-by-month.toml"
BARS_CHART = "data/charts/example-observatory-by-month.toml"
COMPARISON = "data/comparisons/incidents-tied-to-ai-agents.toml"
NOTICES = "pages/notices.toml"
STEP_E6_FILES = (WATCH, "data/charts", "data/comparisons", "pages")

# What step E7 added to the good fixture: the list of updates, with the
# invented update that the spec gives, and the email's fixed words. Step E7
# also gave the about page every section CK-21 asks for, and the contribution
# policy a section `contact`.
UPDATES = "data/updates.toml"
EMAIL = "pages/email.toml"
ABOUT = "pages/about.toml"
STEP_E7_FILES = (UPDATES,)

# What step T3 added to the good fixture: ten invented events and one
# invented wave. Two of the events have a source of role `register`, one from
# each register used for data.
EVENTS = "data/events"
WAVES = "data/waves"
STEP_T3_FILES = (EVENTS, WAVES)


def copy_good(folder: Path) -> Path:
    """A fresh copy of the good fixture, to break one thing in."""
    root = folder / "copy"
    shutil.copytree(GOOD, root)
    return root


def copy_counts(folder: Path) -> Path:
    """A fresh copy of the good fixture as steps E2 to E5 left it: the record
    file, the two registers used for data, their count files and the fetch
    log, and nothing else.

    It is for the tests of the count files and the fetch log. The files that
    step E6 added are left out. The charts and the comparison draw on the two
    registers, so a fault in a register would be refused in them too, and the
    tests here name the refusals of the count files and the log alone.
    `tests/test_charts.py` looks at what a fault in a register does to the
    charts and to the comparison.

    The list of updates, which step E7 added, names a chart. So it is left
    out with the charts.

    The events and the wave, which step T3 added, are left out too. Two of
    the events have a source of role `register`, so a register that is no
    longer used for data would be refused in them. `tests/test_timeline.py`
    looks at what a fault in a register does to the events.
    """
    root = copy_good(folder)
    for name in STEP_E6_FILES + STEP_E7_FILES + STEP_T3_FILES:
        path = root / name
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
    return root


def copy_registers(folder: Path) -> Path:
    """A fresh copy of the record file and the two registers used for data,
    and nothing else.

    It is for the tests of a register's file by itself. The count files and
    the fetch log are left out, so that a fault in a register gives the one
    refusal that its own check gives. So are the files that steps E6, E7 and
    T3 added.
    `tests/test_counts.py` looks at what a fault in a register does to the
    count files and to the log.
    """
    root = copy_counts(folder)
    shutil.rmtree(root / "data" / "counts")
    (root / LOG).unlink()
    return root


def change(root: Path, name: str, old: str, new: str) -> None:
    """Replace one piece of a file's text. The piece must be there exactly once."""
    path = root / name
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"{old!r} is in {name} {text.count(old)} times, not once"
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def write(root: Path, name: str, text: str) -> Path:
    """Write one file under a root, making its folders."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def refused(result: Result) -> set[tuple[str, str, str]]:
    """Each refusal as (check, file, field), without its message."""
    return {(refusal.check, refusal.file, refusal.field) for refusal in result.refusals}


def checks_refusing(root: Path) -> set[str]:
    """The IDs of the checks that refuse anything under a root."""
    return {refusal.check for refusal in validate(root).refusals}


def run_blocked(
    *args: str, cwd: Path = REPO_ROOT
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    """Run Python in its own process, with the network blocked there.

    The second value lists each attempt the process made to use the network.
    The package is found through the repository, whatever folder the process
    is run in.
    """
    with tempfile.TemporaryDirectory() as folder:
        noted = Path(folder) / "attempts.txt"
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join([str(BLOCKED), str(REPO_ROOT)]),
            **{netblock.ATTEMPTS_FILE: str(noted)},
        )
        ran = subprocess.run(
            [sys.executable, *args],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        attempts = noted.read_text(encoding="utf-8").splitlines() if noted.exists() else []
    return ran, attempts


def run_command(*args: str, cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    """Run `python -m fleetrecord` as a person would, in its own process.

    The network is blocked in that process, and the test fails here if the
    process tried to use it.
    """
    ran, attempts = run_blocked("-m", "fleetrecord", *args, cwd=cwd)
    assert not attempts, f"the command tried to use the network: {', '.join(attempts)}"
    return ran


def line_span(text: str, number: int) -> tuple[int, int]:
    """Where one line of the fetch log starts and ends in the log's text."""
    start = text.index(f"[[fetch]]\nn = {number}\n")
    end = text.find("[[fetch]]", start + 1)
    return start, len(text) if end == -1 else end


def change_line(root: Path, number: int, old: str, new: str) -> None:
    """Replace one piece of one line of the fetch log. The piece must be in
    that line exactly once."""
    path = root / LOG
    text = path.read_text(encoding="utf-8")
    start, end = line_span(text, number)
    line = text[start:end]
    assert line.count(old) == 1, f"{old!r} is in line {number} {line.count(old)} times, not once"
    path.write_text(text[:start] + line.replace(old, new) + text[end:], encoding="utf-8", newline="\n")


def rehash(root: Path, name: str) -> None:
    """Record a count file's present content hash in its line of the fetch log.

    A test that changes a count file on purpose uses this, so that the one
    refusal left is the one under test and not the changed hash. The hash is
    worked out by the tests of the spec, and not by the package.
    """
    import tomllib

    from test_spec import content_hash

    counts = tomllib.loads((root / name).read_text(encoding="utf-8"))
    path = root / LOG
    text = path.read_text(encoding="utf-8")
    opening = 'counts_sha256 = "'
    start = text.index(opening, text.index(f'counts_file = "{name.removeprefix("data/")}"'))
    start += len(opening)
    path.write_text(
        text[:start] + content_hash(counts) + text[start + 64 :], encoding="utf-8", newline="\n"
    )
