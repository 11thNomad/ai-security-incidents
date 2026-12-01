"""Build the static site from `data/` and `pages/`: `python -m fleetrecord build`.

`SPEC.md`, "The site", lists the pages. Step E6 builds the pages that a site
without entries needs: the home page, the charts, each chart, the page where
the registers disagree, the registers, the data download, the about page,
the page on how to report or correct, and the updates page. Step E13 builds
the pages of the entries.

The build reads nothing but `data/` and `pages/`, opens no connection and
reads no clock. It writes the same bytes from the same files.

The pages are written here, from Python, with the standard library and no
template package, as `SPEC.md`, "Stack", says since the correction after
step E6. Every text from a file is escaped on its way into a page: `el`
escapes any plain string it is given, and only what `el` itself returns
passes as markup. There is no `templates/` folder. Until that correction the
spec said the pages are rendered with Jinja, which was never installed.

Every link and every image is written relative to the page, and names a file
such as `charts/index.html`, so that the site reads the same from a folder on
disk as from a host.

Since the correction after step E6, a register's file may give a `note`: a
line in the study's own words. Every page that names the register shows the
note beside the register's name. Those pages are the home page, when its
latest chart draws on the register; the page of charts; each chart's page;
the page where the registers disagree; the registers page; and, for a
register used for data, the data page. The data download carries the note as
a field of the register's file. A chart's image does not carry it. A page that
names no register with a note is written as it was before.

A preview build, `--preview`, puts the banner from `pages/notices.toml` at the
top of every page, and marks every page as a preview in its head, so that the
site check can hold each page to the banner. A release build runs the
validator with `--release` first. A preview build runs the validator too, so
that a page is never made from files the validator refuses.

Where a page needs a fixed page text that does not exist, such as a standing
line from `pages/notices.toml`, the build writes the page with a line in its
place that names the missing text, and the build exits 1. Step E7 drafted the
page texts. A text the owner has not yet chosen is still named as missing.
The contact was one until 2026-12-01.

Since step E7, beside every chart and every table of counts, the credit
says that the counts stay under the register's own licence and not the
study's. The data page says that the study's own words are under CC BY 4.0.
The owner decided both on 2026-11-25, under open question 2. The page on how
to report or correct names the section `contact` of the contribution policy
as missing until the owner chooses the contact. The email command draws the
same chart image as the build, through `chart_picture`.

Since the quiet launch of 2026-11-29, the line `COUNTED`, "Counted by month
by this study from the register's data.", stands after the register's credit
beside every chart and every table of counts, in each image and in the email.
The sentence on the date of the data says what each count is in the spec's
own terms, so that the two sentences agree. Since 2026-12-01 the data page
carries the line too, after the licence of each register used for data.

Written by an AI builder session (Claude) in step E6. An AI builder session
(Claude) added the register's note in the correction after step E6, the
licence sentences and the contact in step E7, and the line `COUNTED` for the
quiet launch and, on 2026-12-01, on the data page.
"""

from __future__ import annotations

import datetime
import html
import json
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from fleetrecord import chart, detect, sitedata
from fleetrecord.validator import validate

# How each kind of page is named in the build, and how the site check finds it.
HOME = "index.html"
CHARTS = "charts/index.html"
COMPARE = "compare/index.html"
REGISTERS = "registers/index.html"
DATA = "data/index.html"
DOWNLOAD = "data/record.json"
ABOUT = "about/index.html"
REPORT = "report/index.html"
UPDATES = "updates/index.html"
STYLE = "style.css"

# The pages every page links to, in the order the links stand.
NAVIGATION = (
    ("Home", HOME),
    ("Charts", CHARTS),
    ("Where the registers disagree", COMPARE),
    ("Registers", REGISTERS),
    ("Data", DATA),
    ("About", ABOUT),
    ("How to report or correct", REPORT),
    ("Updates", UPDATES),
)

# The words the build writes into the tables. The site check reads them.
MONTH = "Month"
CHARTED = "Charted"
CHARTED_YES = "yes"
CHARTED_NO = "no: the month was still open when the data was fetched"
DIFFER_HEADING = "Where the counts differ"
DIFFER = "the registers differ"
REPORT_LINK = "How to report or correct"


def chart_page(key: str) -> str:
    return f"charts/{key}/index.html"


def chart_image(key: str) -> str:
    return f"charts/{key}/chart.svg"


def compare_image(comparison: str, register: str) -> str:
    return f"compare/{comparison}/{register}.svg"


# The licence of the study's own words. The owner decided open question 2 on
# 2026-11-25: "CC BY 4.0 for the study's own words. Each chart and table says
# its counts stay under their register's licence." The address is the deed
# that `SPEC.md` cites under that question, opened there on 2026-11-14.
STUDY_LICENCE = "CC BY 4.0"
STUDY_LICENCE_NAME = "Creative Commons Attribution 4.0"
STUDY_LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"

# The words beside every chart and every table of counts, before the name of
# the register's licence.
COUNTS_LICENCE = "These counts stay under the register's own licence, not the study's: "

# The line that stands after the register's credit, beside every chart and
# every table of counts, in each image and in the email. Owner's decision of
# 2026-11-29, for the quiet launch. `chart` holds it, so that the images carry
# the same words.
COUNTED = chart.COUNTED


def counts_licence_words(register: sitedata.Register) -> str:
    """The sentence on the counts' licence, as plain text, for the email."""
    content = register.content
    address = content["licence_url"]
    shown = content["licence"] if address == "none" else f"{content['licence']}, at {address}"
    return f"{COUNTS_LICENCE}{shown}."


def fetched_words(counts: sitedata.Counts) -> str:
    """The words on the date of a register's data, as every credit gives them.

    Until the quiet launch of 2026-11-29 they began "Each count is the
    register's own count for that month". Beside `COUNTED`, that could read as
    if the register had made the count. The study counts the items the
    register lists, so the words now say so, in the spec's own terms for a
    count."""
    return (
        f"Each count is the number of items the register lists for that month, as the register stood on "
        f"{counts.fetched}, the day the data was fetched. The last complete month is "
        f"{counts.complete_through}."
    )


def chart_picture(one: sitedata.Chart) -> chart.Image:
    """What a chart's image shows. The build and the email draw the same one."""
    label = one.register.series(one.series[0])["label"] if len(one.series) == 1 else "Count by month"
    return chart.Image(
        title=one.title,
        form=one.form,
        axis=label,
        register_name=one.register.name,
        register_url=one.register.url,
        credit=one.register.credit,
        fetched=one.counts.fetched,
        complete_through=one.counts.complete_through,
        periods=one.counts.complete(one.series[0]),
        series=[
            chart.Series(key, one.register.series(key)["label"], one.counts.content["series"][key])
            for key in one.series
        ],
    )


def last_changed_words(site: sitedata.Site) -> str:
    """The words every page carries for the date the record last changed."""
    if site.last_changed is None:
        return "Last changed: no line in the change log yet."
    return f"Last changed: {site.last_changed.isoformat()}."


def column(name: str, label: str) -> str:
    """The heading of a register's column on the page where the registers disagree."""
    return f"{name}: {label}"


class Markup(str):
    """Text that is already markup, and is not escaped again."""


def el(tag: str, attributes: dict[str, str] | None = None, *children: object) -> Markup:
    """One element. A plain string among its children is escaped. A list is
    taken item by item, and `None` is left out."""
    shown = "".join(
        f' {name}="{html.escape(str(value), quote=True)}"'
        for name, value in (attributes or {}).items()
        if value is not None
    )
    if tag in ("meta", "link", "img", "br"):
        return Markup(f"<{tag}{shown}>")
    return Markup(f"<{tag}{shown}>{_inner(children)}</{tag}>")


def _inner(children: tuple | list) -> str:
    parts = []
    for child in children:
        if child is None:
            continue
        if isinstance(child, (list, tuple)):
            parts.append(_inner(child))
        elif isinstance(child, Markup):
            parts.append(child)
        else:
            parts.append(html.escape(str(child), quote=True))
    return "".join(parts)


def lines(*children: object) -> Markup:
    """Elements one to a line, so that a page reads in a diff."""
    return Markup("\n".join(_inner([child]) for child in children if child is not None))


def paragraph(text: str) -> Markup:
    """A paragraph of a fixed page text. Its only markup is a link, written
    `[words](address)`. CK-11 reads a link the same way, through `detect.LINK`."""
    parts: list[object] = []
    end = 0
    for found in detect.LINK.finditer(text):
        parts.append(text[end : found.start()])
        parts.append(el("a", {"href": found.group(2)}, found.group(1)))
        end = found.end()
    parts.append(text[end:])
    return el("p", None, *parts)


# The sections a page needs from its fixed page text, beyond what the
# validator holds the text to. "Fixed page texts" asks the contribution
# policy for the route for sending a correction, "with the `contact` the owner
# chooses". Step E7 reads `contact` as that section's `id`. Until the owner
# chooses the contact, the page names it as missing, and the build exits 1.
NEEDED_SECTIONS = {sitedata.CONTRIBUTION: (sitedata.CONTACT,)}


@dataclass
class Rendered:
    """What one build writes: each file's text by its path, and each fixed
    page text that a page needed and did not find."""

    files: dict[str, str] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)

    def lacks(self, what: str) -> Markup:
        if what not in self.missing:
            self.missing.append(what)
        return el("p", {"class": "missing"}, f"Missing text: {what}.")


class Pages:
    """Writes every page of one build."""

    def __init__(self, site: sitedata.Site, preview: bool) -> None:
        self.site = site
        self.preview = preview
        self.out = Rendered()

    # The parts every page carries

    def page(self, path: str, title: str, *main: object) -> None:
        up = "../" * path.count("/")

        def to(target: str) -> str:
            return up + target

        notices = self.site.notices
        banner = None
        if self.preview:
            banner = (
                el("p", {"class": "banner"}, notices[sitedata.PREVIEW])
                if sitedata.PREVIEW in notices
                else self.out.lacks(f"the line `{sitedata.PREVIEW}` of {sitedata.NOTICES}")
            )
        navigation = el(
            "nav",
            {"aria-label": "Pages"},
            el(
                "ul",
                None,
                [
                    el("li", None, el("a", {"href": to(target), "aria-current": "page" if target == path else None}, words))
                    for words, target in NAVIGATION
                ],
            ),
        )
        standing = []
        for key in sitedata.STANDING:
            if key in notices:
                standing.append(el("li", None, el("a", {"href": to(ABOUT)}, notices[key])))
            else:
                standing.append(el("li", None, self.out.lacks(f"the line `{key}` of {sitedata.NOTICES}")))
        head = lines(
            el("meta", {"charset": "utf-8"}),
            el("meta", {"name": "viewport", "content": "width=device-width, initial-scale=1"}),
            el("meta", {"name": "build", "content": "preview" if self.preview else "release"}),
            el("title", None, f"{title} | {self.site.name}"),
            el("link", {"rel": "stylesheet", "href": to(STYLE)}),
        )
        body = lines(
            banner,
            el("header", None, lines(el("p", {"class": "name"}, el("a", {"href": to(HOME)}, self.site.name)), navigation)),
            el("main", None, lines(el("h1", None, title), *main)),
            el(
                "footer",
                None,
                lines(
                    el("ul", {"class": "standing"}, lines(*standing)),
                    el("p", {"class": "last-changed"}, last_changed_words(self.site)),
                    el("p", None, el("a", {"href": to(REPORT)}, REPORT_LINK)),
                ),
            ),
        )
        text = (
            "<!DOCTYPE html>\n"
            + el("html", {"lang": "en"}, "\n", el("head", None, "\n", head, "\n"), "\n", el("body", None, "\n", body, "\n"), "\n")
            + "\n"
        )
        self.out.files[path] = text

    # Counts, credit and charts

    @staticmethod
    def register_note(register: sitedata.Register) -> Markup | None:
        """The register's note, which every page that names the register shows
        beside its name. `None` for a register whose file gives no note, so a
        page without one is written as it was before the correction after step
        E6 added the field."""
        if not register.note:
            return None
        return el("p", {"class": "note register-note"}, register.note)

    def credit(self, register: sitedata.Register, counts: sitedata.Counts) -> Markup:
        """The register's name, link, credit, licence and the date of its data,
        and the register's note beside its name. Since the quiet launch, the
        line `COUNTED` stands after the credit."""
        content = register.content
        licence = content["licence"]
        licence_url = content["licence_url"]
        licence_shown = (
            el("a", {"href": licence_url}, licence) if licence_url != "none" else licence
        )
        return el(
            "div",
            {"class": "credit"},
            lines(
                el(
                    "p",
                    None,
                    "Counts from the ",
                    el("a", {"href": register.url}, register.name),
                    f", published by {content['publisher']}. {fetched_words(counts)}",
                ),
                self.register_note(register),
                el("p", None, register.credit),
                el("p", {"class": "counted"}, COUNTED),
                el("p", {"class": "counts-licence"}, COUNTS_LICENCE, licence_shown, "."),
            ),
        )

    def image(self, path: str, chart_image: chart.Image) -> tuple[int, int]:
        text = chart.svg(chart_image)
        self.out.files[path] = text
        return chart.size_of(text)

    def chart_images(self) -> None:
        for one in self.site.charts:
            self.image(chart_image(one.key), chart_picture(one))

    def figure(self, page: str, image: str, alt: str) -> Markup:
        up = "../" * page.count("/")
        width, height = chart.size_of(self.out.files[image])
        return el(
            "figure",
            {"class": "chart"},
            el("img", {"src": up + image, "width": str(width), "height": str(height), "alt": alt}),
        )

    def alt(self, title: str) -> str:
        return f"Chart: {title}. The table on this page gives every number in it."

    # The pages

    def home(self) -> None:
        about = self.site.pages[sitedata.ABOUT]
        section = about.section(sitedata.THE_STUDY) if about else None
        what = (
            lines(*(paragraph(text) for text in section.get("paragraphs", [])))
            if section
            else self.out.lacks(f"the section `{sitedata.THE_STUDY}` of {sitedata.ABOUT}")
        )
        latest = self.site.latest_chart()
        shown = None
        if latest is not None:
            shown = lines(
                el("h2", None, "The latest chart"),
                el("p", None, el("a", {"href": chart_page(latest.key)}, latest.title)),
                el("p", {"class": "note"}, latest.note) if latest.note else None,
                self.figure(HOME, chart_image(latest.key), self.alt(latest.title)),
                self.credit(latest.register, latest.counts),
            )
        parts = el(
            "ul",
            None,
            [el("li", None, el("a", {"href": target}, words)) for words, target in NAVIGATION[1:]],
        )
        self.page(HOME, self.site.name, what, shown, el("h2", None, "Every part"), parts)

    def charts(self) -> None:
        if not self.site.charts:
            self.page(CHARTS, "Charts", el("p", None, "There is no chart yet."))
            return
        items = []
        for one in self.site.charts:
            items.append(
                el(
                    "li",
                    None,
                    lines(
                        el("p", None, el("a", {"href": f"{one.key}/index.html"}, one.title)),
                        el(
                            "p",
                            None,
                            f"Register: {one.register.name}. Data fetched on {one.counts.fetched}.",
                        ),
                        self.register_note(one.register),
                        el("p", {"class": "note"}, one.note) if one.note else None,
                    ),
                )
            )
        self.page(CHARTS, "Charts", el("ul", {"class": "charts"}, lines(*items)))

    def chart(self, one: sitedata.Chart) -> None:
        path = chart_page(one.key)
        definitions = el(
            "dl",
            None,
            lines(
                *(
                    lines(
                        el("dt", None, one.register.series(key)["label"]),
                        el("dd", None, one.register.series(key)["definition"]),
                    )
                    for key in one.series
                )
            ),
        )
        heading = el(
            "tr",
            None,
            el("th", {"scope": "col"}, MONTH),
            [el("th", {"scope": "col", "class": "count"}, one.register.series(key)["label"]) for key in one.series],
            el("th", {"scope": "col"}, CHARTED),
        )
        rows = []
        for period in one.counts.periods(one.series[0]):
            complete = period <= one.counts.complete_through
            rows.append(
                el(
                    "tr",
                    None,
                    el("th", {"scope": "row"}, period),
                    [el("td", {"class": "count"}, str(one.counts.count(key, period))) for key in one.series],
                    el("td", None, CHARTED_YES if complete else CHARTED_NO),
                )
            )
        table = el(
            "div",
            {"class": "table"},
            el(
                "table",
                {"class": "counts"},
                lines(
                    el(
                        "caption",
                        None,
                        f"{one.register.name}: counts by month, as the register stood on "
                        f"{one.counts.fetched}",
                    ),
                    el("thead", None, heading),
                    el("tbody", None, lines(*rows)),
                ),
            ),
        )
        self.page(
            path,
            one.title,
            el("p", {"class": "note"}, one.note) if one.note else None,
            self.figure(path, chart_image(one.key), self.alt(one.title)),
            self.credit(one.register, one.counts),
            el("h2", None, "What the register counts"),
            definitions,
            el("h2", None, "The numbers"),
            table,
        )

    def compare(self) -> None:
        if not self.site.comparisons:
            self.page(COMPARE, "Where the registers disagree", el("p", None, "There is no comparison yet."))
            return
        sections = []
        for one in self.site.comparisons:
            for item in one.items:
                label = item.register.series(item.series)["label"]
                self.image(
                    compare_image(one.key, item.register.key),
                    chart.Image(
                        title=column(item.register.name, label),
                        form="bars",
                        axis=label,
                        register_name=item.register.name,
                        register_url=item.register.url,
                        credit=item.register.credit,
                        fetched=item.counts.fetched,
                        complete_through=item.counts.complete_through,
                        periods=one.periods(),
                        series=[
                            chart.Series(
                                item.series, label, item.counts.content["series"][item.series]
                            )
                        ],
                        width=chart.NARROW,
                    ),
                )
            registers = [
                el(
                    "div",
                    {"class": "register"},
                    lines(
                        el("h3", None, column(item.register.name, item.register.series(item.series)["label"])),
                        el("p", None, item.register.series(item.series)["definition"]),
                        self.credit(item.register, item.counts),
                    ),
                )
                for item in one.items
            ]
            heading = el(
                "tr",
                None,
                el("th", {"scope": "col"}, MONTH),
                [
                    el("th", {"scope": "col", "class": "count"}, column(item.register.name, item.register.series(item.series)["label"]))
                    for item in one.items
                ],
                el("th", {"scope": "col"}, DIFFER_HEADING),
            )
            rows = [
                el(
                    "tr",
                    None,
                    el("th", {"scope": "row"}, period),
                    [el("td", {"class": "count"}, str(item.counts.count(item.series, period))) for item in one.items],
                    el("td", None, DIFFER if one.differ(period) else ""),
                )
                for period in one.periods()
            ]
            table = (
                el(
                    "div",
                    {"class": "table"},
                    el(
                        "table",
                        {"class": "comparison"},
                        lines(
                            el(
                                "caption",
                                None,
                                f"{one.title}: each count as its register stood on the day its "
                                f"data was fetched",
                            ),
                            el("thead", None, heading),
                            el("tbody", None, lines(*rows)),
                        ),
                    ),
                )
                if rows
                else el("p", None, "No month is complete in every count file compared.")
            )
            figures = el(
                "div",
                {"class": "side-by-side"},
                lines(
                    *(
                        self.figure(
                            COMPARE,
                            compare_image(one.key, item.register.key),
                            self.alt(column(item.register.name, item.register.series(item.series)["label"])),
                        )
                        for item in one.items
                    )
                ),
            )
            sections.append(
                el(
                    "section",
                    {"class": "comparison", "id": one.key},
                    lines(
                        el("h2", None, one.title),
                        el("p", {"class": "note"}, one.note),
                        el("div", {"class": "registers"}, lines(*registers)),
                        table,
                        figures,
                    ),
                )
            )
        self.page(COMPARE, "Where the registers disagree", *sections)

    def registers(self) -> None:
        items = []
        for register in self.site.registers:
            content = register.content
            use = content["use"]
            if use == "data":
                standing = "Used for data."
            elif use == "linked_only":
                standing = "Named and linked only. Nothing is copied from it."
            else:
                standing = f"Left out at its own request, on {content['left_out_on'].isoformat()}."
            licence = content["licence"]
            licence_shown = (
                el("a", {"href": content["licence_url"]}, licence)
                if content["licence_url"] != "none"
                else licence
            )
            items.append(
                el(
                    "li",
                    None,
                    lines(
                        el("h2", None, el("a", {"href": register.url}, register.name)),
                        self.register_note(register),
                        el("p", None, f"Published by {content['publisher']}."),
                        el("p", None, "Licence: ", licence_shown, "."),
                        el("p", None, register.credit) if register.credit else None,
                        el("p", None, standing),
                    ),
                )
            )
        self.page(REGISTERS, "Registers", el("ul", {"class": "registers"}, lines(*items)))

    def data(self) -> None:
        licences = []
        for register in self.site.registers:
            if register.content["use"] != "data":
                continue
            content = register.content
            licence_shown = (
                el("a", {"href": content["licence_url"]}, content["licence"])
                if content["licence_url"] != "none"
                else content["licence"]
            )
            note = self.register_note(register)
            licences.append(
                el(
                    "li",
                    None,
                    f"{register.name}: ",
                    licence_shown,
                    *(("\n", note) if note else ()),
                    "\n",
                    el("p", {"class": "counted"}, COUNTED),
                )
            )
        self.page(
            DATA,
            "Data",
            el(
                "p",
                None,
                "The download holds every register's file, with its credit, and the count files "
                "of every register used for data.",
            ),
            el(
                "p",
                {"class": "study-licence"},
                "The study's own words are under the ",
                el("a", {"href": STUDY_LICENCE_URL}, f"{STUDY_LICENCE} licence"),
                f" ({STUDY_LICENCE_NAME}).",
            ),
            el(
                "p",
                None,
                "Each register's counts stay under that register's own licence, not the study's:",
            ),
            el("ul", None, lines(*licences)),
            el("p", None, el("a", {"href": "record.json"}, "record.json")),
        )

    def fixed(self, path: str, name: str) -> None:
        text = self.site.pages[name]
        if text is None:
            self.page(path, self.default_title(path), self.out.lacks(name))
            return
        sections = [
            el(
                "section",
                {"id": section.get("id")},
                lines(
                    el("h2", None, section.get("heading", "")),
                    *(paragraph(words) for words in section.get("paragraphs", [])),
                ),
            )
            for section in text.sections
        ]
        for wanted in NEEDED_SECTIONS.get(name, ()):
            if text.section(wanted) is None:
                sections.append(self.out.lacks(f"the section `{wanted}` of {name}"))
        extra = None
        if path == UPDATES:
            last = self.site.last_update
            extra = el(
                "p",
                {"class": "last-update"},
                f"Last update: {last.isoformat()}." if last else "Last update: none yet.",
            )
        self.page(path, text.title, extra, *sections)

    @staticmethod
    def default_title(path: str) -> str:
        return {ABOUT: "About", REPORT: REPORT_LINK, UPDATES: "Updates"}[path]

    def download(self) -> None:
        registers = []
        for register in self.site.registers:
            content = dict(register.content)
            if content["use"] == "data":
                content["count_files"] = [
                    {"file": counts.path, **counts.content} for counts in self.site.counts.get(register.key, [])
                ]
            registers.append(content)
        record = {
            "name": self.site.name,
            "last_changed": self.site.last_changed,
            "registers": registers,
        }
        self.out.files[DOWNLOAD] = (
            json.dumps(record, sort_keys=True, indent=1, ensure_ascii=False, default=_day) + "\n"
        )

    def everything(self) -> Rendered:
        self.out.files[STYLE] = STYLESHEET
        self.chart_images()
        self.home()
        self.charts()
        for one in self.site.charts:
            self.chart(one)
        self.compare()
        self.registers()
        self.data()
        self.download()
        self.fixed(ABOUT, sitedata.ABOUT)
        self.fixed(REPORT, sitedata.CONTRIBUTION)
        self.fixed(UPDATES, sitedata.UPDATES)
        return self.out


def _day(value: object) -> str:
    """A date in the download, written `YYYY-MM-DD`."""
    if isinstance(value, datetime.date):
        return value.isoformat()
    raise TypeError(f"no form in the download for a value of type {type(value).__name__}")


def render(site: sitedata.Site, preview: bool) -> Rendered:
    """Every file of one build, by its path, without writing any."""
    return Pages(site, preview).everything()


STYLESHEET = """\
body {
  margin: 0 auto;
  max-width: 52rem;
  padding: 0 1rem 2rem;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.5;
  color: #0b0b0b;
  background: #fcfcfb;
}
a { color: #1c5cab; }
.banner {
  margin: 0 -1rem;
  padding: 0.6rem 1rem;
  background: #fff4d6;
  border-bottom: 1px solid #e0b84a;
  font-weight: 600;
}
header .name { font-weight: 600; margin: 1rem 0 0.25rem; }
header .name a { color: #0b0b0b; text-decoration: none; }
nav ul { list-style: none; padding: 0; margin: 0 0 1rem; display: flex; flex-wrap: wrap; gap: 0.25rem 1rem; }
nav a[aria-current="page"] { color: #0b0b0b; font-weight: 600; }
h1 { font-size: 1.6rem; line-height: 1.25; }
h2 { font-size: 1.2rem; margin-top: 2rem; }
h3 { font-size: 1rem; }
dt { font-weight: 600; }
img { max-width: 100%; height: auto; }
figure { margin: 1rem 0; }
.note { border-left: 3px solid #eda100; padding-left: 0.75rem; }
.credit { border-left: 3px solid #e4e3df; padding-left: 0.75rem; color: #52514e; font-size: 0.95rem; }
.table { overflow-x: auto; }
table { border-collapse: collapse; font-variant-numeric: tabular-nums; margin: 0.5rem 0 1rem; }
caption { text-align: left; color: #52514e; padding-bottom: 0.25rem; }
th, td { border-bottom: 1px solid #e4e3df; padding: 0.2rem 0.75rem; text-align: left; vertical-align: top; }
td.count, th.count { text-align: right; }
th[scope="row"] { white-space: nowrap; }
.side-by-side { display: flex; flex-wrap: wrap; gap: 1rem; }
.side-by-side figure { flex: 1 1 20rem; margin: 0; }
ul.charts, ul.registers { list-style: none; padding: 0; }
ul.charts li, ul.registers li { border-bottom: 1px solid #e4e3df; padding: 0.5rem 0; }
.missing { background: #fde8e8; border: 1px solid #e34948; padding: 0.5rem 0.75rem; }
footer { border-top: 1px solid #e4e3df; margin-top: 2rem; font-size: 0.9rem; color: #52514e; }
footer ul { padding-left: 1.2rem; }
"""


@dataclass
class Outcome:
    """What the command prints, and its exit code."""

    lines: list[str]
    code: int


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
    except ValueError:
        return False
    return True


def write(files: dict[str, str], out: Path) -> None:
    for name in sorted(files):
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(files[name].encode("utf-8"))


def _read_back(out: Path) -> dict[str, bytes]:
    return {
        path.relative_to(out).as_posix(): path.read_bytes()
        for path in sorted(out.rglob("*"))
        if path.is_file()
    }


def build(root: Path, out: Path, preview: bool = False, check: bool = False) -> Outcome:
    """Build the site of a root into a folder."""
    for folder in ("data", "pages"):
        if _inside(out, root / folder):
            return Outcome([f"build: the folder to write is inside `{folder}/`, and the build writes nothing there"], 2)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        return Outcome(["build: the folder to write is not an empty folder, and the build writes over nothing"], 2)
    result = validate(root, release=not preview, modules=False)
    if not result.passed:
        kind = "`validate --release`" if not preview else "`validate`"
        return Outcome(
            [refusal.line() for refusal in result.refusals]
            + [f"build: the files do not pass {kind}, so nothing was written"],
            1,
        )
    rendered = render(sitedata.load(root), preview)
    out.mkdir(parents=True, exist_ok=True)
    write(rendered.files, out)
    lines_out = [f"build: wrote {len(rendered.files)} files, a {'preview' if preview else 'release'} build"]
    lines_out += [f"build: missing page text: {what}" for what in rendered.missing]
    code = 1 if rendered.missing else 0
    if rendered.missing:
        lines_out.append(
            "build: every page was written, and a page that needs a missing text says so in its place"
        )
    if check:
        first = _read_back(out)
        with tempfile.TemporaryDirectory() as folder:
            again = Path(folder) / "again"
            write(render(sitedata.load(root), preview).files, again)
            second = _read_back(again)
        differing = sorted(
            name for name in set(first) | set(second) if first.get(name) != second.get(name)
        )
        if differing:
            code = 1
            lines_out += [f"build --check: differs on a second build: {name}" for name in differing]
        else:
            lines_out.append(f"build --check: a second build gave the same bytes in all {len(first)} files")
    return Outcome(lines_out, code)
