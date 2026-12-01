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
IMAGES = [
    "charts/example-incidents-by-month/chart.svg",
    "charts/example-observatory-by-month/chart.svg",
    "compare/incidents-tied-to-ai-agents/example-incidents.svg",
    "compare/incidents-tied-to-ai-agents/example-observatory.svg",
]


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
    assert names == sorted([*PAGES_OF_STEP_E6, *IMAGES, "style.css"])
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
        "build: wrote 16 files, a preview build",
        "build --check: a second build gave the same bytes in all 16 files",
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
        rendered.files["style.css"] += f"/* {len(calls)} */\n"
        return rendered

    monkeypatch.setattr(site, "render", changing)
    outcome = site.build(GOOD, tmp_path / "out", preview=True, check=True)
    assert outcome.code == 1
    assert "build --check: differs on a second build: style.css" in outcome.lines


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
        "build: wrote 16 files, a preview build",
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
    assert names == sorted([*PAGES_OF_STEP_E6, *IMAGES, "style.css"])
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
    pages = ["index.html", "compare/index.html", *(site.chart_page(one.key) for one in site_data.charts)]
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
