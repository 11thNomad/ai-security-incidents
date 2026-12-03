"""Check a built site: `python -m fleetrecord sitecheck <folder>`.

`SPEC.md`, "The site", lists the site checks. Step E6 built the nine that it
marks "E6": S-01, S-02, S-04, S-07, S-08, S-09, S-10, S-11 and S-12. Each
reads the pages a build wrote, beside the files under the root that the pages
were made from. A refusal is one line, like the validator's: the check's ID,
the file, the place in it, and a message.

A refusal never repeats an address that it refuses. It names the page, the
element and the attribute.

S-04 refuses anything that loads from another host, or posts to one, "without
the owner's recorded decision". The owner has recorded no such decision: open
question 7 is still open. So this check allows none. The spec's paragraph
before the checks says the pages set no cookie, so S-04 also refuses the one
way a static page can set one without a script, a `meta` element with
`http-equiv="set-cookie"`.

Where the spec leaves a check's reach open, the check takes a reading, and
each is listed in the report of step E6:

- S-01 refuses a page of the list that the build did not write, and a link,
  an image or a style sheet that names a file of the site that is not there.
- S-07 reads "a style that hides it" as any rule, in a page or in the style
  sheet, that hides text from sight: `display: none`, `visibility: hidden`
  or `collapse`, `opacity: 0`, `font-size: 0`, a negative `text-indent`, a
  `clip` or `clip-path`, a transparent colour, or a `scale(0)`. It reads "a
  comment that holds prose" as a comment that holds any word.
- S-10 reads "a table of the same numbers" as the image and the table giving
  the same numbers, and the table giving the count file's.
- S-12 refuses a column of the comparison's table that is not one of its
  series, because the page sets the series side by side and computes
  nothing from them.

Since the design step of 2026-12-01 a chart is drawn as four images: wide
and small, light and dark. A page chooses among them with a `picture` and its
`source` elements. No check is new, and no check refuses anything new. Each
reads the new parts as it read the old:

- S-01 reads the file a `source` names, as it reads an `img`'s.
- S-09 holds each of the four images to the register's name, credit,
  address and date, and holds a page that shows any of them to the credit.
- S-10 holds each of a chart's four images to the table on its page.
- S-11 already read every SVG file the build writes, the tab icon too.

Written by an AI builder session (Claude) in step E6. An AI builder session
(Claude) let the checks read the four images in the design step of
2026-12-01.
"""

from __future__ import annotations

import json
import posixpath
import re
import xml.etree.ElementTree as ElementTree
from collections.abc import Iterator
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

from fleetrecord import build, sitedata
from fleetrecord.checks import Refusal
from fleetrecord.validator import validate

# The site checks of step E6, in the order of their IDs.
SITE_CHECKS = (
    ("S-01", "every-page-present"),
    ("S-02", "standing-lines"),
    ("S-04", "nothing-from-elsewhere"),
    ("S-07", "no-hidden-text"),
    ("S-08", "preview-marked"),
    ("S-09", "credit-shown"),
    ("S-10", "chart-has-table"),
    ("S-11", "chart-is-still"),
    ("S-12", "disagreement-shown"),
)

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


# Reading a page


@dataclass(eq=False)
class Node:
    """One element of a page. Two nodes are the same only if they are one."""

    tag: str
    attributes: dict[str, str | None]
    children: list[Node | str] = field(default_factory=list)

    def walk(self) -> Iterator[Node]:
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self) -> str:
        """The element's text, with every run of white space made one space."""
        parts: list[str] = []

        def gather(node: Node) -> None:
            for child in node.children:
                if isinstance(child, Node):
                    gather(child)
                else:
                    parts.append(child)

        gather(self)
        return " ".join("".join(parts).split())

    def find(self, tag: str) -> list[Node]:
        return [node for node in self.walk() if node.tag == tag]

    def classes(self) -> list[str]:
        return (self.attributes.get("class") or "").split()


class _Builder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {})
        self.open = [self.root]
        self.comments: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag, {name.lower(): value for name, value in attrs})
        self.open[-1].children.append(node)
        if tag not in VOID:
            self.open.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.open[-1].children.append(Node(tag, {name.lower(): value for name, value in attrs}))

    def handle_endtag(self, tag: str) -> None:
        for place in range(len(self.open) - 1, 0, -1):
            if self.open[place].tag == tag:
                del self.open[place:]
                return

    def handle_data(self, data: str) -> None:
        self.open[-1].children.append(data)

    def handle_comment(self, data: str) -> None:
        self.comments.append(data)


@dataclass
class Page:
    path: str
    root: Node
    comments: list[str]

    def text(self) -> str:
        return self.root.text()


def read_page(path: str, text: str) -> Page:
    builder = _Builder()
    builder.feed(text)
    builder.close()
    return Page(path, builder.root, builder.comments)


def _plain(text: str) -> str:
    return " ".join(text.split())


def outside(address: str) -> bool:
    """Whether an address names another host, or has a scheme of its own."""
    address = address.strip()
    return address.startswith("//") or bool(re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", address))


def resolve(page: str, address: str) -> str | None:
    """The file of the site that a relative address on a page names, or
    `None` for an address outside the site or a link within the page."""
    address = address.strip()
    if not address or outside(address) or address.startswith("#"):
        return None
    address = address.split("#", 1)[0].split("?", 1)[0]
    if address.startswith("/"):
        target = posixpath.normpath(address.lstrip("/") or ".")
    else:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(page), address))
    if address.endswith("/") or target == ".":
        target = posixpath.join("" if target == "." else target, "index.html")
    return target


# The site and the files it was made from


@dataclass
class Built:
    """A built site, read: each page, each image and the other files."""

    folder: Path
    files: dict[str, bytes]
    pages: dict[str, Page]

    @property
    def preview(self) -> bool:
        return any(
            meta.attributes.get("name") == "build" and meta.attributes.get("content") == "preview"
            for page in self.pages.values()
            for meta in page.root.find("meta")
        )


def read_built(folder: Path) -> Built:
    files = {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }
    pages = {
        name: read_page(name, data.decode("utf-8", errors="replace"))
        for name, data in files.items()
        if name.endswith(".html")
    }
    return Built(folder, files, pages)


def expected_pages(site: sitedata.Site) -> list[str]:
    """Every page of the list that step E6 builds, for the files of a root."""
    pages = [build.HOME, build.CHARTS, build.COMPARE, build.REGISTERS, build.DATA, build.DOWNLOAD]
    pages += [build.ABOUT, build.REPORT, build.UPDATES]
    pages += [build.chart_page(one.key) for one in site.charts]
    return sorted(pages)


# S-01


LOADING = {
    "a": ("href",),
    "link": ("href",),
    "img": ("src",),
    # Since the design step of 2026-12-01, an image may be chosen from the
    # sources of a `picture`. A source names its image's file as an `img`
    # does, in `srcset`, with nothing more.
    "source": ("srcset",),
}


def every_page_present(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    for name in expected_pages(site):
        if name not in built.files:
            yield Refusal(name, "S-01", "-", "the build did not write this page")
    for name, page in built.pages.items():
        for node in page.root.walk():
            for attribute in LOADING.get(node.tag, ()):
                value = node.attributes.get(attribute) or ""
                if attribute == "srcset":
                    value = value.strip().split(" ")[0]
                target = resolve(name, value)
                if target is not None and target not in built.files:
                    yield Refusal(
                        name,
                        "S-01",
                        f"{node.tag} {attribute}",
                        f"names `{target}`, which the build did not write",
                    )


# S-02


def _listed(keys: list[str]) -> str:
    """Keys written for a message: `a`, or `a`, `b` and `c`."""
    shown = [f"`{key}`" for key in keys]
    return shown[0] if len(shown) == 1 else ", ".join(shown[:-1]) + " and " + shown[-1]


def _links_to(page: Page, target: str) -> list[Node]:
    return [
        node
        for node in page.root.find("a")
        if resolve(page.path, node.attributes.get("href") or "") == target
    ]


def standing_lines(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    for name, page in built.pages.items():
        about_links = {node.text() for node in _links_to(page, build.ABOUT)}
        lacking = [
            key
            for key in sitedata.STANDING
            if key not in site.notices or _plain(site.notices[key]) not in about_links
        ]
        if lacking:
            without = [key for key in lacking if key not in site.notices]
            reason = f": {sitedata.NOTICES} gives no text for {_listed(without)}" if without else ""
            what = (
                f"the standing line {_listed(lacking)}, a link to the about page"
                if len(lacking) == 1
                else f"the standing lines {_listed(lacking)}, each a link to the about page"
            )
            yield Refusal(name, "S-02", "-", f"lacks {what}{reason}")
        if _plain(build.last_changed_words(site)) not in page.text():
            yield Refusal(name, "S-02", "-", "lacks the date the record last changed")
        if not _links_to(page, build.REPORT):
            yield Refusal(name, "S-02", "-", "lacks the link to the page on how to report or correct")


# S-04

# The elements and attributes through which a page loads something, or posts.
LOADS = {
    "img": ("src", "srcset"),
    "link": ("href",),
    "iframe": ("src",),
    "frame": ("src",),
    "embed": ("src",),
    "object": ("data",),
    "source": ("src", "srcset"),
    "video": ("src", "poster"),
    "audio": ("src",),
    "track": ("src",),
    "input": ("src", "formaction"),
    "button": ("formaction",),
    "form": ("action",),
    "image": ("href", "xlink:href"),
    "use": ("href", "xlink:href"),
    "script": ("src",),
}

_CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]*)", re.IGNORECASE)
_CSS_IMPORT = re.compile(r"@import\s+(?:url\(\s*)?['\"]?([^'\")\s;]*)", re.IGNORECASE)


def _css_outside(css: str) -> bool:
    found = _CSS_URL.findall(css) + _CSS_IMPORT.findall(css)
    return any(outside(address) for address in found)


def _style_sheets(built: Built) -> dict[str, str]:
    return {
        name: data.decode("utf-8", errors="replace")
        for name, data in built.files.items()
        if name.endswith(".css")
    }


def nothing_from_elsewhere(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    for name, page in built.pages.items():
        for node in page.root.walk():
            if node.tag == "script":
                yield Refusal(name, "S-04", "script", "holds a script element")
            for attribute, value in node.attributes.items():
                if attribute.startswith("on"):
                    yield Refusal(name, "S-04", f"{node.tag} {attribute}", "holds an inline event handler")
                elif attribute == "href" and (value or "").strip().lower().startswith("javascript:"):
                    yield Refusal(name, "S-04", f"{node.tag} href", "holds a script in a link")
                elif attribute == "ping":
                    yield Refusal(name, "S-04", f"{node.tag} ping", "posts to another address when the link is followed")
            for attribute in LOADS.get(node.tag, ()):
                value = node.attributes.get(attribute) or ""
                addresses = [part.strip().split(" ")[0] for part in value.split(",")] if "srcset" in attribute else [value]
                if any(outside(address) for address in addresses if address.strip()):
                    yield Refusal(
                        name,
                        "S-04",
                        f"{node.tag} {attribute}",
                        "loads from, or posts to, another host, and the owner has recorded no "
                        "decision that allows it",
                    )
            if node.tag == "style" and _css_outside(node.text()):
                yield Refusal(name, "S-04", "style", "its style loads from another host")
            if _css_outside(node.attributes.get("style") or ""):
                yield Refusal(name, "S-04", f"{node.tag} style", "its style loads from another host")
            if (
                node.tag == "meta"
                and (node.attributes.get("http-equiv") or "").strip().lower() == "set-cookie"
            ):
                yield Refusal(name, "S-04", "meta http-equiv", "sets a cookie")
    for name, css in _style_sheets(built).items():
        if _css_outside(css):
            yield Refusal(name, "S-04", "-", "loads from another host")


# S-07

_HIDING = (
    re.compile(r"display\s*:\s*none", re.IGNORECASE),
    re.compile(r"visibility\s*:\s*(hidden|collapse)", re.IGNORECASE),
    re.compile(r"opacity\s*:\s*0*(\.0+)?\s*(;|$|\}|!)", re.IGNORECASE),
    re.compile(r"font-size\s*:\s*0+(\.0+)?\s*(px|em|rem|pt|%)?\s*(;|$|\}|!)", re.IGNORECASE),
    re.compile(r"text-indent\s*:\s*-", re.IGNORECASE),
    re.compile(r"(^|[;{\s])clip(-path)?\s*:", re.IGNORECASE),
    re.compile(r"(^|[;{\s])color\s*:\s*transparent", re.IGNORECASE),
    re.compile(r"scale\(\s*0+(\.0+)?\s*[,)]", re.IGNORECASE),
)


def _hides(css: str) -> bool:
    return any(rule.search(css) for rule in _HIDING)


def no_hidden_text(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    for name, page in built.pages.items():
        for node in page.root.walk():
            if "hidden" in node.attributes:
                yield Refusal(name, "S-07", f"{node.tag} hidden", "hides an element from a reader")
            if node.tag == "template":
                yield Refusal(name, "S-07", "template", "holds text that is never shown")
            if node.tag == "input" and (node.attributes.get("type") or "").lower() == "hidden":
                yield Refusal(name, "S-07", "input type", "holds a value that is never shown")
            if _hides(node.attributes.get("style") or ""):
                yield Refusal(name, "S-07", f"{node.tag} style", "has a style that hides it")
            if node.tag == "style" and _hides(node.text()):
                yield Refusal(name, "S-07", "style", "has a style rule that hides text")
        for comment in page.comments:
            if re.search(r"[A-Za-z]{2,}", comment):
                yield Refusal(name, "S-07", "comment", "holds a comment with words in it")
    for name, css in _style_sheets(built).items():
        if _hides(css):
            yield Refusal(name, "S-07", "-", "has a style rule that hides text")


# S-08


def preview_marked(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    if not built.preview:
        return
    banner = site.notices.get(sitedata.PREVIEW)
    for name, page in built.pages.items():
        if banner is None:
            yield Refusal(
                name,
                "S-08",
                "-",
                f"is a page of a preview build, and carries no preview banner: "
                f"{sitedata.NOTICES} gives no text for `{sitedata.PREVIEW}`",
            )
            continue
        shown = [
            node
            for node in page.root.walk()
            if "banner" in node.classes() and node.text() == _plain(banner)
        ]
        if not shown:
            yield Refusal(name, "S-08", "-", "is a page of a preview build, and lacks the preview banner")


# S-09


def _svg_text(data: bytes) -> str | None:
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError:
        return None
    words = [
        "".join(node.itertext())
        for node in root.iter()
        if isinstance(node.tag, str) and node.tag.rsplit("}", 1)[-1] == "text"
    ]
    return _plain(" ".join(words))


def _images(site: sitedata.Site) -> dict[str, str]:
    """Every image the build draws of a register's counts, by its path, with
    the register's key. Since the design step of 2026-12-01 a chart has four
    images, wide and small, light and dark, and the checks hold each."""
    images: dict[str, str] = {}
    for one in site.charts:
        images.update(dict.fromkeys(build.chart_images(one.key).paths(), one.register.key))
    for one in site.comparisons:
        for item in one.items:
            images.update(dict.fromkeys(build.compare_images(one.key, item.register.key).paths(), item.register.key))
    return images


def _shown_registers(built: Built, site: sitedata.Site) -> dict[str, set[str]]:
    """Each page that shows counts, and the registers whose counts it shows."""
    shown: dict[str, set[str]] = {}
    images = _images(site)
    for one in site.charts:
        shown.setdefault(build.chart_page(one.key), set()).add(one.register.key)
    for one in site.comparisons:
        shown.setdefault(build.COMPARE, set()).update(item.register.key for item in one.items)
    for name, page in built.pages.items():
        for node in page.root.walk():
            if node.tag == "img":
                value = node.attributes.get("src") or ""
            elif node.tag == "source":
                value = (node.attributes.get("srcset") or "").strip().split(" ")[0]
            else:
                continue
            target = resolve(name, value)
            if target in images:
                shown.setdefault(name, set()).add(images[target])
    return shown


def credit_shown(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    by_key = {register.key: register for register in site.registers}
    for name, registers in sorted(_shown_registers(built, site).items()):
        page = built.pages.get(name)
        if page is None:
            continue
        text = page.text()
        links = {(node.attributes.get("href") or "").strip() for node in page.root.find("a")}
        for key in sorted(registers):
            register, counts = by_key[key], site.latest(key)
            lacking = []
            if _plain(register.name) not in text:
                lacking.append("its name")
            if _plain(register.credit) not in text:
                lacking.append("its credit")
            if register.url not in links:
                lacking.append("its link")
            if counts is None or counts.fetched not in text:
                lacking.append("the date of its data")
            if lacking:
                yield Refusal(
                    name,
                    "S-09",
                    "-",
                    f"shows counts of the register `{key}` without " + ", ".join(lacking),
                )
    images = _images(site)
    for name, key in sorted(images.items()):
        if name not in built.files:
            continue
        text = _svg_text(built.files[name])
        if text is None:
            continue
        register, counts = by_key[key], site.latest(key)
        lacking = [
            words
            for words, present in (
                ("its name", _plain(register.name) in text),
                ("its credit", _plain(register.credit) in text),
                ("its address", register.url in text),
                ("the date of its data", counts is not None and counts.fetched in text),
            )
            if not present
        ]
        if lacking:
            yield Refusal(
                name, "S-09", "-", f"shows counts of the register `{key}` without " + ", ".join(lacking)
            )
    yield from _download_credited(built, site)


def _download_credited(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    if build.DOWNLOAD not in built.files:
        return
    try:
        record = json.loads(built.files[build.DOWNLOAD].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        yield Refusal(build.DOWNLOAD, "S-09", "-", "cannot be read as JSON, so its credit cannot be checked")
        return
    by_key = {register.key: register for register in site.registers}
    listed = record.get("registers") if isinstance(record, dict) else None
    for place, entry in enumerate(listed if isinstance(listed, list) else []):
        if not isinstance(entry, dict) or not entry.get("count_files"):
            continue
        register = by_key.get(entry.get("key"))
        field_name = f"registers[{place + 1}]"
        if register is None:
            yield Refusal(build.DOWNLOAD, "S-09", field_name, "holds counts of a register that has no file")
            continue
        lacking = [
            words
            for words, key in (("its name", "name"), ("its credit", "credit"), ("its link", "url"))
            if not register.content.get(key) or entry.get(key) != register.content.get(key)
        ]
        files = entry["count_files"]
        if not isinstance(files, list) or any(
            not isinstance(one, dict) or not one.get("fetched") for one in files
        ):
            lacking.append("the date of its data")
        if lacking:
            yield Refusal(
                build.DOWNLOAD,
                "S-09",
                field_name,
                f"holds counts of the register `{register.key}` without " + ", ".join(lacking),
            )


# S-10


def _cells(row: Node) -> list[str]:
    return [node.text() for node in row.children if isinstance(node, Node) and node.tag in ("th", "td")]


def _table_rows(table: Node) -> tuple[list[str], list[list[str]]]:
    """A table's heading cells, from the first row of its head, and the cells
    of each row of its body."""
    heading: list[str] = []
    rows: list[list[str]] = []
    for part in table.children:
        if not isinstance(part, Node):
            continue
        if part.tag == "thead":
            head_rows = part.find("tr")
            heading = _cells(head_rows[0]) if head_rows else []
        elif part.tag == "tbody":
            rows += [_cells(row) for row in part.find("tr")]
        elif part.tag == "tr":
            rows.append(_cells(part))
    return heading, rows


def _tables(page: Page, wanted: str) -> list[Node]:
    return [node for node in page.root.find("table") if wanted in node.classes()]


def _marks(data: bytes) -> list[tuple[str, str, str]] | None:
    """Each mark of an image: its period, its series and its count."""
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError:
        return None
    return sorted(
        (node.get("data-period"), node.get("data-series") or "", node.get("data-count") or "")
        for node in root.iter()
        if node.get("data-period") is not None
    )


def chart_has_table(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    for one in site.charts:
        name = build.chart_page(one.key)
        page = built.pages.get(name)
        if page is None:
            continue
        tables = _tables(page, "counts")
        if not tables:
            yield Refusal(name, "S-10", "-", "shows a chart with no table of its numbers")
            continue
        heading, rows = _table_rows(tables[0])
        labels = [one.register.series(key)["label"] for key in one.series]
        wanted_heading = [build.MONTH, *(_plain(label) for label in labels), build.CHARTED]
        if heading != wanted_heading:
            yield Refusal(
                name,
                "S-10",
                "table",
                "its heading is not a month, one column for each series of the chart, and "
                "whether the month is charted",
            )
            continue
        periods = one.counts.periods(one.series[0])
        wanted_rows = [
            [
                period,
                *(str(one.counts.count(key, period)) for key in one.series),
                build.CHARTED_YES if period <= one.counts.complete_through else _plain(build.CHARTED_NO),
            ]
            for period in periods
        ]
        if [row[:1] for row in rows] != [row[:1] for row in wanted_rows]:
            yield Refusal(name, "S-10", "table", "its months are not the count file's")
        else:
            for place, (row, wanted) in enumerate(zip(rows, wanted_rows)):
                if row != wanted:
                    yield Refusal(
                        name,
                        "S-10",
                        f"table row {place + 1}",
                        "is not the count file's: its counts, or whether the month is charted, differ",
                    )
        charted = sorted(
            (period, key, str(one.counts.count(key, period)))
            for key in one.series
            for period in one.counts.complete(key)
        )
        # Each of the chart's images, wide and small, light and dark, must
        # show the same numbers as the table.
        for path in build.chart_images(one.key).paths():
            image = built.files.get(path)
            marks = _marks(image) if image is not None else None
            if marks is None:
                continue
            if marks != charted:
                yield Refusal(
                    path,
                    "S-10",
                    "-",
                    "does not show the same numbers as the table on its page: it gives other "
                    "counts, or charts a month that was still open",
                )


# S-11

ANIMATION = {"animate", "animateMotion", "animateTransform", "animateColor", "set", "discard"}
_CSS_MOTION = re.compile(r"@keyframes|(^|[;{\s])(animation|transition)(-[a-z-]+)?\s*:", re.IGNORECASE)


def chart_is_still(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    for name, data in built.files.items():
        if not name.endswith(".svg"):
            continue
        text = data.decode("utf-8", errors="replace")
        if re.search(r"<!(DOCTYPE|ENTITY)", text, re.IGNORECASE):
            yield Refusal(name, "S-11", "-", "declares a document type or an entity, which can name another file")
            continue
        try:
            root = ElementTree.fromstring(data)
        except ElementTree.ParseError:
            yield Refusal(name, "S-11", "-", "cannot be read as XML, so it cannot be checked")
            continue
        for node in root.iter():
            if not isinstance(node.tag, str):
                continue
            tag = node.tag.rsplit("}", 1)[-1]
            if tag == "script":
                yield Refusal(name, "S-11", "script", "holds a script")
            if tag in ANIMATION:
                yield Refusal(name, "S-11", tag, "holds an animation")
            if tag == "a":
                yield Refusal(name, "S-11", "a", "holds a link")
            if tag == "style" and (_CSS_MOTION.search(node.text or "") or "@import" in (node.text or "").lower()):
                yield Refusal(name, "S-11", "style", "its style holds an animation or names another file")
            for attribute, value in node.attrib.items():
                local = attribute.rsplit("}", 1)[-1]
                if local.startswith("on"):
                    yield Refusal(name, "S-11", f"{tag} {local}", "holds an event handler")
                elif local in ("href", "src") and not value.strip().startswith("#"):
                    yield Refusal(name, "S-11", f"{tag} {local}", "refers to something outside the file")
                elif re.search(r"url\(\s*['\"]?(?!#)", value, re.IGNORECASE):
                    yield Refusal(name, "S-11", f"{tag} {local}", "refers to something outside the file")
                elif local == "style" and _CSS_MOTION.search(value):
                    yield Refusal(name, "S-11", f"{tag} style", "its style holds an animation")


# S-12


def disagreement_shown(built: Built, site: sitedata.Site) -> Iterator[Refusal]:
    page = built.pages.get(build.COMPARE)
    if page is None:
        return
    for one in site.comparisons:
        section = next(
            (node for node in page.root.find("section") if node.attributes.get("id") == one.key),
            None,
        )
        if section is None:
            yield Refusal(build.COMPARE, "S-12", one.key, "does not show the comparison")
            continue
        periods = one.periods()
        tables = [node for node in section.find("table") if "comparison" in node.classes()]
        if not tables:
            if periods:
                yield Refusal(build.COMPARE, "S-12", one.key, "shows the comparison with no table of its counts")
            continue
        heading, rows = _table_rows(tables[0])
        columns = [
            _plain(build.column(item.register.name, item.register.series(item.series)["label"]))
            for item in one.items
        ]
        for item, words in zip(one.items, columns):
            if words not in heading:
                yield Refusal(
                    build.COMPARE,
                    "S-12",
                    one.key,
                    f"shows the comparison without its series `{item.series}` of the register "
                    f"`{item.register.key}`",
                )
        wanted_heading = [build.MONTH, *columns, build.DIFFER_HEADING]
        if any(words not in wanted_heading for words in heading):
            yield Refusal(
                build.COMPARE,
                "S-12",
                one.key,
                "its table holds a column that is not one of the comparison's series",
            )
        if heading != wanted_heading:
            continue
        if [row[:1] for row in rows] != [[period] for period in periods]:
            yield Refusal(
                build.COMPARE,
                "S-12",
                one.key,
                "its rows are not the months complete in every count file compared",
            )
            continue
        for row, period in zip(rows, periods):
            counts = [str(item.counts.count(item.series, period)) for item in one.items]
            if row[1:-1] != counts:
                yield Refusal(
                    build.COMPARE,
                    "S-12",
                    f"{one.key} {period}",
                    "does not give each register's own count",
                )
            elif one.differ(period) and row[-1] != build.DIFFER:
                yield Refusal(
                    build.COMPARE,
                    "S-12",
                    f"{one.key} {period}",
                    f"the counts differ, and the row does not say \"{build.DIFFER}\"",
                )


CHECKS = {
    "S-01": every_page_present,
    "S-02": standing_lines,
    "S-04": nothing_from_elsewhere,
    "S-07": no_hidden_text,
    "S-08": preview_marked,
    "S-09": credit_shown,
    "S-10": chart_has_table,
    "S-11": chart_is_still,
    "S-12": disagreement_shown,
}


@dataclass
class Outcome:
    lines: list[str]
    code: int
    refusals: list[Refusal] = field(default_factory=list)


def check_site(folder: Path, root: Path) -> list[Refusal]:
    """Every refusal of the site checks for a built folder, beside the files
    of the root it was built from."""
    site = sitedata.load(root)
    built = read_built(folder)
    return sorted({refusal for check, _ in SITE_CHECKS for refusal in CHECKS[check](built, site)})


def sitecheck(folder: Path, root: Path) -> Outcome:
    """Run every site check of step E6 on a built folder."""
    if not folder.is_dir():
        return Outcome(["sitecheck: no such folder"], 2)
    result = validate(root, modules=False)
    if not result.passed:
        return Outcome(
            [refusal.line() for refusal in result.refusals]
            + ["sitecheck: the files under the root do not pass `validate`, so the site cannot be checked against them"],
            1,
        )
    refusals = check_site(folder, root)
    lines = [refusal.line() for refusal in refusals]
    lines.append(
        f"sitecheck: {len(SITE_CHECKS)} site checks, {len(refusals)} "
        f"{'refusal' if len(refusals) == 1 else 'refusals'}"
    )
    return Outcome(lines, 0 if not refusals else 1, refusals)
