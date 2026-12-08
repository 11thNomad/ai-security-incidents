"""Check the chart files, the comparison files, their checks, and the chart writer.

`SPEC.md`, "Charts and the page where the registers disagree", gives the
formats of a chart file and of a comparison file, and what the build makes of
them. Step E6 built four checks of them: CK-51, CK-52, CK-53 and CK-55, and
taught CK-28 the register they name. These tests work on copies of the good
fixture, whose charts and comparison are invented.

Written by an AI builder session (Claude) in step E6.
"""

from __future__ import annotations

import datetime
import re
import shutil
import tomllib
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import pytest

from fleetrecord import chart, formats, sitedata
from fleetrecord.validator import validate
from support import (
    BARS_CHART,
    COMPARISON,
    GOOD,
    INCIDENT_COUNTS,
    INCIDENTS,
    LINE_CHART,
    OBSERVATORY,
    WATCH,
    change,
    copy_good,
    refused,
    write,
)
from test_spec import toml_blocks
from test_spec import read as read_document


def lines(root: Path, release: bool = False) -> list[str]:
    return [refusal.line() for refusal in validate(root, release=release).refusals]


# The fixture holds the spec's own invented chart and comparison


def test_the_fixtures_chart_and_comparison_are_the_ones_the_spec_gives() -> None:
    blocks = [
        tomllib.loads(block)
        for block in toml_blocks(read_document("SPEC.md"))
        if block.startswith("# Invented example.\nkey = ")
    ]
    by_kind = {block["kind"]: block for block in blocks if block["kind"] in ("chart", "comparison")}
    for kind, path in (("chart", LINE_CHART), ("comparison", COMPARISON)):
        fixture = tomllib.loads((GOOD / path).read_text(encoding="utf-8"))
        assert fixture == by_kind[kind], kind


def test_every_field_of_the_two_formats_is_the_spec_tables() -> None:
    assert set(formats.CHART.table.fields) == {"key", "kind", "form", "title", "register", "series", "note"}
    assert set(formats.COMPARISON.table.fields) == {"key", "kind", "title", "note", "series"}
    assert set(formats.PAGE.table.fields) == {"title", "sections"}
    assert formats.FORMS == ("line", "bars")


# CK-55 charts-flat


@pytest.mark.parametrize("form", ["3d", "bars-3d", "pie", "Line", ""])
def test_a_chart_whose_form_is_not_line_or_bars_is_refused(tmp_path: Path, form: str) -> None:
    root = copy_good(tmp_path)
    change(root, BARS_CHART, 'form = "bars"', f'form = "{form}"')
    assert lines(root) == [f"CK-55 {BARS_CHART} form: is not one of `line`, `bars`"]


def test_a_chart_with_no_form_is_refused_by_ck_55(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, BARS_CHART, 'form = "bars"\n', "")
    assert lines(root) == [f"CK-55 {BARS_CHART} form: required field is missing"]


def test_a_form_that_is_not_a_string_is_refused_by_ck_55(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, BARS_CHART, 'form = "bars"', "form = 3")
    assert lines(root) == [f"CK-55 {BARS_CHART} form: is not a string"]


# CK-53 chart-one-register


def test_a_chart_that_names_two_registers_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        LINE_CHART,
        'register = "example-incidents"',
        'register = ["example-incidents", "example-observatory"]',
    )
    assert lines(root) == [f"CK-53 {LINE_CHART} register: names 2 where one is wanted"]


def test_a_chart_on_a_register_not_used_for_data_is_refused_once(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, LINE_CHART, 'register = "example-incidents"', 'register = "example-watch"')
    assert lines(root) == [
        f"CK-53 {LINE_CHART} register: names a register whose `use` is `left_out`: a chart "
        f"draws only on a register used for data"
    ]


def test_a_chart_on_a_series_its_register_does_not_define_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, BARS_CHART, 'series = ["agent-led"]', 'series = ["agent-led", "all"]')
    assert lines(root) == [
        f'CK-53 {BARS_CHART} series[2]: names the series "all", which the register\'s file does '
        f"not define"
    ]


def test_a_chart_on_a_register_with_no_file_is_refused_by_ck_28(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, LINE_CHART, 'register = "example-incidents"', 'register = "example-archive"')
    assert lines(root) == [
        f'CK-28 {LINE_CHART} register: names the register "example-archive", which '
        f"`data/registers/` does not list"
    ]


def test_a_chart_with_no_series_is_refused_by_the_schema(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, BARS_CHART, 'series = ["agent-led"]', "series = []")
    assert lines(root) == [f"CK-27 {BARS_CHART} series: holds 0 items, and it holds 1 or more"]


def test_a_chart_file_whose_name_is_not_its_key_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, BARS_CHART, 'key = "example-observatory-by-month"', 'key = "another"')
    assert lines(root) == [f"CK-27 {BARS_CHART} key: the file's name is not this value followed by `.toml`"]


@pytest.mark.parametrize(
    "which, field",
    [("line chart", "title"), ("bars chart", "note"), ("comparison", "title")],
)
def test_an_empty_chart_title_chart_note_or_comparison_title_is_refused_by_ck_27(
    tmp_path: Path, which: str, field: str
) -> None:
    # Step E6 built this reading, and the correction after step E7 wrote it
    # into CK-27's row. An empty note of a comparison is CK-51's, as above.
    file = {"line chart": LINE_CHART, "bars chart": BARS_CHART, "comparison": COMPARISON}[which]
    root = copy_good(tmp_path)
    text = (root / file).read_text(encoding="utf-8")
    (root / file).write_text(
        re.sub(rf"^{field} = .*$", f'{field} = " "', text, count=1, flags=re.MULTILINE),
        encoding="utf-8",
    )
    assert lines(root) == [f"CK-27 {file} {field}: is empty"]


# CK-51 comparison-has-two

SECOND ='\n[[series]]\nregister = "example-observatory"\nseries = "agent-led"\n'


def test_a_comparison_with_no_note_is_refused_by_ck_51(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    text = (root / COMPARISON).read_text(encoding="utf-8")
    (root / COMPARISON).write_text(re.sub(r"note = .*\n", "", text), encoding="utf-8")
    assert lines(root) == [f"CK-51 {COMPARISON} note: required field is missing"]


def test_a_comparison_with_an_empty_note_is_refused_by_ck_51(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    text = (root / COMPARISON).read_text(encoding="utf-8")
    (root / COMPARISON).write_text(re.sub(r"note = .*\n", 'note = " "\n', text), encoding="utf-8")
    assert lines(root) == [f"CK-51 {COMPARISON} note: is empty"]


def test_a_comparison_with_two_series_from_one_register_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, COMPARISON, SECOND, '\n[[series]]\nregister = "example-incidents"\nseries = "all"\n')
    assert lines(root) == [
        f"CK-51 {COMPARISON} series[2].register: names a register that another series of this "
        f"comparison names: no two series come from one register"
    ]


def test_a_comparison_on_a_register_not_used_for_data_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, COMPARISON, SECOND, '\n[[series]]\nregister = "example-watch"\nseries = "agent-led"\n')
    assert lines(root) == [
        f"CK-51 {COMPARISON} series[2].register: names a register whose `use` is `left_out`: "
        f"a comparison draws only on registers used for data"
    ]


def test_a_comparison_on_a_series_its_register_does_not_define_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, COMPARISON, 'series = "agent-led"', 'series = "agent-led-all"')
    assert lines(root) == [
        f'CK-51 {COMPARISON} series[2].series: names the series "agent-led-all", which the '
        f"register's file does not define"
    ]


def test_a_comparison_with_no_series_is_refused_by_ck_51(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    text = (root / COMPARISON).read_text(encoding="utf-8")
    (root / COMPARISON).write_text(text.split("\n[[series]]")[0] + "\nseries = []\n", encoding="utf-8")
    assert lines(root) == [
        f"CK-51 {COMPARISON} series: holds 0 series: a comparison sets two or more side by side"
    ]


# CK-52 two-registers-in-use, which holds only for a release


def test_the_good_fixture_passes_as_a_release() -> None:
    assert lines(GOOD, release=True) == []


def test_a_release_with_no_comparison_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / COMPARISON).unlink()
    assert lines(root) == []
    assert lines(root, release=True) == [
        "CK-52 data/comparisons/ -: a release needs at least one comparison, and there is none"
    ]


def test_a_release_with_one_register_that_has_a_count_file_is_refused(tmp_path: Path) -> None:
    # The second register's count file and its lines of the log are taken out,
    # and so are the chart and the comparison that draw on it.
    root = copy_good(tmp_path)
    shutil.rmtree(root / "data" / "counts" / "example-observatory")
    log = (root / "data" / "fetches.toml").read_text(encoding="utf-8")
    kept = [part for part in log.split("[[fetch]]") if "example-observatory" not in part]
    renumbered = kept[0] + "".join(
        "[[fetch]]" + re.sub(r"\nn = \d+\n", f"\nn = {place}\n", part, count=1)
        for place, part in enumerate(kept[1:], start=1)
    )
    (root / "data" / "fetches.toml").write_text(renumbered, encoding="utf-8")
    (root / BARS_CHART).unlink()
    (root / COMPARISON).unlink()
    assert lines(root) == []
    assert lines(root, release=True) == [
        "CK-52 data/comparisons/ -: a release needs at least one comparison, and there is none",
        "CK-52 data/counts/ -: a release needs two or more registers used for data that have a "
        "count file, and there is 1",
    ]


def test_a_folder_refusal_is_given_for_its_folder_and_not_for_the_other(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / COMPARISON).unlink()
    assert [refusal.file for refusal in validate(root, "data", release=True).refusals] == [
        "data/comparisons/"
    ]
    assert validate(root, "pages", release=True).refusals == []


# What a fault in a register does to the charts and the comparison


def test_a_series_dropped_from_a_register_is_refused_in_its_count_file_chart_and_comparison(
    tmp_path: Path,
) -> None:
    root = copy_good(tmp_path)
    change(root, INCIDENTS, 'key = "ai-agent"', 'key = "ai-agents"')
    assert refused(validate(root)) == {
        ("CK-28", INCIDENT_COUNTS, "series.ai-agent"),
        ("CK-53", LINE_CHART, "series[2]"),
        ("CK-51", COMPARISON, "series[1].series"),
    }


def test_a_register_made_only_linked_is_refused_in_its_count_file_chart_and_comparison(
    tmp_path: Path,
) -> None:
    root = copy_good(tmp_path)
    change(root, OBSERVATORY, 'use = "data"', 'use = "linked_only"')
    # Since step T3, the invented event with a source of role `register` from
    # this register is refused as well. Since step T5, it is refused in the
    # field that names the register's key.
    assert refused(validate(root)) == {
        ("CK-43", "data/counts/example-observatory/2031-05-03.toml", "register"),
        ("CK-53", BARS_CHART, "register"),
        ("CK-51", COMPARISON, "series[2].register"),
        ("TL-08", "data/events/EV-0000.toml", "sources[2].register"),
    }


def test_the_third_register_was_left_out_and_nothing_draws_on_it() -> None:
    watch = tomllib.loads((GOOD / WATCH).read_text(encoding="utf-8"))
    assert watch["use"] == "left_out" and watch["left_out_on"] == datetime.date(2031, 5, 10)
    assert not (GOOD / "data" / "counts" / "example-watch").exists()
    for path in (LINE_CHART, BARS_CHART, COMPARISON):
        assert "example-watch" not in (GOOD / path).read_text(encoding="utf-8")


# The chart writer


def an_image(**changes: object) -> chart.Image:
    values = dict(
        title="Invented counts of the Example Incident Register, by month",
        form="bars",
        axis="All incidents",
        register_name="Example Incident Register",
        register_url="https://register.example/",
        credit="Contains data from the Example Incident Register, Example Institute, under the Example Open Data Licence 1.0.",
        fetched="2031-05-02",
        complete_through="2031-04",
        periods=["2031-01", "2031-02", "2031-03", "2031-04"],
        series=[chart.Series("all", "All incidents", {"2031-01": 14, "2031-02": 9, "2031-03": 17, "2031-04": 12, "2031-05": 1})],
    )
    values.update(changes)
    return chart.Image(**values)


def parsed(text: str) -> ElementTree.Element:
    return ElementTree.fromstring(text)


def local(node: ElementTree.Element) -> str:
    return node.tag.rsplit("}", 1)[-1]


@pytest.mark.parametrize("form", ["bars", "line"])
def test_an_image_is_one_still_svg_with_nothing_that_moves_links_or_reaches_out(form: str) -> None:
    text = chart.svg(an_image(form=form))
    root = parsed(text)
    assert local(root) == "svg"
    tags = {local(node) for node in root.iter()}
    # Since the design step of 2026-12-01 a line of a paragraph that runs over
    # more than one line is a `tspan`. It holds text, and loads nothing.
    assert tags <= {"svg", "title", "desc", "rect", "text", "tspan", "line", "path", "polyline", "circle"}
    for node in root.iter():
        for name, value in node.attrib.items():
            assert not name.rsplit("}", 1)[-1].startswith("on"), name
            assert "url(" not in value and "href" not in name, (name, value)
    assert "<!" not in text and "<script" not in text and "@import" not in text


@pytest.mark.parametrize("form", ["bars", "line"])
def test_an_image_carries_the_name_the_address_the_date_and_the_credit(form: str) -> None:
    image = an_image(form=form)
    words = " ".join(
        "".join(node.itertext()) for node in parsed(chart.svg(image)).iter() if local(node) == "text"
    )
    words = " ".join(words.split())
    for wanted in (image.register_name, image.register_url, image.fetched, image.credit):
        assert wanted in words, wanted


@pytest.mark.parametrize("form", ["bars", "line"])
def test_an_image_says_after_the_credit_that_this_study_counted_the_data_by_month(form: str) -> None:
    # The owner's line, for the quiet launch of 2026-11-29. It stands after the
    # credit and before the register's address, at the foot of the image.
    image = an_image(form=form)
    lines = ["".join(node.itertext()) for node in parsed(chart.svg(image)).iter() if local(node) == "text"]
    assert chart.COUNTED == "Counted by month by this study from the register's data."
    assert lines.count(chart.COUNTED) == 1
    place = lines.index(chart.COUNTED)
    assert lines[place - 1] == image.credit
    assert lines[place + 1:] == [image.register_url]


@pytest.mark.parametrize("form", ["bars", "line"])
def test_an_image_charts_only_the_periods_it_is_given(form: str) -> None:
    # The build gives the complete periods only. 2031-05 is in the counts and
    # is not given, so it is not drawn.
    marks = [node for node in parsed(chart.svg(an_image(form=form))).iter() if node.get("data-period")]
    assert [(node.get("data-period"), node.get("data-count")) for node in marks] == [
        ("2031-01", "14"),
        ("2031-02", "9"),
        ("2031-03", "17"),
        ("2031-04", "12"),
    ]


def test_the_count_axis_starts_at_zero_and_the_bars_grow_from_it() -> None:
    root = parsed(chart.svg(an_image()))
    ticks = [node for node in root.iter() if local(node) == "text" and node.get("text-anchor") == "end"]
    assert ticks[0].text == "0"
    baseline = float(ticks[0].get("y")) - 4
    for node in root.iter():
        if local(node) == "path":
            start = re.match(r"M[\d.]+,([\d.]+)", node.get("d"))
            assert float(start.group(1)) == baseline


def test_the_step_between_ticks_is_one_two_or_five_times_a_power_of_ten() -> None:
    assert [chart.step_for(top) for top in (0, 1, 4, 5, 6, 12, 17, 32, 291, 1000)] == [
        1, 1, 1, 1, 2, 5, 5, 10, 100, 200,
    ]


def test_an_image_is_the_same_bytes_every_time() -> None:
    assert chart.svg(an_image()) == chart.svg(an_image())
    assert chart.svg(an_image(form="line")) == chart.svg(an_image(form="line"))


def test_two_series_get_a_legend_and_one_series_none() -> None:
    one = chart.svg(an_image())
    two = chart.svg(
        an_image(
            series=[
                chart.Series("all", "All incidents", {"2031-01": 1, "2031-02": 2, "2031-03": 3, "2031-04": 4}),
                chart.Series("ai-agent", "Incidents tagged AI agent", {"2031-01": 0, "2031-02": 1, "2031-03": 0, "2031-04": 2}),
            ]
        )
    )
    assert "Incidents tagged AI agent" in two and two.count("<rect") == 1 + 1 + 1
    assert one.count("<rect") == 1


def test_text_from_a_file_is_escaped_in_an_image() -> None:
    text = chart.svg(an_image(title='Invented <script>"title"</script> & more'))
    assert "<script>" not in text
    assert "&lt;script&gt;" in text and "&amp;" in text


def test_a_form_other_than_line_or_bars_is_not_drawn() -> None:
    with pytest.raises(ValueError):
        chart.svg(an_image(form="pie"))


def test_a_month_with_no_complete_period_is_said_in_the_image() -> None:
    text = chart.svg(an_image(periods=[]))
    assert "No month was complete when the data was fetched." in text
    assert "data-period" not in text


# The dark look and the small width, since the design step of 2026-12-01
#
# Asked "Start a design step for a modern look and Google's web guidance?",
# the owner answered "Start the design step" on 2026-12-01. The option, as
# offered, asked for chart images that read well on phones, and the step's
# brief asked for charts that work in dark mode. Each image is complete on
# its own, so each look and each width is held to what step E6 and the quiet
# launch hold the first image to.

LOOKS = [chart.LIGHT, chart.DARK]
WIDTHS = [chart.WIDTH, chart.NARROW, chart.SMALL]
TWO_SERIES = [
    chart.Series("all", "All incidents", {"2031-01": 1, "2031-02": 2, "2031-03": 3, "2031-04": 4}),
    chart.Series("ai-agent", "Incidents tagged AI agent", {"2031-01": 0, "2031-02": 1, "2031-03": 0, "2031-04": 2}),
]
# A long address, which no line of a small image can hold whole.
LONG_ADDRESS = "https://register.example/registers/invented/a-long-path-for-the-example-incident-register"


def text_lines(text: str) -> list[str]:
    return ["".join(node.itertext()) for node in parsed(text).iter() if local(node) == "text"]


def marks_of(text: str) -> list[tuple[str | None, str | None, str | None]]:
    return [
        (node.get("data-period"), node.get("data-series"), node.get("data-count"))
        for node in parsed(text).iter()
        if node.get("data-period")
    ]


@pytest.mark.parametrize("look", LOOKS, ids=lambda look: look.name)
@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("form", ["bars", "line"])
def test_each_look_and_width_carries_the_credit_and_the_change_notice_and_is_still(
    form: str, width: int, look: chart.Look
) -> None:
    image = an_image(form=form, width=width, register_url=LONG_ADDRESS)
    text = chart.svg(image, look)
    lines = text_lines(text)
    # Each paragraph is one element, whose text is the paragraph word for
    # word, however many lines it runs over.
    assert lines.count(chart.COUNTED) == 1
    place = lines.index(chart.COUNTED)
    assert lines[place - 1] == image.credit
    assert lines[place + 1:] == [LONG_ADDRESS]
    assert lines[0] == image.title
    words = " ".join(" ".join(lines).split())
    for wanted in (image.register_name, image.fetched):
        assert wanted in words, wanted
    # Nothing moves, links or reaches out.
    root = parsed(text)
    assert {local(node) for node in root.iter()} <= {
        "svg", "title", "desc", "rect", "text", "tspan", "line", "path", "polyline", "circle"
    }
    for node in root.iter():
        for name, value in node.attrib.items():
            assert not name.rsplit("}", 1)[-1].startswith("on"), name
            assert "url(" not in value and "href" not in name, (name, value)
    assert "<!" not in text and "<script" not in text and "<style" not in text
    # The same bytes every time.
    assert chart.svg(image, look) == text


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("form", ["bars", "line"])
def test_the_dark_image_has_the_light_ones_marks_and_text_in_its_own_colours(form: str, width: int) -> None:
    image = an_image(form=form, width=width, series=TWO_SERIES)
    light, dark = chart.svg(image, chart.LIGHT), chart.svg(image, chart.DARK)
    assert marks_of(dark) == marks_of(light) != []
    assert text_lines(dark) == text_lines(light)
    assert chart.size_of(dark) == chart.size_of(light)
    # The dark image is drawn on its own surface, with its own inks and its
    # own steps of the series colours, and none of the light look's.
    surface = parsed(dark).find("{http://www.w3.org/2000/svg}rect")
    assert surface.get("fill") == chart.DARK.surface
    used = set(re.findall(r'(?:fill|stroke)="(#[0-9a-f]{6})"', dark))
    assert used <= {chart.DARK.surface, chart.DARK.text, chart.DARK.muted, chart.DARK.grid, chart.DARK.axis, *chart.DARK.colours}
    assert chart.DARK.colours[0] in used and chart.DARK.colours[1] in used
    assert not used & {chart.LIGHT.surface, chart.LIGHT.text, chart.LIGHT.muted, *chart.LIGHT.colours}


def test_the_dark_colours_are_the_reference_palettes_dark_steps_in_the_same_order() -> None:
    # The guidance's reference palette gives each of the eight hues a step for
    # a dark surface, and its own inks and surface for a dark chart.
    assert chart.DARK.colours == ("#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#0ca30c", "#9085e9", "#e66767")
    assert (chart.DARK.surface, chart.DARK.text, chart.DARK.muted) == ("#1a1a19", "#f0efec", "#c3c2b7")
    assert chart.LIGHT.colours == chart.COLOURS and chart.LIGHT.surface == chart.SURFACE


def contrast(one: str, two: str) -> float:
    """The contrast of two colours, as WCAG 2 gives it."""

    def luminance(colour: str) -> float:
        parts = [int(colour[place : place + 2], 16) / 255 for place in (1, 3, 5)]
        linear = [part / 12.92 if part <= 0.03928 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    high, low = sorted((luminance(one), luminance(two)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("look", LOOKS, ids=lambda look: look.name)
def test_the_text_of_each_look_stands_out_from_its_surface(look: chart.Look) -> None:
    assert contrast(look.text, look.surface) >= 7
    assert contrast(look.muted, look.surface) >= 4.5


def test_the_small_image_is_drawn_for_a_phone_with_text_no_smaller_than_twelve_pixels() -> None:
    small = chart.svg(an_image(width=chart.SMALL, register_url=LONG_ADDRESS))
    assert chart.size_of(small)[0] == chart.SMALL == 360
    sizes = {int(size) for size in re.findall(r'font-size="(\d+)"', small)}
    assert min(sizes) >= 12
    # The wide image's smallest text is twelve pixels too.
    wide = chart.svg(an_image())
    assert min(int(size) for size in re.findall(r'font-size="(\d+)"', wide)) >= 12


@pytest.mark.parametrize("width", WIDTHS)
def test_no_line_of_text_runs_past_the_edge_of_its_image(width: int) -> None:
    # The sums give each character a share of its size. Each line of a
    # paragraph is held within the image's margins by that share.
    image = an_image(width=width, register_url=LONG_ADDRESS, series=TWO_SERIES)
    root = parsed(chart.svg(image))
    sizes = chart.sizes_for(width)
    for node in root.iter():
        if local(node) != "text" or node.get("text-anchor"):
            continue
        size = int(node.get("font-size"))
        share = chart.BOLD_CHARACTER if node.get("font-weight") else chart.CHARACTER
        spans = [one for one in node if local(one) == "tspan"] or [node]
        for span in spans:
            left = float(span.get("x"))
            words = "".join(span.itertext()).rstrip()
            assert left + len(words) * size * share <= width - sizes.pad + 1, words


def test_a_paragraph_breaks_into_lines_that_put_together_are_the_paragraph() -> None:
    credit = an_image().credit
    for width in (20, 49, 104):
        lines = chart.lines_of(credit, width)
        assert "".join(lines) == credit
        assert all(len(line.rstrip()) <= width for line in lines)
    # A word longer than a line is broken after a `/`, with nothing added.
    assert chart.lines_of(LONG_ADDRESS, 49) == [
        "https://register.example/registers/invented/",
        "a-long-path-for-the-example-incident-register",
    ]
    assert chart.lines_of("short", 49) == ["short"]


def test_two_series_get_a_legend_that_wraps_in_a_small_image() -> None:
    small = chart.svg(an_image(width=chart.SMALL, series=TWO_SERIES))
    root = parsed(small)
    # The legend's labels are in the size of the image's text. The count
    # axis's label, which may hold the same words, is smaller.
    legend = [
        node
        for node in root.iter()
        if local(node) == "text"
        and node.get("font-size") == str(chart.SMALL_SIZES.text)
        and "".join(node.itertext()) in ("All incidents", "Incidents tagged AI agent")
    ]
    assert len(legend) == 2
    # The second label does not fit beside the first, so it stands below it.
    assert float(legend[1].get("y")) > float(legend[0].get("y"))
    for node in legend:
        label = "".join(node.itertext())
        assert float(node.get("x")) + len(label) * 13 * chart.CHARACTER <= chart.SMALL - 14


# What the build reads: the latest count file, the comparison's rows


def test_the_latest_count_file_is_the_one_with_the_latest_name(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    shutil.copyfile(
        root / INCIDENT_COUNTS, root / "data" / "counts" / "example-incidents" / "2031-05-02-2.toml"
    )
    site = sitedata.load(root)
    assert [counts.path for counts in site.counts["example-incidents"]] == [
        "counts/example-incidents/2031-05-02.toml",
        "counts/example-incidents/2031-05-02-2.toml",
    ]
    assert site.latest("example-incidents").path == "counts/example-incidents/2031-05-02-2.toml"


def test_the_comparison_rows_are_the_months_complete_in_every_count_file() -> None:
    site = sitedata.load(GOOD)
    (comparison,) = site.comparisons
    assert comparison.periods() == ["2031-01", "2031-02", "2031-03", "2031-04"]
    assert [period for period in comparison.periods() if comparison.differ(period)] == [
        "2031-01",
        "2031-03",
    ]


def test_the_latest_chart_is_the_one_whose_data_was_fetched_last() -> None:
    site = sitedata.load(GOOD)
    assert site.latest_chart().key == "example-observatory-by-month"


def test_the_notices_are_read_by_the_id_of_each_section() -> None:
    site = sitedata.load(GOOD)
    assert sorted(site.notices) == sorted(
        ["not_real_time", "not_security_advice", "no_attribution", "ai_help", "untested", "maker_named", "preview"]
    )


def test_a_page_text_holds_a_title_and_sections(tmp_path: Path) -> None:
    # The updates page is used here, because the spec asks it for no section
    # by name. Since step E7, CK-21 asks the about page for fifteen.
    root = copy_good(tmp_path)
    write(root, "pages/updates.toml", '# Invented example.\ntitle = "Updates"\n\n[[sections]]\nid = "x"\nheading = "X"\n')
    assert lines(root) == ["CK-27 pages/updates.toml sections[1].paragraphs: required field is missing"]
