"""Check the build: `python -m fleetrecord build --out <folder>`.

`SPEC.md`, "What done looks like", says the build produces every listed page
from the data alone, reading nothing but `data/` and `pages/`, and opening
no network connection; and that `--check` exits 0 only if building twice
from the same files gives the same bytes. Step E6 builds the pages that a
site without entries needs. The build writes its pages from Python, as the
spec says since the correction after step E6.

Every file built here is built from invented files. The tests run offline.

Written by an AI builder session (Claude) in step E6. The correction after
step E6 added the tests of a register's note.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import pytest

from fleetrecord import build as site
from fleetrecord import chart as chart_module
from fleetrecord import sitedata
from fleetrecord.sitecheck import Node, check_site, expected_pages, read_page, resolve
from support import (
    COMPARISON,
    GOOD,
    INCIDENTS,
    LINE_CHART,
    OBSERVATORY,
    WATCH,
    change,
    copy_good,
    run_command,
)

PAGES_OF_STEP_E6 = [
    "about/index.html",
    "charts/example-incidents-by-month/index.html",
    "charts/example-observatory-by-month/index.html",
    "charts/index.html",
    "compare/index.html",
    "data/index.html",
    "data/record.json",
    "index.html",
    "registers/index.html",
    "report/index.html",
    "updates/index.html",
]
# Since the design step of 2026-12-01 each chart is drawn as four images:
# wide and small, light and dark.
IMAGES = sorted(
    f"{base}{variant}.svg"
    for base in (
        "charts/example-incidents-by-month/chart",
        "charts/example-observatory-by-month/chart",
        "compare/incidents-tied-to-ai-agents/example-incidents",
        "compare/incidents-tied-to-ai-agents/example-observatory",
    )
    for variant in ("", "-dark", "-small", "-small-dark")
)
# Since the design step the style stands in each page's head, and the site
# has a tab icon.
ICON = "icon.svg"
LINE_PAGE = "charts/example-incidents-by-month/index.html"


def files_of(folder: Path) -> dict[str, bytes]:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def text_of(folder: Path, name: str) -> str:
    return (folder / name).read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("built") / "preview"
    outcome = site.build(GOOD, out, preview=True)
    assert outcome.code == 0, outcome.lines
    return out


# Every page, from the data alone


@pytest.mark.parametrize("preview", [True, False])
def test_the_build_writes_every_page_of_step_e6_and_nothing_else(tmp_path: Path, preview: bool) -> None:
    outcome = site.build(GOOD, tmp_path / "out", preview=preview)
    assert outcome.code == 0, outcome.lines
    names = sorted(files_of(tmp_path / "out"))
    assert names == sorted([*PAGES_OF_STEP_E6, *IMAGES, ICON])
    assert expected_pages(sitedata.load(GOOD)) == PAGES_OF_STEP_E6


def test_the_build_reads_nothing_but_data_and_pages(tmp_path: Path) -> None:
    # A root that holds only `data/` and `pages/` builds the same bytes.
    alone = tmp_path / "alone"
    for folder in ("data", "pages"):
        shutil.copytree(GOOD / folder, alone / folder)
    assert site.build(alone, tmp_path / "a", preview=True).code == 0
    assert site.build(GOOD, tmp_path / "b", preview=True).code == 0
    assert files_of(tmp_path / "a") == files_of(tmp_path / "b")


def test_the_command_builds_with_the_network_blocked_and_checks_its_own_bytes(tmp_path: Path) -> None:
    ran = run_command("build", "--preview", "--check", "--out", str(tmp_path / "out"), "--root", str(GOOD))
    assert ran.returncode == 0, ran.stdout
    assert ran.stdout.splitlines() == [
        "build: wrote 28 files, a preview build",
        "build --check: a second build gave the same bytes in all 28 files",
    ]
    ran = run_command("sitecheck", str(tmp_path / "out"), "--root", str(GOOD))
    assert ran.returncode == 0, ran.stdout


def test_two_builds_from_the_same_files_give_the_same_bytes(tmp_path: Path) -> None:
    first = site.render(sitedata.load(GOOD), preview=True).files
    second = site.render(sitedata.load(GOOD), preview=True).files
    assert first == second
    site.build(GOOD, tmp_path / "a")
    site.build(GOOD, tmp_path / "b")
    assert files_of(tmp_path / "a") == files_of(tmp_path / "b")


def test_check_says_which_file_differs_on_a_second_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # A stand-in for a build that is not repeatable: each call writes a
    # different count of something into one file.
    calls = []
    real = site.render

    def changing(loaded, preview):
        rendered = real(loaded, preview)
        calls.append(1)
        rendered.files[ICON] += f"<!-- {len(calls)} -->\n"
        return rendered

    monkeypatch.setattr(site, "render", changing)
    outcome = site.build(GOOD, tmp_path / "out", preview=True, check=True)
    assert outcome.code == 1
    assert f"build --check: differs on a second build: {ICON}" in outcome.lines


# What the build refuses


def test_the_build_writes_over_nothing(tmp_path: Path) -> None:
    out = tmp_path / "out"
    out.mkdir()
    (out / "kept.txt").write_text("invented\n", encoding="utf-8")
    outcome = site.build(GOOD, out)
    assert outcome.code == 2
    assert (out / "kept.txt").read_text(encoding="utf-8") == "invented\n"
    assert sorted(files_of(out)) == ["kept.txt"]


@pytest.mark.parametrize("folder", ["data", "pages"])
def test_the_build_writes_nothing_inside_data_or_pages(tmp_path: Path, folder: str) -> None:
    root = copy_good(tmp_path)
    outcome = site.build(root, root / folder / "site")
    assert outcome.code == 2
    assert not (root / folder / "site").exists()


def test_a_release_build_runs_validate_release_first_and_writes_nothing_if_it_fails(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / COMPARISON).unlink()
    outcome = site.build(root, tmp_path / "release")
    assert outcome.code == 1
    assert outcome.lines == [
        "CK-52 data/comparisons/ -: a release needs at least one comparison, and there is none",
        "build: the files do not pass `validate --release`, so nothing was written",
    ]
    assert not (tmp_path / "release").exists()
    # A preview build does not ask what only a release needs.
    assert site.build(root, tmp_path / "preview", preview=True).code == 0


def test_a_build_from_files_the_validator_refuses_writes_nothing(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, LINE_CHART, 'form = "line"', 'form = "3d"')
    outcome = site.build(root, tmp_path / "preview", preview=True)
    assert outcome.code == 1
    assert outcome.lines[-1] == "build: the files do not pass `validate`, so nothing was written"
    assert not (tmp_path / "preview").exists()


def test_the_command_needs_a_folder_to_write(tmp_path: Path) -> None:
    assert run_command("build", "--root", str(GOOD)).returncode == 2


# A page text that does not exist


def test_with_no_page_texts_every_page_is_written_and_says_what_is_missing(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    shutil.rmtree(root / "pages")
    outcome = site.build(root, tmp_path / "preview", preview=True)
    assert outcome.code == 1
    assert outcome.lines == [
        "build: wrote 28 files, a preview build",
        "build: missing page text: the section `the-study` of pages/about.toml",
        "build: missing page text: the line `preview` of pages/notices.toml",
        "build: missing page text: the line `not_real_time` of pages/notices.toml",
        "build: missing page text: the line `not_security_advice` of pages/notices.toml",
        "build: missing page text: the line `no_attribution` of pages/notices.toml",
        "build: missing page text: the line `ai_help` of pages/notices.toml",
        "build: missing page text: pages/about.toml",
        "build: missing page text: pages/contribution-policy.toml",
        "build: missing page text: pages/updates.toml",
        "build: every page was written, and a page that needs a missing text says so in its place",
    ]
    names = sorted(files_of(tmp_path / "preview"))
    assert names == sorted([*PAGES_OF_STEP_E6, *IMAGES, ICON])
    about = text_of(tmp_path / "preview", "about/index.html")
    assert '<p class="missing">Missing text: pages/about.toml.</p>' in about
    # The site check refuses every page, for the standing lines and the banner.
    refusals = check_site(tmp_path / "preview", root)
    assert {refusal.check for refusal in refusals} == {"S-02", "S-08"}


def test_a_release_build_with_no_page_texts_is_written_and_exits_one(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    shutil.rmtree(root / "pages")
    outcome = site.build(root, tmp_path / "release")
    assert outcome.code == 1
    assert "build: missing page text: the line `preview` of pages/notices.toml" not in outcome.lines
    assert {refusal.check for refusal in check_site(tmp_path / "release", root)} == {"S-02"}


# What the pages hold


def test_text_from_a_file_is_escaped_on_every_page_and_in_every_image(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        LINE_CHART,
        'title = "Incidents listed by the Example Incident Register, by month"',
        'title = "Invented <script>alert(1)</script> & <b>title</b>"',
    )
    assert site.build(root, tmp_path / "out", preview=True).code == 0
    for name, data in files_of(tmp_path / "out").items():
        text = data.decode("utf-8")
        assert "<script>" not in text and "<b>" not in text, name
    page = text_of(tmp_path / "out", "charts/example-incidents-by-month/index.html")
    assert "Invented &lt;script&gt;alert(1)&lt;/script&gt; &amp; &lt;b&gt;title&lt;/b&gt;" in page
    assert check_site(tmp_path / "out", root) == []


def test_a_link_in_a_page_text_is_the_only_markup_it_holds() -> None:
    shown = site.paragraph("Invented: see [the about page](../about/index.html) and <b>this</b>.")
    assert shown == (
        '<p>Invented: see <a href="../about/index.html">the about page</a> and '
        "&lt;b&gt;this&lt;/b&gt;.</p>"
    )


def test_every_link_and_image_on_a_page_is_relative_and_names_a_file(built: Path) -> None:
    files = files_of(built)
    for name, data in files.items():
        if not name.endswith(".html"):
            continue
        page = read_page(name, data.decode("utf-8"))
        for node in page.root.walk():
            for attribute in ("href", "src"):
                value = node.attributes.get(attribute)
                if value is None or value.startswith("https://"):
                    continue
                assert not value.startswith("/"), (name, value)
                assert resolve(name, value) in files, (name, value)


def test_the_chart_page_marks_the_open_month_and_the_image_leaves_it_out(built: Path) -> None:
    page = text_of(built, "charts/example-incidents-by-month/index.html")
    assert (
        '<tr><th scope="row">2031-05</th><td class="count">1</td><td class="count">0</td>'
        "<td>no: the month was still open when the data was fetched</td></tr>"
    ) in page
    image = text_of(built, "charts/example-incidents-by-month/chart.svg")
    assert 'data-period="2031-05"' not in image
    assert image.count('data-period="2031-04"') == 2


def test_the_chart_page_gives_each_series_definition_above_its_table(built: Path) -> None:
    page = text_of(built, "charts/example-incidents-by-month/index.html")
    definition = page.index("<dd>Incidents that the register&#x27;s own editors tagged as involving an AI agent.</dd>")
    assert definition < page.index('<table class="counts">')


def test_the_compare_page_shows_both_counts_and_computes_nothing(built: Path) -> None:
    page = text_of(built, "compare/index.html")
    rows = re.findall(r'<tr><th scope="row">(2031-\d\d)</th>(.*?)</tr>', page)
    assert [period for period, _ in rows] == ["2031-01", "2031-02", "2031-03", "2031-04"]
    cells = {period: re.findall(r"<td[^>]*>(.*?)</td>", rest) for period, rest in rows}
    assert cells == {
        "2031-01": ["0", "1", "the registers differ"],
        "2031-02": ["2", "2", ""],
        "2031-03": ["1", "4", "the registers differ"],
        "2031-04": ["3", "3", ""],
    }
    # The two images, one beside the other, each its register's own.
    assert page.index("example-incidents.svg") < page.index("example-observatory.svg")


def test_the_registers_page_says_how_each_register_is_used(built: Path) -> None:
    page = text_of(built, "registers/index.html")
    assert page.count("<p>Used for data.</p>") == 2
    assert "<p>Left out at its own request, on 2031-05-10.</p>" in page


def test_the_download_holds_every_register_and_the_count_files_of_those_used_for_data(built: Path) -> None:
    record = json.loads(text_of(built, "data/record.json"))
    assert sorted(record) == ["last_changed", "name", "registers"]
    assert record["name"] == "Example Study" and record["last_changed"] is None
    by_key = {register["key"]: register for register in record["registers"]}
    assert sorted(by_key) == ["example-incidents", "example-observatory", "example-watch"]
    assert "count_files" not in by_key["example-watch"]
    (counts,) = by_key["example-incidents"]["count_files"]
    assert counts["file"] == "counts/example-incidents/2031-05-02.toml"
    assert counts["fetched"] == "2031-05-02" and counts["series"]["all"]["2031-03"] == 17
    assert by_key["example-incidents"]["credit"].startswith("Contains data from the Example Incident Register")


def test_the_home_page_says_what_the_study_is_from_the_about_page(built: Path) -> None:
    page = text_of(built, "index.html")
    assert "<p>Invented text: the Example Study charts counts that public registers publish.</p>" in page
    for _, target in site.NAVIGATION[1:]:
        assert f'<a href="{target}">' in page, target


def test_a_note_is_shown_wherever_its_chart_is(built: Path) -> None:
    note = "Invented note: the list counts an incident in the month its staff confirmed it, not the month it happened."
    for name in ("index.html", "charts/index.html", "charts/example-observatory-by-month/index.html"):
        assert note in text_of(built, name), name


# A register's note, which the correction after step E6 added. It is a line in
# the study's own words that every page naming the register shows beside its
# name, and the data download carries it as a field of the register's file.

REGISTER_NAMES = {
    INCIDENTS: "Example Incident Register",
    OBSERVATORY: "Example Observatory List",
    WATCH: "Example Watch List",
}
REGISTER_NOTES = {
    INCIDENTS: "Invented note on the incident register: it counts what its editors tag.",
    OBSERVATORY: "Invented note on the observatory list: its staff confirm each entry.",
    WATCH: "Invented note on the watch list: it asked to be left out.",
}

# The pages that name each register in a build of the good fixture. The home
# page names the register of its latest chart, which is the observatory's.
# The data page names the registers used for data. The registers page names
# every register.
NAMED_ON = {
    INCIDENTS: [
        "charts/index.html",
        "charts/example-incidents-by-month/index.html",
        "compare/index.html",
        "data/index.html",
        "registers/index.html",
    ],
    OBSERVATORY: [
        "charts/example-observatory-by-month/index.html",
        "charts/index.html",
        "compare/index.html",
        "data/index.html",
        "index.html",
        "registers/index.html",
    ],
    WATCH: ["registers/index.html"],
}


def give_note(root: Path, register: str, note: str) -> None:
    """Give a register's file in a copy of the good fixture a note, after its credit."""
    text = (root / register).read_text(encoding="utf-8")
    credit = next(line for line in text.splitlines() if line.startswith("credit = "))
    change(root, register, credit + "\n", credit + "\n" + f"note = {json.dumps(note)}\n")


def with_notes(folder: Path, registers: list[str]) -> tuple[Path, Path]:
    """A copy of the good fixture in which some registers have a note, and its preview build."""
    root = copy_good(folder)
    for register in registers:
        give_note(root, register, REGISTER_NOTES[register])
    out = folder / "preview"
    outcome = site.build(root, out, preview=True)
    assert outcome.code == 0, outcome.lines
    return root, out


def nearest_name_before(page: str, at: int) -> str | None:
    """The name of the register that the page names last before a place in it."""
    found = {name: page.rfind(name, 0, at) for name in REGISTER_NAMES.values()}
    found = {name: place for name, place in found.items() if place >= 0}
    return max(found, key=found.get) if found else None


@pytest.mark.parametrize("register", list(REGISTER_NOTES), ids=["incidents", "observatory", "watch"])
def test_a_registers_note_is_shown_beside_its_name_on_every_page_that_names_it(
    tmp_path: Path, register: str
) -> None:
    root, out = with_notes(tmp_path, [register])
    note = html.escape(REGISTER_NOTES[register], quote=True)
    pages = sorted(name for name in files_of(out) if name.endswith(".html"))
    shown_on = [name for name in pages if note in text_of(out, name)]
    assert shown_on == sorted(NAMED_ON[register])
    for name in shown_on:
        page = text_of(out, name)
        # Beside its name: the register the page names last before the note
        # is the register whose note it is. Each register's note is shown once
        # for each place the page names it with its counts or its licence.
        for at in (found.start() for found in re.finditer(re.escape(note), page)):
            assert nearest_name_before(page, at) == REGISTER_NAMES[register], (name, at)
        assert f'<p class="note register-note">{note}</p>' in page, name
    # A page that names no register shows no register's note.
    for name in ("about/index.html", "report/index.html", "updates/index.html"):
        assert note not in text_of(out, name), name
    # The site check passes the pages that carry the note.
    assert check_site(out, root) == []


def test_the_registers_page_shows_each_note_under_the_registers_name(tmp_path: Path) -> None:
    _, out = with_notes(tmp_path, list(REGISTER_NOTES))
    page = text_of(out, "registers/index.html")
    for register, name in REGISTER_NAMES.items():
        note = html.escape(REGISTER_NOTES[register], quote=True)
        assert re.search(
            rf'<h2><a href="[^"]+">{re.escape(name)}</a></h2>\n<p class="note register-note">{re.escape(note)}</p>',
            page,
        ), name


def test_the_data_page_shows_the_note_of_each_register_used_for_data(tmp_path: Path) -> None:
    _, out = with_notes(tmp_path, list(REGISTER_NOTES))
    page = text_of(out, "data/index.html")
    for register in (INCIDENTS, OBSERVATORY):
        note = html.escape(REGISTER_NOTES[register], quote=True)
        assert page.count(note) == 1, register
        item = re.search(rf"<li>{re.escape(REGISTER_NAMES[register])}: (.*?)</li>", page, flags=re.DOTALL)
        assert item and note in item.group(1), register
    # The data page names only the registers used for data.
    assert REGISTER_NAMES[WATCH] not in page
    assert html.escape(REGISTER_NOTES[WATCH], quote=True) not in page


def test_the_download_carries_a_registers_note_as_a_field_of_its_file(tmp_path: Path) -> None:
    _, out = with_notes(tmp_path, [INCIDENTS, WATCH])
    record = json.loads(text_of(out, "data/record.json"))
    by_key = {register["key"]: register for register in record["registers"]}
    assert by_key["example-incidents"]["note"] == REGISTER_NOTES[INCIDENTS]
    assert by_key["example-watch"]["note"] == REGISTER_NOTES[WATCH]
    # A register whose file gives no note has none in the download.
    assert "note" not in by_key["example-observatory"]


def test_a_note_changes_only_the_pages_that_name_its_register(tmp_path: Path) -> None:
    # The left-out register is named on the registers page alone. With a note,
    # that page and the download change, and every other file is the same.
    _, out = with_notes(tmp_path / "with", [WATCH])
    without = tmp_path / "without"
    assert site.build(GOOD, without, preview=True).code == 0
    first, second = files_of(without), files_of(out)
    assert sorted(first) == sorted(second)
    assert sorted(name for name in first if first[name] != second[name]) == [
        "data/record.json",
        "registers/index.html",
    ]


def test_a_registers_note_is_escaped(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    give_note(root, INCIDENTS, "Invented <b>note</b> & <script>x</script>")
    assert site.build(root, tmp_path / "out", preview=True).code == 0
    for name, data in files_of(tmp_path / "out").items():
        if name == "data/record.json":
            # The download is JSON, not markup. It holds the note as written.
            assert json.loads(data)["registers"][0]["note"] == "Invented <b>note</b> & <script>x</script>"
            continue
        text = data.decode("utf-8")
        assert "<b>" not in text and "<script>" not in text, name
    page = text_of(tmp_path / "out", "registers/index.html")
    assert "Invented &lt;b&gt;note&lt;/b&gt; &amp; &lt;script&gt;x&lt;/script&gt;" in page


# The licences, since step E7
#
# The owner decided open question 2 on 2026-11-25: "CC BY 4.0 for the study's
# own words. Each chart and table says its counts stay under their register's
# licence."


def test_beside_every_chart_and_table_the_counts_stay_under_the_registers_licence(built: Path) -> None:
    site_data = sitedata.load(GOOD)
    # Since the design step of 2026-12-01 the page of charts shows each chart's
    # image in its card, with the credit beside it.
    pages = [
        "index.html",
        "charts/index.html",
        "compare/index.html",
        *(site.chart_page(one.key) for one in site_data.charts),
    ]
    for name in pages:
        page = read_page(name, text_of(built, name))
        credits = [node for node in page.root.walk() if "credit" in node.classes()]
        assert credits, name
        for node in credits:
            said = [one for one in node.walk() if "counts-licence" in one.classes()]
            assert len(said) == 1, name
            assert said[0].text().startswith(site.COUNTS_LICENCE), name
    # On a chart's page the credit stands above the table of counts.
    chart = text_of(built, site.chart_page("example-incidents-by-month"))
    assert chart.index('class="counts-licence"') < chart.index('<table class="counts">')


# The change notice, for the quiet launch
#
# Asked "Before the first push, lawyer first or a quiet launch?", the owner
# answered "Quiet launch" on 2026-11-29. The option, as offered, had a builder
# add one line beside each chart: "Counted by month by this study from the
# register's data".


def test_the_change_notice_is_the_owners_line_and_one_line_holds_it_for_pages_images_and_email() -> None:
    assert site.COUNTED == "Counted by month by this study from the register's data."
    assert site.COUNTED is chart_module.COUNTED


def test_beside_every_chart_and_table_the_credit_says_this_study_counted_the_data_by_month(built: Path) -> None:
    site_data = sitedata.load(GOOD)
    credits_by_page = {
        "index.html": 1,
        "charts/index.html": len(site_data.charts),
        "compare/index.html": sum(len(one.items) for one in site_data.comparisons),
        **{site.chart_page(one.key): 1 for one in site_data.charts},
    }
    register_credits = {register.credit for register in site_data.registers}
    for name, wanted in credits_by_page.items():
        page = read_page(name, text_of(built, name))
        credits = [node for node in page.root.walk() if "credit" in node.classes()]
        assert len(credits) == wanted, name
        for node in credits:
            paragraphs = [child for child in node.children if not isinstance(child, str) and child.tag == "p"]
            counted = [one for one in paragraphs if "counted" in one.classes()]
            assert [one.text() for one in counted] == [site.COUNTED], name
            # It stands after the register's credit, and before the sentence
            # on the counts' licence.
            place = paragraphs.index(counted[0])
            assert paragraphs[place - 1].text() in register_credits, name
            assert "counts-licence" in paragraphs[place + 1].classes(), name
    # On a chart's page it stands beside the chart, and above the table of counts.
    chart = text_of(built, site.chart_page("example-incidents-by-month"))
    assert chart.index('<figure class="chart">') < chart.index('class="counted"') < chart.index('<table class="counts">')
    # The comparison's table of counts has it above it, once for each register.
    compare = text_of(built, "compare/index.html")
    assert compare.count('class="counted"') == credits_by_page["compare/index.html"]
    assert compare.rindex('class="counted"') < compare.index('<table class="comparison">')


def test_the_sentence_on_the_date_of_the_data_says_what_each_count_is_and_agrees_with_the_change_notice(
    built: Path,
) -> None:
    # Until the quiet launch the sentence began "Each count is the register's
    # own count for that month". Beside the change notice that read as if the
    # register had made the count. It now says what the spec calls a count:
    # the number of items one register lists in one period.
    counts = sitedata.load(GOOD).latest("example-incidents")
    assert site.fetched_words(counts) == (
        "Each count is the number of items the register lists for that month, as the register "
        "stood on 2031-05-02, the day the data was fetched. The last complete month is 2031-04."
    )
    for name, data in files_of(built).items():
        text = data.decode("utf-8")
        assert "own count" not in text, name
    for name in ("index.html", "compare/index.html", site.chart_page("example-incidents-by-month")):
        assert "Each count is the number of items the register lists for that month" in text_of(built, name)


def test_every_image_the_build_draws_carries_the_change_notice_after_the_credit(built: Path) -> None:
    by_key = {register.key: register for register in sitedata.load(GOOD).registers}
    for name in IMAGES:
        root = ElementTree.fromstring((built / name).read_bytes())
        lines = [
            "".join(node.itertext())
            for node in root.iter()
            if isinstance(node.tag, str) and node.tag.rsplit("}", 1)[-1] == "text"
        ]
        assert lines.count(site.COUNTED) == 1, name
        place = lines.index(site.COUNTED)
        # The credit stands on the lines before it, and the register's address
        # on the line after it, at the foot of the image.
        register = next(one for key, one in by_key.items() if one.url == lines[place + 1])
        assert " ".join(lines[:place]).endswith(register.credit), name
        assert place + 1 == len(lines) - 1, name


def test_the_data_page_says_the_studys_own_words_are_under_cc_by_4_0(built: Path) -> None:
    page = text_of(built, "data/index.html")
    assert (
        '<p class="study-licence">The study\'s own words are under the '
        f'<a href="{site.STUDY_LICENCE_URL}">CC BY 4.0 licence</a> (Creative Commons Attribution 4.0).</p>'
    ).replace("'", "&#x27;", 1) in page
    assert "Each register&#x27;s counts stay under that register&#x27;s own licence, not the study&#x27;s:" in page


def data_page_items(page_text: str) -> dict[str, Node]:
    """Each item of the data page's list of licences, by the name of its register."""
    page = read_page("data/index.html", page_text)
    names = {register.name for register in sitedata.load(GOOD).registers}
    items = {}
    for node in page.root.walk():
        if node.tag != "li" or not node.children or not isinstance(node.children[0], str):
            continue
        name = node.children[0].removesuffix(": ")
        if name in names:
            items[name] = node
    return items


def test_the_data_page_says_after_each_registers_licence_that_this_study_counted_the_data_by_month(
    built: Path,
) -> None:
    # On 2026-12-01 the line of the quiet launch, "Counted by month by this
    # study from the register's data.", was added to the data page, as on
    # the other pages. The data page names each register used for data, with
    # the licence its counts stay under. The line stands once in each item,
    # as the last thing in it.
    page_text = text_of(built, "data/index.html")
    used = [register.name for register in sitedata.load(GOOD).registers if register.content["use"] == "data"]
    items = data_page_items(page_text)
    assert sorted(items) == sorted(used)
    for name, node in items.items():
        parts = [child for child in node.children if not isinstance(child, str)]
        counted = [one for one in parts if "counted" in one.classes()]
        assert [one.text() for one in counted] == [site.COUNTED], name
        assert parts[-1] is counted[0], name
        # The licence stands before it.
        assert parts[0].tag == "a", name
    assert page_text.count('class="counted"') == len(used)


def test_on_the_data_page_the_line_stands_after_a_registers_note(tmp_path: Path) -> None:
    _, out = with_notes(tmp_path, list(REGISTER_NOTES))
    items = data_page_items(text_of(out, "data/index.html"))
    for register in (INCIDENTS, OBSERVATORY):
        node = items[REGISTER_NAMES[register]]
        parts = [child for child in node.children if not isinstance(child, str)]
        assert [one.classes() for one in parts[1:]] == [["note", "register-note"], ["counted"]], register
        assert parts[1].text() == REGISTER_NOTES[register], register
        assert parts[2].text() == site.COUNTED, register


def test_the_report_page_names_the_contact_as_missing_until_the_owner_chooses_it(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    path = root / "pages" / "contribution-policy.toml"
    text = path.read_text(encoding="utf-8")
    path.write_text(text[: text.index('[[sections]]\nid = "contact"')], encoding="utf-8", newline="\n")
    outcome = site.build(root, tmp_path / "out", preview=True)
    assert outcome.code == 1
    assert outcome.lines[1:] == [
        "build: missing page text: the section `contact` of pages/contribution-policy.toml",
        "build: every page was written, and a page that needs a missing text says so in its place",
    ]
    page = text_of(tmp_path / "out", "report/index.html")
    assert (
        '<p class="missing">Missing text: the section `contact` of pages/contribution-policy.toml.</p>'
    ) in page
    # The other sections stand as they were, and the site checks refuse nothing.
    assert '<section id="corrections">' in page
    assert check_site(tmp_path / "out", root) == []


# The design step of 2026-12-01
#
# Asked "Start a design step for a modern look and Google's web guidance?",
# with the options "Start the design step" and "Not now", the owner answered
# "Start the design step" on 2026-12-01. The option, as offered: a builder
# makes the modern look real and closes Google's gaps: the new style with dark
# mode; chart images that read well on phones; chart pictures in the cards; a
# description for every page, a fixed home title, a tab icon and preview-card
# tags. These tests hold each part. The words of every description are words
# the site already holds, and each comment says where they come from.

# Each page's description in a build of the good fixture.
DESCRIPTIONS = {
    # The paragraphs of the about page's section `the-study`, which the home
    # page shows above everything else.
    "index.html": (
        "Invented text: the Example Study charts counts that public registers publish. "
        "Invented text: each count is one register's count, and the study keeps none of its own."
    ),
    # The page's heading, then each chart's title.
    "charts/index.html": (
        "Charts: Incidents listed by the Example Incident Register, by month. "
        "Agent-led incidents listed by the Example Observatory List, by month."
    ),
    # The chart's title, then the register's note where its file gives one,
    # then the first words of its credit. No register of the good fixture
    # gives a note.
    "charts/example-incidents-by-month/index.html": (
        "Incidents listed by the Example Incident Register, by month. "
        "Counts from the Example Incident Register, published by Example Institute."
    ),
    "charts/example-observatory-by-month/index.html": (
        "Agent-led incidents listed by the Example Observatory List, by month. "
        "Counts from the Example Observatory List, published by Example Observatory."
    ),
    # The page's heading, then each comparison's title.
    "compare/index.html": (
        "Where the registers disagree: Incidents that two registers tie to AI agents, by month."
    ),
    # The page's heading, then each register's name.
    "registers/index.html": (
        "Registers: Example Incident Register, Example Observatory List, Example Watch List."
    ),
    # The page's first paragraph.
    "data/index.html": (
        "The download holds every register's file, with its credit, and the count files of "
        "every register used for data."
    ),
    # A fixed page text's title, then the first paragraph of its first section.
    "about/index.html": (
        "About the Example Study: Invented text: the Example Study charts counts that public "
        "registers publish."
    ),
    "report/index.html": (
        "How to report or correct: Invented text: the study takes corrections to what it says, "
        "and takes no first-hand reports."
    ),
    "updates/index.html": "Updates: Invented text: there is no email sign-up yet.",
}

ALL_IMAGES = sorted(
    path
    for drawn in (
        site.chart_images("example-incidents-by-month"),
        site.chart_images("example-observatory-by-month"),
        site.compare_images("incidents-tied-to-ai-agents", "example-incidents"),
        site.compare_images("incidents-tied-to-ai-agents", "example-observatory"),
    )
    for path in drawn.paths()
)


def html_pages(folder: Path) -> dict[str, Node]:
    return {
        name: read_page(name, data.decode("utf-8")).root
        for name, data in files_of(folder).items()
        if name.endswith(".html")
    }


def head_of(root: Node) -> Node:
    (head,) = root.find("head")
    return head


def meta(head: Node, attribute: str, key: str) -> list[str]:
    return [
        node.attributes.get("content") or ""
        for node in head.find("meta")
        if node.attributes.get(attribute) == key
    ]


def test_the_build_draws_four_images_of_each_chart_and_writes_the_icon(built: Path) -> None:
    names = files_of(built)
    assert sorted(name for name in names if name.endswith(".svg")) == sorted([*ALL_IMAGES, ICON])
    assert ALL_IMAGES == IMAGES
    # The style stands in each page's head, so there is no style sheet file.
    assert not [name for name in names if name.endswith(".css")]


def test_every_page_has_one_description_in_words_the_site_already_holds(built: Path) -> None:
    pages = html_pages(built)
    assert sorted(pages) == sorted(DESCRIPTIONS)
    for name, root in pages.items():
        assert meta(head_of(root), "name", "description") == [DESCRIPTIONS[name]], name
    # No two pages share a description.
    assert len(set(DESCRIPTIONS.values())) == len(DESCRIPTIONS)


def test_a_chart_pages_description_gives_its_registers_note_before_the_credit(tmp_path: Path) -> None:
    # Added after the design step, on the owner's word: a register's note,
    # such as that a register is not about AI, stands in the description of
    # its chart's page. It comes before the credit, so that a search result
    # that cuts the description short still says it. The page shows the note
    # beside the register's name, so its words are words the page shows.
    root, out = with_notes(tmp_path, [INCIDENTS, OBSERVATORY])
    noted = {
        "charts/example-incidents-by-month/index.html": INCIDENTS,
        "charts/example-observatory-by-month/index.html": OBSERVATORY,
    }
    for name, root_node in html_pages(out).items():
        head = head_of(root_node)
        if name in noted:
            title, credit = DESCRIPTIONS[name].split(". Counts from the ")
            expected = f"{title}. {REGISTER_NOTES[noted[name]]} Counts from the {credit}"
            assert REGISTER_NOTES[noted[name]] in text_of(out, name), name
        else:
            # Every other page's description is as it was.
            expected = DESCRIPTIONS[name]
        assert meta(head, "name", "description") == [expected], name
        assert meta(head, "property", "og:description") == [expected], name
        assert meta(head, "name", "twitter:description") == [expected], name
    assert check_site(out, root) == []


def test_a_description_gives_a_links_words_and_not_its_address(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        "pages/updates.toml",
        'paragraphs = ["Invented text: there is no email sign-up yet."]',
        'paragraphs = ["Invented text: see [the about page](../about/index.html)  for more."]',
    )
    assert site.build(root, tmp_path / "out", preview=True).code == 0
    head = head_of(read_page("updates/index.html", text_of(tmp_path / "out", "updates/index.html")).root)
    assert meta(head, "name", "description") == ["Updates: Invented text: see the about page for more."]


def test_the_home_pages_title_gives_the_name_once_and_every_other_page_its_own_title_first(built: Path) -> None:
    for name, root in html_pages(built).items():
        (title,) = head_of(root).find("title")
        (heading,) = root.find("h1")
        if name == "index.html":
            # Until the design step the home page's title gave the name twice:
            # its heading, which is the name, then the name.
            assert title.text() == heading.text() == "Example Study"
        else:
            assert title.text() == f"{heading.text()} | Example Study", name


def test_every_page_carries_the_preview_card_tags_with_its_title_and_description(built: Path) -> None:
    for name, root in html_pages(built).items():
        head = head_of(root)
        (title,) = head.find("title")
        description = DESCRIPTIONS[name]
        assert meta(head, "property", "og:title") == [title.text()], name
        assert meta(head, "property", "og:description") == [description], name
        assert meta(head, "property", "og:type") == ["website"], name
        assert meta(head, "name", "twitter:card") == ["summary"], name
        assert meta(head, "name", "twitter:title") == [title.text()], name
        assert meta(head, "name", "twitter:description") == [description], name
        # No card has an image: the standard library draws no text into a
        # PNG, and a picture of counts without its credit would break S-09.
        assert meta(head, "property", "og:image") == [] and meta(head, "name", "twitter:image") == [], name
        # The good fixture's record file gives no `site_url`, so no card
        # gives an address.
        assert meta(head, "property", "og:url") == [], name


def test_with_a_site_url_each_card_gives_the_pages_full_address_as_the_email_does(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, "data/record.toml", 'owner = "example-owner"\n', 'owner = "example-owner"\nsite_url = "https://study.example/"\n')
    assert site.build(root, tmp_path / "out", preview=True).code == 0
    addresses = {
        name: meta(head_of(node), "property", "og:url") for name, node in html_pages(tmp_path / "out").items()
    }
    assert addresses == {
        "index.html": ["https://study.example/"],
        "about/index.html": ["https://study.example/about/"],
        "charts/index.html": ["https://study.example/charts/"],
        "charts/example-incidents-by-month/index.html": ["https://study.example/charts/example-incidents-by-month/"],
        "charts/example-observatory-by-month/index.html": ["https://study.example/charts/example-observatory-by-month/"],
        "compare/index.html": ["https://study.example/compare/"],
        "data/index.html": ["https://study.example/data/"],
        "registers/index.html": ["https://study.example/registers/"],
        "report/index.html": ["https://study.example/report/"],
        "updates/index.html": ["https://study.example/updates/"],
    }
    # A chart's card address is the address the email gives for its page.
    from fleetrecord import mail

    assert addresses["charts/example-incidents-by-month/index.html"] == [
        mail.chart_page_address("example-incidents-by-month", "https://study.example/")
    ]
    assert check_site(tmp_path / "out", root) == []


def test_every_page_links_the_tab_icon_a_still_image_of_the_site(built: Path) -> None:
    for name, root in html_pages(built).items():
        icons = [node for node in head_of(root).find("link") if node.attributes.get("rel") == "icon"]
        assert len(icons) == 1, name
        assert icons[0].attributes.get("type") == "image/svg+xml"
        assert resolve(name, icons[0].attributes["href"]) == site.ICON, name
    icon = ElementTree.fromstring((built / site.ICON).read_bytes())
    assert {node.tag.rsplit("}", 1)[-1] for node in icon.iter()} == {"svg", "rect"}
    for node in icon.iter():
        for value in node.attrib.values():
            assert "url(" not in value and "//" not in value
    assert check_site(built, GOOD) == []


def pictures(root: Node) -> list[Node]:
    return root.find("picture")


def sources_of(picture: Node) -> list[tuple[str | None, str | None]]:
    return [(node.attributes.get("media"), node.attributes.get("srcset")) for node in picture.find("source")]


def test_a_charts_page_shows_the_small_image_on_a_narrow_screen_and_the_dark_one_in_a_dark_scheme(built: Path) -> None:
    root = read_page(LINE_PAGE, text_of(built, LINE_PAGE)).root
    (picture,) = pictures(root)
    assert sources_of(picture) == [
        ("(max-width: 40em) and (prefers-color-scheme: dark)", "../../charts/example-incidents-by-month/chart-small-dark.svg"),
        ("(max-width: 40em)", "../../charts/example-incidents-by-month/chart-small.svg"),
        ("(prefers-color-scheme: dark)", "../../charts/example-incidents-by-month/chart-dark.svg"),
    ]
    (image,) = picture.find("img")
    assert image.attributes["src"] == "../../charts/example-incidents-by-month/chart.svg"
    # Each choice gives its own image's size, so the page keeps its place.
    for node in [*picture.find("source"), image]:
        target = resolve(LINE_PAGE, node.attributes.get("srcset") or node.attributes.get("src"))
        width, height = chart_module.size_of(text_of(built, target))
        assert (node.attributes["width"], node.attributes["height"]) == (str(width), str(height))


def test_the_page_of_charts_shows_each_charts_small_image_in_its_card_linked_to_its_page(built: Path) -> None:
    root = read_page("charts/index.html", text_of(built, "charts/index.html")).root
    (listed,) = [node for node in root.find("ul") if "charts" in node.classes()]
    cards = [node for node in listed.children if isinstance(node, Node) and node.tag == "li"]
    loaded = sitedata.load(GOOD)
    assert len(cards) == len(loaded.charts) == 2
    for card, one in zip(cards, loaded.charts):
        (thumb,) = [node for node in card.find("a") if "thumb" in node.classes()]
        assert thumb.attributes["href"] == f"{one.key}/index.html"
        (picture,) = pictures(thumb)
        drawn = site.chart_images(one.key)
        assert [(media, resolve("charts/index.html", path)) for media, path in sources_of(picture)] == [
            ("(prefers-color-scheme: dark)", drawn.small_dark)
        ]
        (image,) = picture.find("img")
        assert resolve("charts/index.html", image.attributes["src"]) == drawn.small
        assert image.attributes["alt"] == f"Chart: {one.title}."
        # The image shows the register's counts, so the card carries the
        # register's credit beside it, with the line of the quiet launch.
        (credit,) = [node for node in card.walk() if "credit" in node.classes()]
        assert one.register.credit in credit.text()
        assert site.COUNTED in credit.text()
        assert f"Register: {one.register.name}. Data fetched on {one.counts.fetched}." in card.text()


def test_every_dark_or_small_image_has_the_marks_and_the_text_of_its_wide_light_one(built: Path) -> None:
    def marks(name: str) -> list[tuple[str | None, ...]]:
        root = ElementTree.fromstring((built / name).read_bytes())
        return [
            (node.get("data-period"), node.get("data-series"), node.get("data-count"))
            for node in root.iter()
            if node.get("data-period")
        ]

    def words(name: str) -> list[str]:
        root = ElementTree.fromstring((built / name).read_bytes())
        return [
            "".join(node.itertext())
            for node in root.iter()
            if node.tag.rsplit("}", 1)[-1] == "text" and not node.get("text-anchor")
        ]

    for drawn in (
        site.chart_images("example-incidents-by-month"),
        site.chart_images("example-observatory-by-month"),
        site.compare_images("incidents-tied-to-ai-agents", "example-incidents"),
        site.compare_images("incidents-tied-to-ai-agents", "example-observatory"),
    ):
        for other in (drawn.wide_dark, drawn.small, drawn.small_dark):
            assert marks(other) == marks(drawn.wide) != [], other
            assert words(other) == words(drawn.wide), other
        assert chart_module.size_of(text_of(built, drawn.small))[0] == chart_module.SMALL


def test_the_home_page_shows_its_parts_as_a_grid_of_cards_with_the_same_words(built: Path) -> None:
    root = read_page("index.html", text_of(built, "index.html")).root
    (parts,) = [node for node in root.find("ul") if "parts" in node.classes()]
    links = [(node.text(), node.attributes["href"]) for node in parts.find("a")]
    assert links == [(words, target) for words, target in site.NAVIGATION[1:]]


# The style sheet


def css_colours(block: str) -> dict[str, str]:
    return dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-f]{6})", block))


def test_the_style_sheet_loads_nothing_hides_nothing_and_has_a_dark_scheme(built: Path) -> None:
    css = site.STYLESHEET
    lowered = css.lower()
    # No font, image or other style sheet from anywhere, and nothing that
    # moves.
    for word in ("url(", "@import", "@font-face", "http", "//", "expression(", "behavior", "@keyframes", "animation", "transition"):
        assert word not in lowered, word
    # No comment: a comment could hold words that no reader sees.
    assert "/*" not in css
    # A dark scheme of its own, chosen by the reader's system.
    assert lowered.count("@media (prefers-color-scheme: dark)") == 1
    assert "color-scheme: light dark;" in css
    assert check_site(built, GOOD) == []


def contrast(one: str, two: str) -> float:
    def luminance(colour: str) -> float:
        parts = [int(colour[place : place + 2], 16) / 255 for place in (1, 3, 5)]
        linear = [part / 12.92 if part <= 0.03928 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    high, low = sorted((luminance(one), luminance(two)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_every_text_colour_of_the_style_sheet_stands_out_from_its_background(scheme: str) -> None:
    light_part, dark_part = site.STYLESHEET.split("@media (prefers-color-scheme: dark)", 1)
    colours = css_colours(light_part)
    if scheme == "dark":
        colours = {**colours, **css_colours(dark_part.split("\n}\n", 1)[0])}
    pairs = [
        ("ink", "bg"), ("ink", "surface"), ("ink", "chart"), ("ink", "note-soft"), ("ink", "accent-soft"),
        ("ink-2", "bg"), ("ink-2", "surface"), ("ink-2", "accent-soft"),
        ("ink-3", "bg"), ("ink-3", "surface"),
        ("accent", "bg"), ("accent", "surface"), ("accent", "chart"), ("accent", "note-soft"),
        ("surface", "ink"), ("missing-ink", "missing"),
    ]
    for text, background in pairs:
        assert contrast(colours[text], colours[background]) >= 4.5, (scheme, text, background)
    # Behind a chart stands the chart's own surface, so the image sits flush.
    look = chart_module.DARK if scheme == "dark" else chart_module.LIGHT
    assert colours["chart"] == look.surface


def test_every_page_carries_the_one_style_sheet_in_its_head_and_reads_without_it(built: Path) -> None:
    # Every look comes from the one style sheet, which stands in a `style`
    # element in each page's head. A PageSpeed Insights run on the live site
    # found that a separate file held up the first drawing of each page. No
    # element holds a style of its own, so a page without the style sheet is
    # plain HTML in its order.
    for name, root in html_pages(built).items():
        styles = root.find("style")
        assert len(styles) == 1 and styles[0] in head_of(root).children, name
        assert styles[0].text() == " ".join(site.STYLESHEET.split()), name
        assert not [node for node in root.walk() if "style" in node.attributes], name
        assert not root.find("script"), name
        assert not [node for node in root.find("link") if node.attributes.get("rel") == "stylesheet"], name
    # The style is the build's own text, written as it stands, with no
    # markup of its own to close the element early.
    assert "</" not in site.STYLESHEET and "<" not in site.STYLESHEET
