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

The design step of 2026-12-01 changed how the pages look, and not what they
say, except where it was asked for new words:

- The style sheet gives a modern look with light and dark colours that
  follow the reader's system. It loads nothing, and hides nothing. It stands
  in a `style` element in the head of each page, and there is no file
  `style.css`: a PageSpeed Insights run on the live site found the separate
  file held up the first drawing of each page.
- Each chart is drawn as four images: wide and small, in a light look and a
  dark one. A `picture` shows the small image on a narrow screen and the dark
  one in a dark scheme. The page of charts shows each chart's small image in
  its card, linked to the chart's page, with the register's credit beside it,
  as every chart has. The home page shows its parts as a grid of cards.
- Every page's head gives a description, in words the page already shows,
  and the tags a site reads for a preview card: `og:title`,
  `og:description`, `og:type`, `og:url` where the record file gives
  `site_url`, and `twitter:card`, `twitter:title` and `twitter:description`.
  No card has an image. The home page's title gives the study's name once.
- The site has a small tab icon, `icon.svg`, a file of its own.

Written by an AI builder session (Claude) in step E6. An AI builder session
(Claude) added the register's note in the correction after step E6, the
licence sentences and the contact in step E7, the line `COUNTED` for the
quiet launch and, on 2026-12-01, on the data page, and the look, the images,
the head's tags and the icon in the design step of 2026-12-01.
"""

from __future__ import annotations

import dataclasses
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
# The small icon a browser shows in the tab. Since the design step of
# 2026-12-01. It is a file of the site, and loads nothing.
ICON = "icon.svg"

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


@dataclass(frozen=True)
class Drawn:
    """The four images of one chart, by their paths: wide and small, each in
    the light look and the dark one. Since the design step of 2026-12-01. Each
    is complete on its own, with the same marks and the same text."""

    wide: str
    wide_dark: str
    small: str
    small_dark: str

    def paths(self) -> tuple[str, str, str, str]:
        return (self.wide, self.wide_dark, self.small, self.small_dark)


def _drawn(base: str) -> Drawn:
    return Drawn(f"{base}.svg", f"{base}-dark.svg", f"{base}-small.svg", f"{base}-small-dark.svg")


def chart_images(key: str) -> Drawn:
    return _drawn(f"charts/{key}/chart")


def compare_images(comparison: str, register: str) -> Drawn:
    return _drawn(f"compare/{comparison}/{register}")


def chart_image(key: str) -> str:
    """The chart's wide image in the light look: the one a page shows when no
    other fits, and the one the email attaches."""
    return chart_images(key).wide


def compare_image(comparison: str, register: str) -> str:
    return compare_images(comparison, register).wide


# When a page shows the small image, and when the dark one. A screen of at
# most 40em is a phone's, held either way. The dark image follows the
# reader's system, as the style sheet's dark colours do.
NARROW_SCREEN = "(max-width: 40em)"
DARK_SCHEME = "(prefers-color-scheme: dark)"


def page_address(path: str) -> str:
    """A page's address under the site, as the email gives it: `/`, then its
    folder with a `/` at the end."""
    folder = path.removesuffix("index.html")
    return "/" + folder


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
    if tag in ("meta", "link", "img", "br", "source"):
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


def plain(text: str) -> str:
    """A fixed page text's words as plain text, for a page's description: a
    link written `[words](address)` gives its words, and every run of white
    space is one space."""
    return " ".join(detect.LINK.sub(lambda found: found.group(1), text).split())


# The data page's first paragraph, which is its description too.
DOWNLOAD_HOLDS = (
    "The download holds every register's file, with its credit, and the count files "
    "of every register used for data."
)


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

    def head_tags(self, path: str, title: str, description: str) -> list[Markup]:
        """What a page's head says about it, since the design step of
        2026-12-01: its description, and the tags a site reads to show the
        page in a preview card. Each holds words the page already shows. The
        card's address is the page's full address under the record file's
        `site_url`, and a record file without one gives no card address. No
        card has an image: the standard library draws no text into a PNG,
        and a picture of counts without its credit would break S-09."""
        tags = [
            el("meta", {"name": "description", "content": description}),
            el("meta", {"property": "og:title", "content": title}),
            el("meta", {"property": "og:description", "content": description}),
            el("meta", {"property": "og:type", "content": "website"}),
        ]
        if self.site.site_url:
            tags.append(
                el("meta", {"property": "og:url", "content": self.site.site_url.rstrip("/") + page_address(path)})
            )
        tags += [
            el("meta", {"name": "twitter:card", "content": "summary"}),
            el("meta", {"name": "twitter:title", "content": title}),
            el("meta", {"name": "twitter:description", "content": description}),
        ]
        return tags

    def page(self, path: str, title: str, *main: object, description: str) -> None:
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
        # The home page's title is the study's name, given once. Every other
        # page's is its own title, then the name.
        full_title = self.site.name if path == HOME else f"{title} | {self.site.name}"
        head = lines(
            el("meta", {"charset": "utf-8"}),
            el("meta", {"name": "viewport", "content": "width=device-width, initial-scale=1"}),
            el("meta", {"name": "build", "content": "preview" if self.preview else "release"}),
            el("title", None, full_title),
            *self.head_tags(path, full_title, description),
            el("link", {"rel": "icon", "href": to(ICON), "type": "image/svg+xml"}),
            # The style stands in the head of each page, so a page needs no
            # second request before it can be drawn. It is the build's own text.
            el("style", None, Markup("\n" + STYLESHEET)),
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

    def images(self, drawn: Drawn, picture: chart.Image) -> None:
        """Draw the four images of one chart: the picture at its own width and
        at the small width, each in the light look and the dark one."""
        small = dataclasses.replace(picture, width=chart.SMALL)
        for path, image, look in (
            (drawn.wide, picture, chart.LIGHT),
            (drawn.wide_dark, picture, chart.DARK),
            (drawn.small, small, chart.LIGHT),
            (drawn.small_dark, small, chart.DARK),
        ):
            self.out.files[path] = chart.svg(image, look)

    def chart_images(self) -> None:
        for one in self.site.charts:
            self.images(chart_images(one.key), chart_picture(one))

    def picture(self, page: str, drawn: Drawn, alt: str, small_only: bool = False) -> Markup:
        """A `picture` that shows one of a chart's images: the small one on a
        narrow screen, the dark one when the reader's system asks for a dark
        scheme, and the wide light one otherwise. With `small_only`, as in a
        card, it shows the small image at every width. Each choice gives its
        image's own size, so the page keeps its place while the image loads."""
        up = "../" * page.count("/")

        def size(path: str) -> dict[str, str]:
            width, height = chart.size_of(self.out.files[path])
            return {"width": str(width), "height": str(height)}

        def source(path: str, media: str) -> Markup:
            return el("source", {"media": media, "srcset": up + path, **size(path)})

        if small_only:
            sources = [source(drawn.small_dark, DARK_SCHEME)]
            shown = drawn.small
        else:
            sources = [
                source(drawn.small_dark, f"{NARROW_SCREEN} and {DARK_SCHEME}"),
                source(drawn.small, NARROW_SCREEN),
                source(drawn.wide_dark, DARK_SCHEME),
            ]
            shown = drawn.wide
        return el("picture", None, *sources, el("img", {"src": up + shown, **size(shown), "alt": alt}))

    def figure(self, page: str, drawn: Drawn, alt: str) -> Markup:
        return el("figure", {"class": "chart"}, self.picture(page, drawn, alt))

    def alt(self, title: str) -> str:
        return f"Chart: {title}. The table on this page gives every number in it."

    # The pages

    def home(self) -> None:
        about = self.site.pages[sitedata.ABOUT]
        section = about.section(sitedata.THE_STUDY) if about else None
        said = section.get("paragraphs", []) if section else []
        what = (
            el("div", {"class": "lead"}, lines(*(paragraph(text) for text in said)))
            if section
            else self.out.lacks(f"the section `{sitedata.THE_STUDY}` of {sitedata.ABOUT}")
        )
        latest = self.site.latest_chart()
        shown = None
        if latest is not None:
            shown = el(
                "section",
                {"class": "latest"},
                lines(
                    el("h2", None, "The latest chart"),
                    el("p", {"class": "chart-title"}, el("a", {"href": chart_page(latest.key)}, latest.title)),
                    el("p", {"class": "note"}, latest.note) if latest.note else None,
                    self.figure(HOME, chart_images(latest.key), self.alt(latest.title)),
                    self.credit(latest.register, latest.counts),
                ),
            )
        parts = el(
            "ul",
            {"class": "parts"},
            lines(*(el("li", None, el("a", {"href": target}, words)) for words, target in NAVIGATION[1:])),
        )
        # The home page's description is the study's own sentences, which the
        # page shows above everything else.
        self.page(
            HOME,
            self.site.name,
            what,
            shown,
            el("h2", None, "Every part"),
            parts,
            description=plain(" ".join(said)) if said else self.site.name,
        )

    def charts(self) -> None:
        if not self.site.charts:
            none = "There is no chart yet."
            self.page(CHARTS, "Charts", el("p", None, none), description=f"Charts: {none}")
            return
        items = []
        for one in self.site.charts:
            # Each card shows the chart's small image, linked to its page.
            # Since the image shows the register's counts, the card carries the
            # register's credit beside it, as every chart does.
            items.append(
                el(
                    "li",
                    None,
                    lines(
                        el(
                            "a",
                            {"class": "thumb", "href": f"{one.key}/index.html"},
                            self.picture(CHARTS, chart_images(one.key), f"Chart: {one.title}.", small_only=True),
                        ),
                        el("p", {"class": "chart-title"}, el("a", {"href": f"{one.key}/index.html"}, one.title)),
                        el(
                            "p",
                            None,
                            f"Register: {one.register.name}. Data fetched on {one.counts.fetched}.",
                        ),
                        el("p", {"class": "note"}, one.note) if one.note else None,
                        self.credit(one.register, one.counts),
                    ),
                )
            )
        # The description is the page's heading and each chart's title.
        self.page(
            CHARTS,
            "Charts",
            el("ul", {"class": "charts"}, lines(*items)),
            description="Charts: " + ". ".join(one.title for one in self.site.charts) + ".",
        )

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
        # The description is the chart's title, then the register's note where
        # its file gives one, then the first words of its credit: the register
        # and its publisher. The note comes before the credit, so that a
        # search result that cuts the description short still says what the
        # note says, such as that a register is not about AI.
        said = [f"{one.title}."]
        if one.register.note:
            said.append(one.register.note)
        said.append(
            f"Counts from the {one.register.name}, published by "
            f"{one.register.content['publisher']}."
        )
        self.page(
            path,
            one.title,
            el("p", {"class": "note"}, one.note) if one.note else None,
            self.figure(path, chart_images(one.key), self.alt(one.title)),
            self.credit(one.register, one.counts),
            el("h2", None, "What the register counts"),
            definitions,
            el("h2", None, "The numbers"),
            table,
            description=" ".join(said),
        )

    def compare(self) -> None:
        page_title = "Where the registers disagree"
        if not self.site.comparisons:
            none = "There is no comparison yet."
            self.page(COMPARE, page_title, el("p", None, none), description=f"{page_title}: {none}")
            return
        sections = []
        for one in self.site.comparisons:
            for item in one.items:
                label = item.register.series(item.series)["label"]
                self.images(
                    compare_images(one.key, item.register.key),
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
                            compare_images(one.key, item.register.key),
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
        # The description is the page's heading and each comparison's title.
        self.page(
            COMPARE,
            page_title,
            *sections,
            description=f"{page_title}: " + ". ".join(one.title for one in self.site.comparisons) + ".",
        )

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
        # The description is the page's heading and each register's name.
        self.page(
            REGISTERS,
            "Registers",
            el("ul", {"class": "registers"}, lines(*items)),
            description="Registers: " + ", ".join(register.name for register in self.site.registers) + ".",
        )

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
        # The description is the page's first paragraph.
        self.page(
            DATA,
            "Data",
            el("p", None, DOWNLOAD_HOLDS),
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
            el("ul", {"class": "licences"}, lines(*licences)),
            el("p", {"class": "download"}, el("a", {"href": "record.json"}, "record.json")),
            description=DOWNLOAD_HOLDS,
        )

    def fixed(self, path: str, name: str) -> None:
        text = self.site.pages[name]
        if text is None:
            title = self.default_title(path)
            self.page(path, title, self.out.lacks(name), description=title)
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
        # The description is the page's title, then the first paragraph of its
        # first section, with a link given as its words.
        first = next((section.get("paragraphs", []) for section in text.sections if section.get("paragraphs")), [])
        description = f"{text.title}: {plain(first[0])}" if first else text.title
        self.page(path, text.title, extra, *sections, description=description)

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
        self.out.files[ICON] = ICON_SVG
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


# The style sheet. Since the design step of 2026-12-01 it gives the pages a
# modern look: a white header with pill-shaped links, cards for the credit,
# the charts, the registers and the parts of the study, a type scale, and
# light and dark colours that follow the reader's system. It loads nothing:
# no font, no image and no other style sheet. It has no rule that hides text
# (S-07), no comment, and nothing that moves. A page reads the same without
# it, as plain HTML. It stands in the head of each page, so that a page is
# drawn without waiting for a second file. It is the build's own text, and the
# one markup of a page that is not escaped and not an element.
#
# Its colours meet a contrast of 4.5 to 1 for text, in both schemes, as a
# test holds. The surface behind a chart is the chart's own surface in each
# scheme, so an image stands flush in its card. The dark colours are a
# scheme of their own, chosen for a dark surface, not the light ones turned
# over. The arrow after each part of the study on the home page is drawn by
# the style sheet, so a page without it shows the words alone.
STYLESHEET = """\
:root {
  color-scheme: light dark;
  --bg: #f5f5f2;
  --surface: #ffffff;
  --chart: #fcfcfb;
  --ink: #161614;
  --ink-2: #46453f;
  --ink-3: #5c5b55;
  --line: #e2e1db;
  --accent: #1d58c4;
  --accent-soft: #e8eefb;
  --note: #b86e00;
  --note-soft: #fdf4e3;
  --missing: #fde8e8;
  --missing-ink: #7a1414;
  --radius: 14px;
  --shadow: 0 1px 2px rgba(16, 24, 40, 0.04), 0 4px 16px rgba(16, 24, 40, 0.06);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #111110;
    --surface: #1a1a19;
    --chart: #1a1a19;
    --ink: #f0efec;
    --ink-2: #c9c8be;
    --ink-3: #a9a89f;
    --line: #302f2c;
    --accent: #93b4ff;
    --accent-soft: #1e2a44;
    --note: #e0a650;
    --note-soft: #2a2215;
    --missing: #3a1716;
    --missing-ink: #ffd0cf;
    --shadow: none;
  }
}
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 1.0625rem;
  line-height: 1.6;
}
a { color: var(--accent); text-underline-offset: 0.18em; text-decoration-thickness: 1px; }
a:hover { text-decoration-thickness: 2px; }
a:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; border-radius: 4px; }

.banner {
  margin: 0;
  padding: 0.6rem 1rem;
  background: var(--note-soft);
  border-bottom: 1px solid var(--note);
  text-align: center;
  font-weight: 600;
}

header {
  background: var(--surface);
  border-bottom: 1px solid var(--line);
  padding: 0.8rem max(1rem, calc((100% - 66rem) / 2));
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 1.5rem;
}
header .name { margin: 0; font-weight: 700; letter-spacing: -0.01em; font-size: 1.05rem; line-height: 1.3; }
header .name a { color: var(--ink); text-decoration: none; }
nav ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 0.25rem; }
nav a {
  display: inline-block;
  padding: 0.4rem 0.8rem;
  border-radius: 999px;
  color: var(--ink-2);
  text-decoration: none;
  font-size: 0.95rem;
  line-height: 1.4;
}
nav a:hover { background: var(--accent-soft); color: var(--ink); }
nav a[aria-current="page"] { background: var(--ink); color: var(--surface); }

main, footer { max-width: 68rem; margin: 0 auto; padding-left: 1rem; padding-right: 1rem; }
main { padding-top: 2.25rem; padding-bottom: 2rem; }
h1 {
  font-size: clamp(1.75rem, 1.2rem + 2.4vw, 2.6rem);
  line-height: 1.12;
  letter-spacing: -0.02em;
  margin: 0 0 1rem;
  text-wrap: balance;
}
h2 { font-size: 1.35rem; line-height: 1.3; letter-spacing: -0.01em; margin: 2.5rem 0 0.75rem; }
h3 { font-size: 1.05rem; line-height: 1.35; margin: 1.25rem 0 0.5rem; }
main > p, main > section:not([class]) { max-width: 46rem; }
main > section:not([class]) h2 { margin-top: 2rem; }

.lead p { font-size: 1.15rem; color: var(--ink-2); max-width: 44rem; margin: 0.5rem 0; }
.lead p:first-child { font-size: 1.3rem; line-height: 1.45; color: var(--ink); }

figure { margin: 1.25rem 0; }
figure.chart {
  background: var(--chart);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 0.75rem;
}
picture { display: block; }
img { max-width: 100%; height: auto; display: block; }
main > figure.chart, main > .credit, main > .table, main > dl, .latest > figure.chart, .latest > .credit { max-width: 47rem; }

.chart-title { font-weight: 650; font-size: 1.1rem; line-height: 1.35; margin: 0.6rem 0 0.4rem; }
.chart-title a { color: var(--ink); text-decoration: none; }
.chart-title a:hover { color: var(--accent); text-decoration: underline; }

.credit {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 0.9rem 1.1rem;
  margin: 1rem 0;
  color: var(--ink-2);
  font-size: 0.92rem;
}
.credit p { margin: 0.35rem 0; }
.credit .counted { font-weight: 600; color: var(--ink); }

.note {
  background: var(--note-soft);
  border-left: 4px solid var(--note);
  border-radius: 8px;
  padding: 0.65rem 1rem;
  color: var(--ink);
  max-width: 46rem;
}

ul.parts {
  list-style: none;
  padding: 0;
  margin: 1rem 0;
  display: grid;
  gap: 0.75rem;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 15rem), 1fr));
}
ul.parts li { display: flex; }
ul.parts a {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  min-height: 4rem;
  padding: 0.9rem 1.2rem;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  color: var(--ink);
  font-weight: 600;
  text-decoration: none;
}
ul.parts a::after { content: "\\2192"; color: var(--accent); font-weight: 400; }
ul.parts a:hover { border-color: var(--accent); }

ul.charts, ul.registers {
  list-style: none;
  padding: 0;
  margin: 1rem 0;
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 20rem), 1fr));
  align-items: start;
}
ul.charts > li, ul.registers > li {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 1rem 1.15rem;
}
ul.charts li > p, ul.registers li > p { margin: 0.4rem 0; color: var(--ink-2); font-size: 0.95rem; }
ul.charts li > p.chart-title { color: var(--ink); font-size: 1.05rem; }
ul.charts li > p.note { color: var(--ink); }
ul.charts .thumb { display: block; background: var(--chart); border: 1px solid var(--line); border-radius: 10px; }
ul.charts .thumb img { width: 100%; border-radius: 9px; }
ul.charts .thumb:hover { border-color: var(--accent); }
ul.charts .credit { background: var(--bg); font-size: 0.85rem; padding: 0.7rem 0.85rem; margin-bottom: 0; }
ul.registers h2 { font-size: 1.1rem; margin: 0 0 0.5rem; }

section.comparison {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 1.25rem 1.5rem;
  margin-top: 1.5rem;
}
section.comparison > h2 { margin-top: 0; }
section.comparison .credit { background: var(--bg); }
.registers, .side-by-side {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
  align-items: start;
}
.side-by-side figure { margin: 0; }

.table {
  overflow-x: auto;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  margin: 1rem 0;
}
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; font-size: 0.95rem; }
caption { text-align: left; color: var(--ink-3); padding: 0.75rem 1rem 0.5rem; font-size: 0.9rem; }
th, td { padding: 0.45rem 1rem; text-align: left; vertical-align: top; border-top: 1px solid var(--line); }
thead th { color: var(--ink-2); font-weight: 600; font-size: 0.88rem; }
tbody tr:hover { background: var(--accent-soft); }
td.count, th.count { text-align: right; }
th[scope="row"] { white-space: nowrap; font-weight: 600; }

dl { display: grid; grid-template-columns: minmax(8rem, max-content) 1fr; gap: 0.4rem 1.25rem; max-width: 52rem; }
dt { font-weight: 600; }
dd { margin: 0; color: var(--ink-2); }

ul.licences { padding-left: 1.2rem; max-width: 46rem; }
ul.licences li { margin: 0.6rem 0; }
ul.licences p { margin: 0.25rem 0; }
.download a { font-weight: 600; }
.last-update { color: var(--ink-2); }
.missing {
  background: var(--missing);
  border: 1px solid #e34948;
  border-radius: 8px;
  padding: 0.6rem 0.9rem;
  color: var(--missing-ink);
}

footer { border-top: 1px solid var(--line); padding-top: 1.5rem; padding-bottom: 3rem; color: var(--ink-3); font-size: 0.9rem; }
footer ul.standing {
  list-style: none;
  padding: 0;
  margin: 0 0 1rem;
  display: grid;
  gap: 0.35rem 1.5rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));
}
footer ul.standing a { color: var(--ink-2); text-decoration: none; }
footer ul.standing a:hover { color: var(--accent); text-decoration: underline; }
footer p { margin: 0.5rem 0; }

@media (max-width: 40em) {
  body { font-size: 1rem; }
  header { padding: 0.6rem 1rem; }
  nav a { padding: 0.35rem 0.65rem; font-size: 0.9rem; }
  main { padding-top: 1.5rem; }
  figure.chart { padding: 0.4rem; }
  figure.chart img { width: 100%; }
  section.comparison { padding: 0.9rem 0.75rem; }
  th, td { padding: 0.4rem 0.6rem; }
  table.comparison td { white-space: nowrap; }
  dl { grid-template-columns: 1fr; gap: 0.15rem; }
  dd { margin-bottom: 0.6rem; }
}
"""

# The small icon a browser shows in the tab, since the design step of
# 2026-12-01: three rising bars on a tile in the site's link colour. It is a
# still image, as S-11 holds every image of the site, and it shows no count.
ICON_SVG = """\
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
<rect x="0" y="0" width="48" height="48" rx="11" fill="#1d58c4"/>
<rect x="10" y="26" width="7" height="12" rx="2" fill="#ffffff"/>
<rect x="20.5" y="18" width="7" height="20" rx="2" fill="#ffffff"/>
<rect x="31" y="10" width="7" height="28" rx="2" fill="#ffffff"/>
</svg>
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
