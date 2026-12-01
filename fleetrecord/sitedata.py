"""Read what the build and the site check need from `data/` and `pages/`.

The build turns these files into pages, and the site check holds the pages
to them. Both read them here, so that both read them the same way.

Nothing here opens a connection or reads a clock. Everything is read from
the files under one root, and every list is put in a fixed order. The files
are read as they stand after the validator has passed them: the build and
the site check run the validator first.

`SPEC.md` leaves four things open that this module needs. Each is listed in
the report of step E6, and each takes the narrowest reading:

- A count file's periods are the ones it lists. A period it does not list is
  not in it, and is not read as 0.
- The comparison table's rows are the periods that every count file compared
  lists and marks complete.
- "The latest chart" on the home page is the chart whose count file was
  fetched last, by the time the fetch log gives. Among charts fetched at the
  same time, it is the first by key.
- "The date the record last changed" is the date of the latest line of the
  change log. With no change log, or one with no line, there is no such date.

A fixed page text is a `title` and a list of `sections`, each with an `id`, a
`heading` and `paragraphs`. `pages/notices.toml` is read the same way: each
standing line is the section whose `id` is the line's key, and its text is
the section's paragraphs, joined by a space.

Written by an AI builder session (Claude) in step E6. Step E7 added the
email's fixed words, the lines of the list of updates, and the section of the
contribution policy that gives the contact.
"""

from __future__ import annotations

import datetime
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from fleetrecord import formats

# The fixed page texts the pages of step E6 read, each by the page it serves.
NOTICES = "pages/notices.toml"
ABOUT = "pages/about.toml"
CONTRIBUTION = "pages/contribution-policy.toml"
UPDATES = "pages/updates.toml"
CHANGE_LOG = "data/changelog.toml"
UPDATES_LIST = "data/updates.toml"
# The email's fixed words. Step E7 added it. The email command reads it, and
# no page does.
EMAIL = "pages/email.toml"

# The section of the contribution policy that gives the contact the owner
# chooses. "Fixed page texts" asks the page for "the route for sending it,
# with the `contact` the owner chooses". Step E7 reads `contact` as the `id`
# of that section, so the build can name it when it is not there.
CONTACT = "contact"

# The standing lines every page carries, and the banner of a preview build.
STANDING = ("not_real_time", "not_security_advice", "no_attribution", "ai_help")
PREVIEW = "preview"

# The section of the about page that says what the study is. The home page
# shows it.
THE_STUDY = "the-study"


@dataclass(frozen=True)
class Register:
    key: str
    content: dict

    @property
    def name(self) -> str:
        return self.content["name"]

    @property
    def url(self) -> str:
        return self.content["url"]

    @property
    def credit(self) -> str:
        return self.content.get("credit", "")

    @property
    def note(self) -> str | None:
        """The line in the study's own words that every page naming the
        register shows beside its name. The correction after step E6 added it."""
        return self.content.get("note")

    def series(self, key: str) -> dict:
        """The register's own description of one of its series."""
        return next(one for one in self.content.get("series", []) if one["key"] == key)


@dataclass(frozen=True)
class Counts:
    """One count file: its path under `data/`, its content, and the time of
    the fetch that wrote it, from the fetch log."""

    path: str
    content: dict
    at: datetime.datetime | None

    @property
    def fetched(self) -> str:
        return self.content["fetched"].isoformat()

    @property
    def complete_through(self) -> str:
        return self.content["complete_through"]

    def periods(self, series: str) -> list[str]:
        """Every period the file lists for a series, in order."""
        return sorted(self.content["series"].get(series, {}))

    def complete(self, series: str) -> list[str]:
        """The periods that had ended when the data was fetched."""
        return [period for period in self.periods(series) if period <= self.complete_through]

    def count(self, series: str, period: str) -> int:
        return self.content["series"][series][period]


@dataclass(frozen=True)
class Chart:
    key: str
    content: dict
    register: Register
    counts: Counts

    @property
    def title(self) -> str:
        return self.content["title"]

    @property
    def form(self) -> str:
        return self.content["form"]

    @property
    def series(self) -> list[str]:
        return list(self.content["series"])

    @property
    def note(self) -> str | None:
        return self.content.get("note")


@dataclass(frozen=True)
class Compared:
    """One series of a comparison: the register, the series, and the
    register's latest count file."""

    register: Register
    series: str
    counts: Counts


@dataclass(frozen=True)
class Comparison:
    key: str
    content: dict
    items: list[Compared]

    @property
    def title(self) -> str:
        return self.content["title"]

    @property
    def note(self) -> str:
        return self.content["note"]

    def periods(self) -> list[str]:
        """The periods that every count file compared lists and marks complete."""
        sets = [set(item.counts.complete(item.series)) for item in self.items]
        return sorted(set.intersection(*sets)) if sets else []

    def differ(self, period: str) -> bool:
        """Whether the counts of a period are not all equal."""
        return len({item.counts.count(item.series, period) for item in self.items}) > 1


@dataclass(frozen=True)
class PageText:
    path: str
    title: str
    sections: list[dict]

    def section(self, wanted: str) -> dict | None:
        return next((one for one in self.sections if one.get("id") == wanted), None)


@dataclass
class Site:
    """Everything the pages are made from."""

    record: dict
    registers: list[Register]
    counts: dict[str, list[Counts]]
    charts: list[Chart]
    comparisons: list[Comparison]
    pages: dict[str, PageText | None]
    last_changed: datetime.date | None
    last_update: datetime.date | None
    notices: dict[str, str] = field(default_factory=dict)
    # Each line of `data/updates.toml`, in the order of the file. Step E7 added it.
    updates: list[dict] = field(default_factory=list)

    def chart(self, key: str) -> Chart | None:
        return next((one for one in self.charts if one.key == key), None)

    def update(self, number: int) -> dict | None:
        """The update whose `n` is a number, if there is one."""
        return next((one for one in self.updates if one.get("n") == number), None)

    @property
    def name(self) -> str:
        return self.record["name"]

    @property
    def site_url(self) -> str | None:
        """The site's address, which the record file gives as `site_url`.
        Step E8 added it. The email gives each page's full address under it.
        The pages keep their relative links, and do not read it."""
        return self.record.get("site_url")

    def register(self, key: str) -> Register:
        return next(one for one in self.registers if one.key == key)

    def latest(self, key: str) -> Counts | None:
        """A register's latest count file: the one whose name has the latest
        date, and among those of one day the highest number."""
        files = self.counts.get(key, [])
        return files[-1] if files else None

    def latest_chart(self) -> Chart | None:
        """The chart whose count file was fetched last. Among charts fetched
        at the same time, the first by key."""
        if not self.charts:
            return None
        return max(self.charts, key=lambda chart: _moment_of(chart.counts))


def _moment_of(counts: Counts) -> datetime.datetime:
    """When a count file was fetched: the time its line of the fetch log
    gives, or the start of the day of the fetch when no line gives one. CK-47
    refuses a count file that no line names, so the build always has one."""
    if counts.at is not None:
        return counts.at
    day = counts.content["fetched"]
    return datetime.datetime(day.year, day.month, day.day, tzinfo=datetime.timezone.utc)


def _read(path: Path) -> dict | None:
    if not path.is_file():
        return None
    return tomllib.loads(path.read_bytes().decode("utf-8"))


def _toml_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted((path for path in folder.glob("*.toml") if path.is_file()), key=lambda p: p.name)


def _page(root: Path, name: str) -> PageText | None:
    content = _read(root / name)
    if content is None:
        return None
    return PageText(name, content.get("title", ""), list(content.get("sections", [])))


def _notices(page: PageText | None) -> dict[str, str]:
    """Each standing line that `pages/notices.toml` gives with a text."""
    found: dict[str, str] = {}
    for section in page.sections if page else []:
        key, paragraphs = section.get("id"), section.get("paragraphs", [])
        text = " ".join(part.strip() for part in paragraphs if isinstance(part, str)).strip()
        if isinstance(key, str) and text and key not in found:
            found[key] = text
    return found


def _dates(content: dict | None, table: str) -> list[datetime.date]:
    lines = content.get(table, []) if content else []
    return [
        line["date"]
        for line in lines
        if isinstance(line, dict) and type(line.get("date")) is datetime.date
    ]


def load(root: Path) -> Site:
    """Read every file the pages are made from, under one root."""
    data = root / "data"
    record = _read(root / formats.RECORD_PATH) or {}
    registers = [
        Register(path.stem, _read(path)) for path in _toml_files(data / "registers")
    ]
    log = _read(root / formats.FETCH_LOG_PATH) or {}
    at_of = {
        line["counts_file"]: line.get("at")
        for line in log.get("fetch", [])
        if isinstance(line, dict) and isinstance(line.get("counts_file"), str)
    }
    counts: dict[str, list[Counts]] = {}
    for register in registers:
        folder = data / "counts" / register.key
        named = [path for path in _toml_files(folder) if formats.counts_order(path.name)]
        named.sort(key=lambda path: formats.counts_order(path.name))
        counts[register.key] = [
            Counts(
                f"counts/{register.key}/{path.name}",
                _read(path),
                at_of.get(f"counts/{register.key}/{path.name}"),
            )
            for path in named
        ]
    by_key = {register.key: register for register in registers}

    def latest(key: str) -> Counts | None:
        files = counts.get(key, [])
        return files[-1] if files else None

    charts = []
    for path in _toml_files(data / "charts"):
        content = _read(path)
        register = by_key.get(content.get("register"))
        latest_counts = latest(register.key) if register else None
        if register is None or latest_counts is None:
            raise ValueError(f"the chart {path.stem} draws on a register with no count file")
        charts.append(Chart(path.stem, content, register, latest_counts))

    comparisons = []
    for path in _toml_files(data / "comparisons"):
        content = _read(path)
        items = []
        for item in content.get("series", []):
            register = by_key.get(item.get("register"))
            latest_counts = latest(register.key) if register else None
            if register is None or latest_counts is None:
                raise ValueError(
                    f"the comparison {path.stem} draws on a register with no count file"
                )
            items.append(Compared(register, item["series"], latest_counts))
        comparisons.append(Comparison(path.stem, content, items))

    pages = {name: _page(root, name) for name in (NOTICES, ABOUT, CONTRIBUTION, UPDATES, EMAIL)}
    changed = _dates(_read(root / CHANGE_LOG), "change")
    update_list = _read(root / UPDATES_LIST) or {}
    updated = _dates(update_list, "update")
    return Site(
        record=record,
        registers=registers,
        counts=counts,
        charts=charts,
        comparisons=comparisons,
        pages=pages,
        last_changed=max(changed) if changed else None,
        last_update=max(updated) if updated else None,
        notices=_notices(pages[NOTICES]),
        updates=[line for line in update_list.get("update", []) if isinstance(line, dict)],
    )
