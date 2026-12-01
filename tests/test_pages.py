"""Check the page texts' checks, the list of updates, and a link in a page text.

`SPEC.md` marks three checks "Required in E7": CK-16, that `pages/notices.toml`
holds its seven lines; CK-21, that the about page holds every section it
must; and CK-56, that each update has one chart. Step E7 also built the part
of CK-11 that the page texts need: the address inside a link written
`[words](address)` may stand in a text of a file under `pages/`, and a link
in any other file is refused.

These tests work on copies of the good fixture, whose page texts and update
are invented. Every address here is put together at run time, so that this
file holds none.

Written by an AI builder session (Claude) in step E7.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from fleetrecord import build, checks, detect, formats
from fleetrecord.validator import validate
from support import ABOUT, GOOD, NOTICES, UPDATES, change, copy_good, write
from test_spec import ABOUT_SECTIONS, position_body, POSITIONS, table_with_header, one_line
from test_spec import read as read_document
from test_spec import subsection_body

PAGE_ADDRESS = "https" + "://" + "study.example/corrections/report"
HOST_ONLY = "study" + ".example"


def lines(root: Path) -> list[str]:
    return [refusal.line() for refusal in validate(root).refusals]


def section_of(root: Path, name: str, key: str) -> str:
    """The text of one section of a page text, from `[[sections]]` to the next."""
    text = (root / name).read_text(encoding="utf-8")
    start = text.index(f'[[sections]]\nid = "{key}"\n')
    end = text.find("[[sections]]", start + 1)
    return text[start : len(text) if end == -1 else end]


def place_of(root: Path, name: str, key: str) -> int:
    """The place of a section in its file's list, counted from 1."""
    text = (root / name).read_text(encoding="utf-8")
    ids = re.findall(r'\[\[sections\]\]\nid = "([^"]+)"', text)
    return ids.index(key) + 1


# The lists the checks hold are the spec's own


def test_the_seven_lines_ck16_asks_for_are_the_ones_the_spec_names() -> None:
    spec = read_document("SPEC.md")
    rows = table_with_header(subsection_body(spec, "Fixed page texts"), ["File", "Page", "Required content"])
    notices = next(row for row in rows if row[0] == "`pages/notices.toml`")[2]
    assert "Seven lines" in notices
    named = re.findall(r"`([a-z_]+)`", notices.split(". Each line is")[0])
    assert tuple(named) == checks.NOTICE_LINES


def test_the_sections_ck21_asks_for_are_the_ones_the_spec_names() -> None:
    assert list(checks.ABOUT_SECTIONS) == ABOUT_SECTIONS


def test_the_three_checks_of_step_e7_are_built_with_the_names_the_spec_gives() -> None:
    built = {check.id: check.name for check in checks.CHECKS}
    assert built["CK-16"] == "standing-lines"
    assert built["CK-21"] == "about-says"
    assert built["CK-56"] == "one-chart-per-email"


def test_the_good_fixtures_page_texts_and_update_pass() -> None:
    assert lines(GOOD) == []


# CK-16


@pytest.mark.parametrize("key", checks.NOTICE_LINES)
def test_a_notices_file_that_lacks_a_line_is_refused_by_ck16_alone(tmp_path: Path, key: str) -> None:
    root = copy_good(tmp_path)
    change(root, NOTICES, section_of(root, NOTICES, key), "")
    assert lines(root) == [f"CK-16 pages/notices.toml sections: lacks the line `{key}`"]


@pytest.mark.parametrize("empty", ['[]', '[""]', '["   ", ""]'])
def test_a_notices_file_that_holds_an_empty_line_is_refused(tmp_path: Path, empty: str) -> None:
    root = copy_good(tmp_path)
    old = section_of(root, NOTICES, "ai_help")
    new = re.sub(r"paragraphs = \[.*\]", f"paragraphs = {empty}", old)
    change(root, NOTICES, old, new)
    place = place_of(root, NOTICES, "ai_help")
    assert lines(root) == [
        f"CK-16 pages/notices.toml sections[{place}].paragraphs: the line `ai_help` is empty"
    ]


def test_a_line_whose_id_is_written_with_a_hyphen_is_not_the_line(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, NOTICES, 'id = "not_real_time"', 'id = "not-real-time"')
    assert lines(root) == ["CK-16 pages/notices.toml sections: lacks the line `not_real_time`"]


def test_a_line_made_of_two_paragraphs_is_one_line(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    old = section_of(root, NOTICES, "untested")
    new = re.sub(r"paragraphs = \[.*\]", 'paragraphs = ["Invented: one part.", "Invented: two."]', old)
    change(root, NOTICES, old, new)
    assert lines(root) == []


def test_a_root_without_a_notices_file_is_not_refused_by_ck16(tmp_path: Path) -> None:
    # The build names each line it lacks, and exits 1. The validator does not
    # refuse a file that is not there.
    root = copy_good(tmp_path)
    (root / NOTICES).unlink()
    assert "CK-16" not in {refusal.check for refusal in validate(root).refusals}


def test_ck16_looks_only_at_the_notices_file(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    write(root, "pages/other.toml", '# Invented example.\ntitle = "Other"\nsections = []\n')
    assert lines(root) == []


# CK-21


@pytest.mark.parametrize("key", ABOUT_SECTIONS)
def test_an_about_page_without_a_section_is_refused_by_ck21_alone(tmp_path: Path, key: str) -> None:
    root = copy_good(tmp_path)
    change(root, ABOUT, section_of(root, ABOUT, key), "")
    assert lines(root) == [f"CK-21 pages/about.toml sections: lacks the section `{key}`"]


def test_an_about_section_with_no_words_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    old = section_of(root, ABOUT, "nothing-sold")
    change(root, ABOUT, old, re.sub(r"paragraphs = \[.*\]", 'paragraphs = [" "]', old))
    place = place_of(root, ABOUT, "nothing-sold")
    assert lines(root) == [
        f"CK-21 pages/about.toml sections[{place}].paragraphs: the section `nothing-sold` is empty"
    ]


@pytest.mark.parametrize(
    ("taken", "what", "field"),
    [
        ("Example Assistant", "AI system", "system"),
        ("Example AI Company", "company that makes it", "maker"),
    ],
)
def test_a_compiled_with_section_that_does_not_name_the_system_or_its_maker_is_refused(
    tmp_path: Path, taken: str, what: str, field: str
) -> None:
    root = copy_good(tmp_path)
    change(root, ABOUT, taken, "a system")
    place = place_of(root, ABOUT, "compiled-with")
    assert lines(root) == [
        f"CK-21 pages/about.toml sections[{place}].paragraphs: the section `compiled-with` does "
        f"not name the {what}, as `compiled_with.{field}` in the record file gives it"
    ]


def test_the_names_may_stand_in_any_paragraph_of_the_section(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        ABOUT,
        '"Invented text: the study is compiled with Example Assistant, made by Example AI Company."',
        '"Invented text: the study is compiled with Example Assistant.", "Invented text: Example AI Company makes it."',
    )
    assert lines(root) == []


def test_the_names_are_those_of_the_record_file(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, "data/record.toml", 'maker = "Example AI Company"', 'maker = "Another Example Maker"')
    place = place_of(root, ABOUT, "compiled-with")
    assert lines(root) == [
        f"CK-21 pages/about.toml sections[{place}].paragraphs: the section `compiled-with` does "
        f"not name the company that makes it, as `compiled_with.maker` in the record file gives it"
    ]


def test_a_section_the_spec_does_not_name_is_not_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    path = root / ABOUT
    path.write_text(
        path.read_text(encoding="utf-8")
        + '\n[[sections]]\nid = "more"\nheading = "More"\nparagraphs = ["Invented text: more."]\n',
        encoding="utf-8",
        newline="\n",
    )
    assert lines(root) == []


def test_a_root_without_an_about_page_is_not_refused_by_ck21(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / ABOUT).unlink()
    assert lines(root) == []


# CK-56


def test_the_fixtures_update_is_the_one_the_spec_gives() -> None:
    import tomllib

    from test_spec import toml_blocks

    blocks = [
        tomllib.loads(block)
        for block in toml_blocks(read_document("SPEC.md"))
        if "[[update]]" in block
    ]
    assert blocks == [tomllib.loads((GOOD / UPDATES).read_text(encoding="utf-8"))]


@pytest.mark.parametrize(
    ("chart", "message"),
    [
        ('["example-incidents-by-month", "example-observatory-by-month"]', "names 2 where one is wanted"),
        ('["example-incidents-by-month"]', "is not a string"),
        ('""', "is empty"),
        ('"  "', "is empty"),
        ("3", "is not a string"),
    ],
)
def test_an_update_with_no_chart_or_more_than_one_is_refused_by_ck56(
    tmp_path: Path, chart: str, message: str
) -> None:
    root = copy_good(tmp_path)
    change(root, UPDATES, 'chart = "example-incidents-by-month"', f"chart = {chart}")
    assert lines(root) == [f"CK-56 data/updates.toml update[1].chart: {message}"]


def test_an_update_whose_chart_is_left_out_is_refused_by_ck56(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, UPDATES, 'chart = "example-incidents-by-month"\n', "")
    assert lines(root) == ["CK-56 data/updates.toml update[1].chart: required field is missing"]


def test_an_update_whose_chart_does_not_exist_is_refused_once(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, UPDATES, '"example-incidents-by-month"', '"example-incidents-by-week"')
    assert lines(root) == [
        'CK-56 data/updates.toml update[1].chart: names the chart "example-incidents-by-week", '
        "which has no file under `data/charts/`"
    ]


def second_update(n: int, date: str, chart: str = "example-observatory-by-month") -> str:
    return f'\n[[update]]\nn = {n}\ndate = {date}\nchart = "{chart}"\n'


def add(root: Path, text: str) -> None:
    path = root / UPDATES
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8", newline="\n")


def test_a_second_update_in_order_passes_and_needs_no_sent_date(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    add(root, second_update(2, "2031-05-19"))
    assert lines(root) == []


def test_two_updates_on_one_day_are_not_out_of_order(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    add(root, second_update(2, "2031-05-05"))
    assert lines(root) == []


def test_an_update_dated_before_the_one_before_it_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    add(root, second_update(2, "2031-05-04"))
    assert lines(root) == [
        "CK-56 data/updates.toml update[2].date: is earlier than the date of the update before it"
    ]


@pytest.mark.parametrize("number", [1, 3, 5])
def test_updates_numbered_out_of_order_are_refused(tmp_path: Path, number: int) -> None:
    root = copy_good(tmp_path)
    add(root, second_update(number, "2031-05-19"))
    assert lines(root) == [
        "CK-56 data/updates.toml update[2].n: is not this update's place in the list: the "
        "updates are numbered 1, 2, 3, with no gap and no repeat"
    ]


@pytest.mark.parametrize(
    ("old", "new", "line"),
    [
        ("n = 1", "n = 0", "CK-27 data/updates.toml update[1].n: is not a whole number from 1"),
        ("date = 2031-05-05", 'date = "5 May 2031"', "CK-27 data/updates.toml update[1].date: is not a date written `YYYY-MM-DD`"),
        ("sent = 2031-05-05", "sent = true", "CK-27 data/updates.toml update[1].sent: is not a date written `YYYY-MM-DD`"),
        ("sent = 2031-05-05", "sent = 2031-05-05\nsubject = \"x\"", "CK-27 data/updates.toml update[1].subject: unknown field"),
    ],
)
def test_a_number_or_a_date_of_the_wrong_kind_is_the_schema_checks(
    tmp_path: Path, old: str, new: str, line: str
) -> None:
    root = copy_good(tmp_path)
    change(root, UPDATES, old, new)
    assert lines(root) == [line]


def test_an_empty_list_of_updates_passes(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    write(root, UPDATES, "# Invented example.\nupdate = []\n")
    assert lines(root) == []


# CK-11: a link in a page text


def test_an_address_inside_a_link_in_a_page_text_passes(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        ABOUT,
        '"Invented text: how to ask for a correction."',
        f'"Invented text: see [the report page]({PAGE_ADDRESS}?from=about%20page)."',
    )
    assert lines(root) == []


def test_an_address_outside_a_link_in_a_page_text_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        ABOUT,
        '"Invented text: how to ask for a correction."',
        f'"Invented text: see [the report page]({PAGE_ADDRESS}), or {PAGE_ADDRESS}."',
    )
    place = place_of(root, ABOUT, "corrections")
    assert lines(root) == [
        f"CK-11 pages/about.toml sections[{place}].paragraphs[1]: holds a web address with a "
        f"scheme and a path, outside an address field"
    ]


def test_a_percent_encoded_sequence_outside_a_link_in_a_page_text_is_refused(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(root, ABOUT, '"Invented text: how to ask for a correction."', '"Invented text: 100%41 sure."')
    place = place_of(root, ABOUT, "corrections")
    assert lines(root) == [
        f"CK-11 pages/about.toml sections[{place}].paragraphs[1]: holds a percent-encoded sequence"
    ]


@pytest.mark.parametrize("target", [PAGE_ADDRESS, HOST_ONLY])
def test_a_link_in_a_file_under_data_is_refused_once(tmp_path: Path, target: str) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        "data/charts/example-observatory-by-month.toml",
        'note = "Invented note:',
        f'note = "Invented note: [the list]({target}).',
    )
    assert lines(root) == [
        "CK-11 data/charts/example-observatory-by-month.toml note: holds a link written "
        "`[words](address)`: a link may stand only in a text of a file under `pages/`"
    ]


def test_a_link_in_a_page_text_is_still_checked_for_ip_addresses_and_credentials(tmp_path: Path) -> None:
    from support import NAMED_SECRET, V4

    root = copy_good(tmp_path)
    change(
        root,
        ABOUT,
        '"Invented text: how to ask for a correction."',
        f'"Invented text: [a host](https://{V4}/page), and {NAMED_SECRET}."',
    )
    place = place_of(root, ABOUT, "corrections")
    assert sorted(lines(root)) == [
        f"CK-07 pages/about.toml sections[{place}].paragraphs[1]: holds an IPv4 address",
        f"CK-10 pages/about.toml sections[{place}].paragraphs[1]: holds a word such as password "
        f"or token, followed by a value",
    ]


def test_the_build_and_ck11_read_a_link_the_same_way() -> None:
    text = f"Invented: [one]({PAGE_ADDRESS}) and [two words](/report/) but [not a link] (x)."
    assert detect.links(text) == [("one", PAGE_ADDRESS), ("two words", "/report/")]
    shown = build.paragraph(text)
    assert shown.count("<a href=") == 2
    assert f'<a href="{PAGE_ADDRESS}">one</a>' in shown
    assert detect.without_link_addresses(text) == "Invented: [one] and [two words] but [not a link] (x)."


def test_the_spec_lets_a_link_stand_only_in_a_page_text() -> None:
    text = one_line(subsection_body(read_document("SPEC.md"), "Fixed page texts"))
    assert "CK-11 lets the address inside such a link stand in a text of a file under `pages/`, and nowhere else." in text
    assert formats.PAGES == ("pages",)
