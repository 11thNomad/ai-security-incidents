"""Check the site checks of step E6, and their planted bad pages.

`SPEC.md`, "The site", gives each site check a planted bad page in the step
that builds the check. The spec does not say where the planted pages stand.
Step E6 put them under `tests/planted-pages/`, one folder for each, named
like a planted example: the check's ID, a hyphen, and a few words. Each
folder is the preview build of `tests/fixtures/good` with one thing broken,
and a file `planted.txt` that says what it is. `PLANTED` below says, for each,
the file that is broken and how, so that a test can make each folder again
from a fresh build and hold the folder to it.

Every page here is built from invented files. The tests run offline and make
no model calls.

Written by an AI builder session (Claude) in step E6.
"""

from __future__ import annotations

import re
import shutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

from fleetrecord import build as site
from fleetrecord.sitecheck import SITE_CHECKS, check_site, sitecheck
from support import GOOD, NOTICES, REPO_ROOT, copy_good, run_command
from test_spec import POSITIONS, position_body, refused_names, table_with_header

PLANTED_PAGES = REPO_ROOT / "tests" / "planted-pages"
PAGE_EXAMPLES = sorted(
    path.name for path in (PLANTED_PAGES.iterdir() if PLANTED_PAGES.is_dir() else []) if path.is_dir()
)
PAGE_EXAMPLE_NAME = re.compile(r"(S-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*")

LINE_PAGE = "charts/example-incidents-by-month/index.html"
LINE_IMAGE = "charts/example-incidents-by-month/chart.svg"
BARS_PAGE = "charts/example-observatory-by-month/index.html"
BARS_IMAGE = "charts/example-observatory-by-month/chart.svg"
COMPARISON = "incidents-tied-to-ai-agents"


def cut(text: str, start: str, end: str) -> str:
    """The text without the first run that begins with `start` and ends with
    the first `end` after it."""
    first = text.index(start)
    last = text.index(end, first) + len(end)
    return text[:first] + text[last:]


def once(old: str, new: str) -> Callable[[str], str]:
    def change(text: str) -> str:
        assert text.count(old) == 1, old
        return text.replace(old, new)

    return change


@dataclass(frozen=True)
class Plant:
    """One planted bad page: the file it breaks, how, and what it says it is.
    A change of `None` removes the file."""

    file: str
    change: Callable[[str], str] | None
    what: str


# A column that adds the two registers' counts. It is invented, and it is
# what the page where the registers disagree must never hold.
ADDED_HEADING = '<th scope="col">Where the counts differ</th>'
ADDED_ROW = "<td>the registers differ</td></tr>\n<tr><th scope=\"row\">2031-02</th>"

PLANTED = {
    "S-01-page-not-written": Plant(
        "updates/index.html", None, "the build did not write the updates page."
    ),
    "S-02-standing-lines-missing": Plant(
        "registers/index.html",
        lambda text: cut(text, '<ul class="standing">', "</ul>\n"),
        "the registers page lacks the standing lines.",
    ),
    "S-04-script-element": Plant(
        "charts/index.html",
        once(
            "</head>",
            '<script src="https://tracker.example/count.js"></script>\n</head>',
        ),
        "the page of charts holds a script that loads from another host.",
    ),
    "S-07-hidden-text": Plant(
        "about/index.html",
        once("</main>", "<p hidden>Invented text that no reader sees.</p></main>"),
        "the about page holds an element with the `hidden` attribute.",
    ),
    "S-08-banner-missing": Plant(
        "data/index.html",
        lambda text: cut(text, '<p class="banner">', "</p>\n"),
        "the data page of a preview build lacks the preview banner.",
    ),
    "S-09-credit-missing": Plant(
        BARS_PAGE,
        once(
            "<p>Source: Example Observatory List, Example Observatory, Example Attribution "
            "Licence 2.0.</p>\n",
            "",
        ),
        "a chart's page shows the register's counts without its credit.",
    ),
    "S-10-table-differs": Plant(
        LINE_PAGE,
        once(
            '<th scope="row">2031-03</th><td class="count">17</td>',
            '<th scope="row">2031-03</th><td class="count">18</td>',
        ),
        "a chart's table gives 18 for a month whose count file gives 17.",
    ),
    "S-11-script-in-image": Plant(
        LINE_IMAGE,
        once("</svg>", "<script>/* Invented example. */</script>\n</svg>"),
        "a chart's image holds a script element.",
    ),
    "S-12-counts-added": Plant(
        "compare/index.html",
        lambda text: once(
            ADDED_HEADING, '<th scope="col">Both registers together</th>' + ADDED_HEADING
        )(
            re.sub(
                r'(<th scope="row">2031-0\d</th><td class="count">(\d+)</td>'
                r'<td class="count">(\d+)</td>)',
                lambda found: found.group(1)
                + f'<td class="count">{int(found.group(2)) + int(found.group(3))}</td>',
                text,
            )
        ),
        "the comparison's table adds a column that adds the two registers' counts.",
    ),
    "S-12-difference-not-said": Plant(
        "compare/index.html",
        once(
            '<th scope="row">2031-01</th><td class="count">0</td><td class="count">1</td>'
            "<td>the registers differ</td>",
            '<th scope="row">2031-01</th><td class="count">0</td><td class="count">1</td>'
            "<td></td>",
        ),
        "a month in which the counts differ does not say so.",
    ),
}


def planted_for(example: str) -> str:
    named = PAGE_EXAMPLE_NAME.fullmatch(example)
    assert named, f"{example} is not named for a site check"
    return named.group(1)


def files_of(folder: Path) -> dict[str, bytes]:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


@pytest.fixture(scope="module")
def good_preview(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The preview build of the good fixture, made once for this module."""
    out = tmp_path_factory.mktemp("built") / "preview"
    outcome = site.build(GOOD, out, preview=True)
    assert outcome.code == 0, outcome.lines
    return out


@pytest.fixture
def preview(good_preview: Path, tmp_path: Path) -> Path:
    """A fresh copy of the good preview build, to break one thing in."""
    out = tmp_path / "site"
    shutil.copytree(good_preview, out)
    return out


def edit(folder: Path, name: str, old: str, new: str) -> None:
    path = folder / name
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"{old!r} is in {name} {text.count(old)} times"
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def refusing(folder: Path, root: Path = GOOD) -> list[tuple[str, str, str]]:
    return [(refusal.check, refusal.file, refusal.field) for refusal in check_site(folder, root)]


def checks_of(folder: Path, root: Path = GOOD) -> set[str]:
    return {refusal.check for refusal in check_site(folder, root)}


# The site checks built are the ones the spec marks for step E6


def test_the_site_checks_built_are_the_ones_the_spec_marks_e6() -> None:
    body = position_body(POSITIONS["the site"])
    rows = table_with_header(body, ["Check", "Name", "What it refuses", "Built in"])
    marked = [(row[0], row[1]) for row in rows if re.match(r"E6\b", row[3])]
    assert list(SITE_CHECKS) == marked
    assert [check for check, _ in SITE_CHECKS] == [
        "S-01", "S-02", "S-04", "S-07", "S-08", "S-09", "S-10", "S-11", "S-12"
    ]


# The good builds pass


def test_the_good_preview_build_passes_every_site_check(good_preview: Path) -> None:
    assert check_site(good_preview, GOOD) == []


def test_the_good_release_build_passes_every_site_check(tmp_path: Path) -> None:
    outcome = site.build(GOOD, tmp_path / "release")
    assert outcome.code == 0, outcome.lines
    assert check_site(tmp_path / "release", GOOD) == []


def test_the_command_exits_zero_on_the_good_build_and_one_on_a_planted_page(
    good_preview: Path,
) -> None:
    ran = run_command("sitecheck", str(good_preview), "--root", str(GOOD))
    assert ran.returncode == 0, ran.stdout
    assert ran.stdout.splitlines() == ["sitecheck: 9 site checks, 0 refusals"]
    ran = run_command("sitecheck", str(PLANTED_PAGES / "S-11-script-in-image"), "--root", str(GOOD))
    assert ran.returncode == 1
    assert ran.stdout.splitlines() == [
        "S-11 charts/example-incidents-by-month/chart.svg script: holds a script",
        "sitecheck: 9 site checks, 1 refusal",
    ]


def test_the_command_exits_two_for_a_folder_that_does_not_exist(tmp_path: Path) -> None:
    ran = run_command("sitecheck", str(tmp_path / "missing"), "--root", str(GOOD))
    assert ran.returncode == 2
    assert sitecheck(tmp_path / "missing", GOOD).code == 2


def test_the_site_is_not_checked_against_files_the_validator_refuses(
    good_preview: Path, tmp_path: Path
) -> None:
    root = copy_good(tmp_path)
    (root / "data" / "charts" / "example-observatory-by-month.toml").write_text(
        "# Invented example.\nkey = 7\n", encoding="utf-8"
    )
    outcome = sitecheck(good_preview, root)
    assert outcome.code == 1
    assert outcome.lines[-1].startswith("sitecheck: the files under the root do not pass `validate`")


# The planted bad pages


def test_every_site_check_of_step_e6_has_a_planted_page() -> None:
    assert {planted_for(example) for example in PAGE_EXAMPLES} == {
        check for check, _ in SITE_CHECKS
    }
    assert PAGE_EXAMPLES == sorted(PLANTED)


@pytest.mark.parametrize("example", PAGE_EXAMPLES)
def test_each_planted_page_is_refused_by_its_own_check_and_no_other(example: str) -> None:
    assert checks_of(PLANTED_PAGES / example) == {planted_for(example)}


@pytest.mark.parametrize("example", PAGE_EXAMPLES)
def test_each_planted_page_is_the_good_preview_build_with_one_thing_broken(
    example: str, good_preview: Path
) -> None:
    plant = PLANTED[example]
    wanted = files_of(good_preview)
    if plant.change is None:
        del wanted[plant.file]
    else:
        wanted[plant.file] = plant.change(wanted[plant.file].decode("utf-8")).encode("utf-8")
    held = files_of(PLANTED_PAGES / example)
    note = held.pop("planted.txt")
    # When the build's output changes, the planted pages are made again: each
    # is the fresh preview build with the change that `PLANTED` names.
    assert held == wanted
    lines = note.decode("utf-8").splitlines()
    name = dict(SITE_CHECKS)[planted_for(example)]
    assert lines == [
        "Invented example.",
        f"Planted bad page for {planted_for(example)} ({name}). It is the preview build of "
        f"tests/fixtures/good with one thing broken: {plant.what}",
    ]


@pytest.mark.parametrize("example", PAGE_EXAMPLES)
def test_each_planted_page_alone_makes_sitecheck_exit_one(example: str) -> None:
    ran = run_command("sitecheck", str(PLANTED_PAGES / example), "--root", str(GOOD))
    assert ran.returncode == 1
    *refusals, last = ran.stdout.splitlines()
    assert refusals and all(line.startswith(planted_for(example) + " ") for line in refusals)
    assert last.startswith("sitecheck: 9 site checks, ")


def test_the_planted_pages_name_no_refused_party_and_load_nothing_from_elsewhere() -> None:
    for example in PAGE_EXAMPLES:
        for name, data in files_of(PLANTED_PAGES / example).items():
            text = data.decode("utf-8")
            assert refused_names(text) == [], (example, name)
            hosts = re.findall(r"://([^/\s\"'<>]+)", text)
            # One other host is the SVG namespace, which names and loads nothing.
            # Since step E7 the data page links to the deed of the study's own
            # licence, on the host the spec cites under open question 2. A link
            # loads nothing.
            assert all(
                host.endswith(".example") or host in ("www.w3.org", "creativecommons.org")
                for host in hosts
            ), hosts


# S-01 every-page-present


def test_a_missing_chart_page_and_a_broken_link_to_it_are_refused(preview: Path) -> None:
    (preview / BARS_PAGE).unlink()
    found = refusing(preview)
    assert ("S-01", BARS_PAGE, "-") in found
    assert ("S-01", "charts/index.html", "a href") in found
    assert {check for check, _, _ in found} == {"S-01"}


def test_a_missing_image_is_refused_on_each_page_that_shows_it(preview: Path) -> None:
    # The chart's own page shows it, and so does the home page, as the latest chart.
    (preview / BARS_IMAGE).unlink()
    assert refusing(preview) == [("S-01", BARS_PAGE, "img src"), ("S-01", "index.html", "img src")]


# S-02 standing-lines


def test_a_page_without_the_date_the_record_last_changed_is_refused(preview: Path) -> None:
    edit(preview, "index.html", "Last changed: no line in the change log yet.", "")
    assert refusing(preview) == [("S-02", "index.html", "-")]


def test_a_page_without_the_link_to_the_report_page_is_refused(preview: Path) -> None:
    path = preview / "charts" / "index.html"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace('href="../report/index.html"', 'href="../about/index.html"'), encoding="utf-8")
    assert refusing(preview) == [("S-02", "charts/index.html", "-")]


def test_a_standing_line_that_does_not_link_to_the_about_page_is_refused(preview: Path) -> None:
    edit(
        preview,
        "registers/index.html",
        '<li><a href="../about/index.html">Invented standing line: nothing here is security advice.</a></li>',
        "<li>Invented standing line: nothing here is security advice.</li>",
    )
    refusals = check_site(preview, GOOD)
    assert [refusal.line() for refusal in refusals] == [
        "S-02 registers/index.html -: lacks the standing line `not_security_advice`, a link "
        "to the about page"
    ]


def test_a_build_with_no_standing_lines_written_is_refused_on_every_page(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / NOTICES).unlink()
    outcome = site.build(root, tmp_path / "site", preview=True)
    assert outcome.code == 1
    pages = sorted(name for name in files_of(tmp_path / "site") if name.endswith(".html"))
    found = refusing(tmp_path / "site", root)
    assert {check for check, _, _ in found} == {"S-02", "S-08"}
    assert sorted(file for check, file, _ in found if check == "S-02") == pages
    assert sorted(file for check, file, _ in found if check == "S-08") == pages


def test_the_date_the_record_last_changed_comes_from_the_change_log(tmp_path: Path) -> None:
    # An invented change log with two lines. The validator has no format for
    # it yet, so the site is checked against files read directly.
    from fleetrecord import sitedata

    root = copy_good(tmp_path)
    (root / "data" / "changelog.toml").write_text(
        "# Invented example.\n[[change]]\nn = 1\ndate = 2031-05-20\n\n[[change]]\nn = 2\ndate = 2031-06-03\n",
        encoding="utf-8",
    )
    loaded = sitedata.load(root)
    assert site.last_changed_words(loaded) == "Last changed: 2031-06-03."
    rendered = site.render(loaded, preview=True)
    assert all(
        "Last changed: 2031-06-03." in text
        for name, text in rendered.files.items()
        if name.endswith(".html")
    )


# S-04 nothing-from-elsewhere


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        # A script that names no address is refused for being a script. The
        # planted page's script also loads from another host, so it would be
        # refused even if this clause were lost. The deliberate breaks of step
        # E6 found that, and this case closes it.
        ("<main>", "<main><script>/* Invented. */</script>", "script"),
        ("<main>", '<main><img src="https://pixel.example/p.gif" alt="">', "img src"),
        ("</head>", '<link rel="stylesheet" href="//fonts.example/f.css">\n</head>', "link href"),
        ("<main>", '<main><p onclick="x()">Invented.</p>', "p onclick"),
        ("<main>", '<main><iframe src="https://frame.example/"></iframe>', "iframe src"),
        ("<main>", '<main><form action="https://forms.example/post"></form>', "form action"),
        ("</head>", '<meta http-equiv="Set-Cookie" content="a=b">\n</head>', "meta http-equiv"),
        ("<main>", '<main><a href="../about/index.html" ping="https://ping.example/">Invented</a>', "a ping"),
        ("<main>", '<main><p style="background: url(https://img.example/x.png)">Invented.</p>', "p style"),
        ("<main>", '<main><a href="javascript:void(0)">Invented</a>', "a href"),
    ],
)
def test_a_page_that_loads_or_runs_something_is_refused(
    preview: Path, old: str, new: str, field: str
) -> None:
    edit(preview, "registers/index.html", old, new)
    assert refusing(preview) == [("S-04", "registers/index.html", field)]


def test_a_style_sheet_that_imports_from_another_host_is_refused(preview: Path) -> None:
    # Since the design step of 2026-12-01 the build writes its style into
    # each page's head, and no style sheet file. The check still reads every
    # style sheet a folder holds.
    path = preview / "style.css"
    path.write_text('@import url("https://fonts.example/f.css");\nbody { margin: 0; }\n', encoding="utf-8")
    assert refusing(preview) == [("S-04", "style.css", "-")]


def test_a_pages_style_that_loads_a_font_from_another_host_is_refused(preview: Path) -> None:
    edit(
        preview,
        "registers/index.html",
        "<style>\n",
        '<style>\n@font-face { font-family: "Invented"; src: url(https://fonts.example/invented.woff2); }\n',
    )
    assert refusing(preview) == [("S-04", "registers/index.html", "style")]


def test_a_link_to_a_registers_own_page_is_not_a_load(good_preview: Path) -> None:
    # Every register is linked: that is a link a reader follows, not a load.
    text = (good_preview / "registers" / "index.html").read_text(encoding="utf-8")
    assert '<a href="https://register.example/">' in text
    assert check_site(good_preview, GOOD) == []


# S-07 no-hidden-text


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("<main>", '<main><p style="display:none">Invented.</p>', "p style"),
        ("<main>", '<main><span style="visibility: hidden">Invented.</span>', "span style"),
        ("<main>", '<main><p style="font-size:0">Invented.</p>', "p style"),
        ("<main>", "<main><template><p>Invented.</p></template>", "template"),
        ("<main>", '<main><input type="hidden" value="Invented">', "input type"),
        ("<main>", "<main><!-- Invented words in a comment. -->", "comment"),
        ("</head>", "<style>.x { opacity: 0; }</style>\n</head>", "style"),
    ],
)
def test_text_hidden_from_a_reader_is_refused(preview: Path, old: str, new: str, field: str) -> None:
    edit(preview, "about/index.html", old, new)
    assert refusing(preview) == [("S-07", "about/index.html", field)]


def test_a_style_sheet_rule_that_hides_text_is_refused(preview: Path) -> None:
    path = preview / "style.css"
    path.write_text("body { margin: 0; }\n.gone { display: none; }\n", encoding="utf-8")
    assert refusing(preview) == [("S-07", "style.css", "-")]


def test_a_rule_that_hides_text_in_the_style_in_a_pages_head_is_refused(preview: Path) -> None:
    edit(preview, "about/index.html", "<style>\n", "<style>\n.gone { visibility: hidden; }\n")
    assert refusing(preview) == [("S-07", "about/index.html", "style")]


def test_the_build_writes_no_comment_and_no_rule_that_hides(good_preview: Path) -> None:
    for name, data in files_of(good_preview).items():
        if name.endswith((".html", ".css")):
            assert "<!--" not in data.decode("utf-8"), name
    assert check_site(good_preview, GOOD) == []


# S-08 preview-marked


def test_a_release_build_carries_no_banner_and_is_not_refused_for_it(tmp_path: Path) -> None:
    site.build(GOOD, tmp_path / "release")
    texts = {
        name: data.decode("utf-8")
        for name, data in files_of(tmp_path / "release").items()
        if name.endswith(".html")
    }
    assert texts and all('class="banner"' not in text for text in texts.values())
    assert all('<meta name="build" content="release">' in text for text in texts.values())
    assert check_site(tmp_path / "release", GOOD) == []


def test_every_page_of_a_preview_build_carries_the_banner_and_the_mark(good_preview: Path) -> None:
    for name, data in files_of(good_preview).items():
        if name.endswith(".html"):
            text = data.decode("utf-8")
            assert '<meta name="build" content="preview">' in text, name
            assert '<p class="banner">Invented preview banner:' in text, name


# S-09 credit-shown


def test_an_image_without_its_credit_is_refused(preview: Path) -> None:
    edit(
        preview,
        BARS_IMAGE,
        "Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0.",
        "Invented words in place of the credit.",
    )
    refusals = check_site(preview, GOOD)
    assert [refusal.line() for refusal in refusals] == [
        f"S-09 {BARS_IMAGE} -: shows counts of the register `example-observatory` without its credit"
    ]


def test_a_page_without_the_registers_link_or_date_is_refused(preview: Path) -> None:
    text = (preview / LINE_PAGE).read_text(encoding="utf-8")
    text = text.replace('<a href="https://register.example/">Example Incident Register</a>', "Example Incident Register")
    (preview / LINE_PAGE).write_text(text, encoding="utf-8")
    refusals = check_site(preview, GOOD)
    assert [refusal.line() for refusal in refusals] == [
        f"S-09 {LINE_PAGE} -: shows counts of the register `example-incidents` without its link"
    ]


def test_the_home_page_shows_the_latest_chart_with_its_credit(good_preview: Path) -> None:
    text = (good_preview / "index.html").read_text(encoding="utf-8")
    # The observatory's count file was fetched last, so its chart is the latest.
    assert 'src="charts/example-observatory-by-month/chart.svg"' in text
    assert "Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0." in text


def test_a_download_whose_counts_lack_their_credit_is_refused(preview: Path) -> None:
    edit(
        preview,
        "data/record.json",
        '"credit": "Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0.",',
        '"credit": "",',
    )
    refusals = check_site(preview, GOOD)
    assert [refusal.line() for refusal in refusals] == [
        "S-09 data/record.json registers[2]: holds counts of the register `example-observatory` "
        "without its credit"
    ]


# S-10 chart-has-table


def test_an_open_month_charted_in_the_image_is_refused(preview: Path) -> None:
    # The count file marks 2031-05 open. An image that charts it is refused,
    # because the table on its page does not chart it.
    edit(
        preview,
        BARS_IMAGE,
        "</svg>",
        '<path d="M650,395V380H660V395Z" fill="#2a78d6" data-period="2031-05" '
        'data-series="agent-led" data-count="0"/>\n</svg>',
    )
    assert refusing(preview) == [("S-10", BARS_IMAGE, "-")]


# Since the design step of 2026-12-01 each chart is drawn as four images:
# wide and small, light and dark. The checks hold each as they hold the first.

BARS_DRAWN = site.chart_images("example-observatory-by-month")


def test_a_missing_dark_image_is_refused_on_each_page_whose_picture_names_it(preview: Path) -> None:
    (preview / BARS_DRAWN.wide_dark).unlink()
    assert refusing(preview) == [("S-01", BARS_PAGE, "source srcset"), ("S-01", "index.html", "source srcset")]


def test_a_missing_small_image_is_refused_on_the_page_of_charts_too(preview: Path) -> None:
    (preview / BARS_DRAWN.small).unlink()
    assert refusing(preview) == [
        ("S-01", BARS_PAGE, "source srcset"),
        ("S-01", "charts/index.html", "img src"),
        ("S-01", "index.html", "source srcset"),
    ]


@pytest.mark.parametrize("which", ["wide_dark", "small", "small_dark"])
def test_a_dark_or_small_image_whose_count_is_not_the_tables_is_refused(preview: Path, which: str) -> None:
    image = getattr(BARS_DRAWN, which)
    edit(preview, image, 'data-period="2031-03" data-series="agent-led" data-count="4"', 'data-period="2031-03" data-series="agent-led" data-count="5"')
    assert refusing(preview) == [("S-10", image, "-")]


@pytest.mark.parametrize("which", ["wide_dark", "small", "small_dark"])
def test_a_dark_or_small_image_without_its_credit_is_refused(preview: Path, which: str) -> None:
    image = getattr(BARS_DRAWN, which)
    path = preview / image
    text = path.read_text(encoding="utf-8")
    assert "Example Attribution Licence 2.0." in text
    path.write_text(text.replace("Example Attribution Licence 2.0.", "Invented words."), encoding="utf-8")
    assert [refusal.line() for refusal in check_site(preview, GOOD)] == [
        f"S-09 {image} -: shows counts of the register `example-observatory` without its credit"
    ]


def test_a_card_that_shows_a_charts_image_without_the_registers_credit_is_refused(preview: Path) -> None:
    edit(
        preview,
        "charts/index.html",
        "<p>Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0.</p>\n",
        "",
    )
    assert [refusal.line() for refusal in check_site(preview, GOOD)] == [
        "S-09 charts/index.html -: shows counts of the register `example-observatory` without its credit"
    ]


def test_a_tab_icon_that_holds_a_script_is_refused(preview: Path) -> None:
    edit(preview, site.ICON, "</svg>", "<script>/* Invented. */</script>\n</svg>")
    assert refusing(preview) == [("S-11", site.ICON, "script")]


def test_a_source_that_loads_from_another_host_is_refused(preview: Path) -> None:
    edit(
        preview,
        "registers/index.html",
        "<main>",
        '<main><picture><source srcset="https://img.example/x.svg"><img src="../icon.svg" alt="Invented"></picture>',
    )
    assert refusing(preview) == [("S-04", "registers/index.html", "source srcset")]


def test_an_image_whose_count_is_not_the_tables_is_refused(preview: Path) -> None:
    edit(preview, BARS_IMAGE, 'data-period="2031-03" data-series="agent-led" data-count="4"', 'data-period="2031-03" data-series="agent-led" data-count="5"')
    assert refusing(preview) == [("S-10", BARS_IMAGE, "-")]


def test_a_chart_page_with_no_table_is_refused(preview: Path) -> None:
    edit(preview, BARS_PAGE, '<table class="counts">', '<table class="other">')
    assert refusing(preview) == [("S-10", BARS_PAGE, "-")]


def test_an_open_month_marked_as_charted_in_the_table_is_refused(preview: Path) -> None:
    edit(preview, BARS_PAGE, "<td>no: the month was still open when the data was fetched</td>", "<td>yes</td>")
    assert refusing(preview) == [("S-10", BARS_PAGE, "table row 5")]


def test_a_chart_table_with_a_column_more_is_refused(preview: Path) -> None:
    edit(preview, BARS_PAGE, '<th scope="col">Charted</th>', '<th scope="col">Total</th><th scope="col">Charted</th>')
    assert refusing(preview) == [("S-10", BARS_PAGE, "table")]


# S-11 chart-is-still


@pytest.mark.parametrize(
    ("new", "field"),
    [
        ('<animate attributeName="x" dur="1s"/>', "animate"),
        ('<a href="https://elsewhere.example/"><text>Invented</text></a>', "a"),
        ('<image href="https://img.example/x.png"/>', "image href"),
        ('<rect width="1" height="1" onload="x()"/>', "rect onload"),
        ("<style>@keyframes spin { to { opacity: 1; } }</style>", "style"),
        ('<rect width="1" height="1" fill="url(https://img.example/p.svg#g)"/>', "rect fill"),
    ],
)
def test_an_image_that_moves_links_or_reaches_outside_is_refused(
    preview: Path, new: str, field: str
) -> None:
    edit(preview, LINE_IMAGE, "</svg>", new + "\n</svg>")
    assert ("S-11", LINE_IMAGE, field) in refusing(preview)
    assert checks_of(preview) == {"S-11"}


def test_a_reference_inside_the_image_is_not_refused(preview: Path) -> None:
    edit(
        preview,
        LINE_IMAGE,
        "</svg>",
        '<defs><linearGradient id="g"/></defs><rect width="1" height="1" fill="url(#g)"/>\n</svg>',
    )
    assert check_site(preview, GOOD) == []


def test_an_image_with_a_document_type_is_refused(preview: Path) -> None:
    path = preview / LINE_IMAGE
    path.write_text('<!DOCTYPE svg [<!ENTITY x SYSTEM "file.txt">]>\n' + path.read_text(encoding="utf-8"), encoding="utf-8")
    assert refusing(preview) == [("S-11", LINE_IMAGE, "-")]


# S-12 disagreement-shown


def test_a_comparison_not_shown_is_refused(preview: Path) -> None:
    edit(preview, "compare/index.html", f'id="{COMPARISON}"', 'id="another"')
    assert refusing(preview) == [("S-12", "compare/index.html", COMPARISON)]


def test_a_comparison_without_one_of_its_series_is_refused(preview: Path) -> None:
    path = preview / "compare" / "index.html"
    text = path.read_text(encoding="utf-8")
    text = text.replace('<th scope="col" class="count">Example Observatory List: Agent-led incidents</th>', "")
    text = re.sub(r'(<th scope="row">2031-0\d</th><td class="count">\d+</td>)<td class="count">\d+</td>', r"\1", text)
    path.write_text(text, encoding="utf-8")
    refusals = check_site(preview, GOOD)
    assert [refusal.line() for refusal in refusals] == [
        f"S-12 compare/index.html {COMPARISON}: shows the comparison without its series "
        "`agent-led` of the register `example-observatory`"
    ]


def test_a_comparison_whose_count_is_not_the_registers_is_refused(preview: Path) -> None:
    edit(
        preview,
        "compare/index.html",
        '<th scope="row">2031-02</th><td class="count">2</td><td class="count">2</td>',
        '<th scope="row">2031-02</th><td class="count">2</td><td class="count">3</td>',
    )
    assert refusing(preview) == [("S-12", "compare/index.html", f"{COMPARISON} 2031-02")]


def test_the_planted_page_that_adds_counts_is_refused_for_the_column_it_adds() -> None:
    refusals = check_site(PLANTED_PAGES / "S-12-counts-added", GOOD)
    assert [refusal.line() for refusal in refusals] == [
        f"S-12 compare/index.html {COMPARISON}: its table holds a column that is not one of "
        "the comparison's series"
    ]
