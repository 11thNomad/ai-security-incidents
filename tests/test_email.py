"""Check the email command: `python -m fleetrecord email <n> --out <folder>`.

`SPEC.md`, "The email", says what the email holds, in order, and that it
holds one chart and nothing else. The owner decided open question 22 on
2026-11-25: the SVG image as an attachment, the same numbers as a table in
the text, and a link to the chart's page. Step E7 built the command. The
correction after step E7 added the chart's note and the line on AI help to
the spec's list, and built both.

These tests write the email of the good fixture's invented update, which is
the update the spec gives. They read the written file back with the standard
library's own parser. Every address here is put together at run time, so
that this file holds none.

Written by an AI builder session (Claude) in step E7. An AI builder session
(Claude) added the tests of the chart's note and of the line on AI help in
the correction after step E7.
"""

from __future__ import annotations

import email
import email.policy
import re
import shutil
from pathlib import Path

import pytest

from fleetrecord import build, chart, mail, sitedata
from support import EMAIL, GOOD, INCIDENTS, REPO_ROOT, UPDATES, change, copy_good, run_command, write

REGISTER_URL = "https" + "://" + "register.example/"
LICENCE_URL = "https" + "://" + "register.example/licence"
KEY = "example-incidents-by-month"
# The fixture's other chart, whose file gives a note, and its register.
NOTED = "example-observatory-by-month"
OBSERVATORY_URL = "https" + "://" + "observatory.example/"
OBSERVATORY_LICENCE_URL = "https" + "://" + "observatory.example/licence"

# The whole text of the email of the good fixture's update. Every word of it
# comes from an invented file, or from the command's own few words.
EXPECTED = f"""\
Example Study

Invented text: this email is made up for the tests, from invented files. It is not the owner's wording, and nobody sent it.

Incidents listed by the Example Incident Register, by month

The chart is attached as an image: {KEY}.svg.

Example Incident Register: counts by month, as the register stood on 2031-05-02

Month    All incidents  Incidents tagged AI agent
2031-01             14                          0
2031-02              9                          2
2031-03             17                          1
2031-04             12                          3

Counts from the Example Incident Register, published by Example Institute.
Contains data from the Example Incident Register, Example Institute, under the Example Open Data Licence 1.0.
Counted by month by this study from the register's data.
These counts stay under the register's own licence, not the study's: Example Open Data Licence 1.0, at {LICENCE_URL}.
The register: {REGISTER_URL}

Each count is the number of items the register lists for that month, as the register stood on 2031-05-02, the day the data was fetched. The last complete month is 2031-04.

Invented standing line: the study is updated in batches, and is not real-time.
Invented standing line: nothing here is security advice.
Invented standing line: AI agents help compile the study, and the owner reviews every entry.

The chart's page: /charts/{KEY}/
The corrections page: /corrections/

Invented text: to stop receiving this email, write to the owner through study.example.
"""

# The whole text of the email of an update that names the fixture's other
# chart, whose file gives a note. The update exists only in a test's folder.
EXPECTED_NOTED = f"""\
Example Study

Invented text: this email is made up for the tests, from invented files. It is not the owner's wording, and nobody sent it.

Agent-led incidents listed by the Example Observatory List, by month

Invented note: the list counts an incident in the month its staff confirmed it, not the month it happened.
The chart is attached as an image: {NOTED}.svg.

Example Observatory List: counts by month, as the register stood on 2031-05-03

Month    Agent-led incidents
2031-01                    1
2031-02                    2
2031-03                    4
2031-04                    3

Counts from the Example Observatory List, published by Example Observatory.
Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0.
Counted by month by this study from the register's data.
These counts stay under the register's own licence, not the study's: Example Attribution Licence 2.0, at {OBSERVATORY_LICENCE_URL}.
The register: {OBSERVATORY_URL}

Each count is the number of items the register lists for that month, as the register stood on 2031-05-03, the day the data was fetched. The last complete month is 2031-04.

Invented standing line: the study is updated in batches, and is not real-time.
Invented standing line: nothing here is security advice.
Invented standing line: AI agents help compile the study, and the owner reviews every entry.

The chart's page: /charts/{NOTED}/
The corrections page: /corrections/

Invented text: to stop receiving this email, write to the owner through study.example.
"""


def root_with_update_for(tmp_path: Path, key: str) -> Path:
    """A copy of the good fixture whose one update names another chart."""
    root = copy_good(tmp_path)
    change(root, UPDATES, f'chart = "{KEY}"', f'chart = "{key}"')
    return root


def write_one(root: Path, out: Path, number: int = 1) -> mail.Outcome:
    return mail.write_email(root, number, out)


def read_message(path: Path) -> email.message.EmailMessage:
    return email.message_from_bytes(path.read_bytes(), policy=email.policy.default)


def body(message: email.message.EmailMessage) -> str:
    """The text part, with its line ends as Python writes them. The file holds
    the line ends mail uses, and a test below holds the file to them."""
    return message.get_body(("plain",)).get_content().replace("\r\n", "\n")


def images(message: email.message.EmailMessage) -> list[email.message.EmailMessage]:
    return [part for part in message.walk() if part.get_content_maintype() == "image"]


# The email of the fixture's update


def test_the_command_writes_one_email_for_the_fixtures_update(tmp_path: Path) -> None:
    out = tmp_path / "email"
    outcome = write_one(GOOD, out)
    assert outcome.code == 0, outcome.lines
    assert outcome.lines == [
        f"email: wrote email-1.eml for update 1, with the chart `{KEY}` as its one image. "
        "Nothing was sent"
    ]
    assert sorted(path.name for path in out.iterdir()) == ["email-1.eml"]


def test_the_email_holds_what_the_spec_lists_in_order_and_nothing_else(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    message = read_message(tmp_path / "email" / "email-1.eml")
    assert body(message) == EXPECTED
    assert message["Subject"] == "Example Study: Incidents listed by the Example Incident Register, by month"
    # It names no sender and no reader, and gives no date: sending is the owner's act.
    for header in ("From", "To", "Cc", "Bcc", "Date", "Message-ID"):
        assert message[header] is None, header


# An invented address for the site, on a name reserved for examples.
SITE_URL = "https" + "://" + "study.example/an-invented-study/"


def test_with_the_sites_address_the_email_gives_each_page_in_full(tmp_path: Path) -> None:
    # Step E8 gave the record file `site_url`, the site's address. The email
    # then gives the full address of each page it names, and nothing else in
    # it changes. A record file without it gives each page as its path.
    root = copy_good(tmp_path)
    change(root, "data/record.toml", 'owner = "example-owner"\n', f'owner = "example-owner"\nsite_url = "{SITE_URL}"\n')
    assert write_one(root, tmp_path / "email").code == 0
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    assert text == EXPECTED.replace(
        f"The chart's page: /charts/{KEY}/",
        f"The chart's page: {SITE_URL}charts/{KEY}/",
    ).replace(
        "The corrections page: /corrections/",
        f"The corrections page: {SITE_URL}corrections/",
    )


@pytest.mark.parametrize("given", [SITE_URL, SITE_URL.rstrip("/")])
def test_a_pages_full_address_has_one_slash_after_the_sites_address(given: str) -> None:
    assert mail.full_address(given, "/corrections/") == SITE_URL + "corrections/"
    assert mail.chart_page_address(KEY, given) == f"{SITE_URL}charts/{KEY}/"
    assert mail.full_address(None, "/corrections/") == "/corrections/"


def test_the_email_carries_the_chart_as_its_one_image_the_one_the_build_draws(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    message = read_message(tmp_path / "email" / "email-1.eml")
    assert message.get_content_type() == "multipart/mixed"
    parts = list(message.iter_parts())
    assert [part.get_content_type() for part in parts] == ["text/plain", "image/svg+xml"]
    (image,) = images(message)
    assert image.get_filename() == f"{KEY}.svg"
    assert image.get_content_disposition() == "attachment"
    built = tmp_path / "site"
    assert build.build(GOOD, built, preview=True).code == 0
    assert image.get_content() == (built / "charts" / KEY / "chart.svg").read_bytes()


def test_the_table_gives_the_numbers_the_chart_draws(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    (image,) = images(read_message(tmp_path / "email" / "email-1.eml"))
    marks = re.findall(
        r'data-period="([^"]+)" data-series="([^"]+)" data-count="([^"]+)"',
        image.get_content().decode("utf-8"),
    )
    site = sitedata.load(GOOD)
    one = site.chart(KEY)
    labels = {key: one.register.series(key)["label"] for key in one.series}
    rows = {row.split()[0]: row.split()[1:] for row in text.splitlines() if re.match(r"\d{4}-\d{2} ", row)}
    assert len(marks) == len(rows) * len(one.series)
    for period, series, count in marks:
        assert rows[period][one.series.index(series)] == count, (period, labels[series])
    # The month still open when the data was fetched is left out, as from the image.
    assert "2031-05" not in rows


def test_the_email_gives_the_registers_name_credit_link_and_the_date_of_its_data(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    register = sitedata.load(GOOD).register("example-incidents")
    for words in (register.name, register.credit, register.url, "2031-05-02"):
        assert words in text, words


def test_the_same_files_give_the_same_bytes(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "one")
    write_one(GOOD, tmp_path / "two")
    assert (tmp_path / "one" / "email-1.eml").read_bytes() == (tmp_path / "two" / "email-1.eml").read_bytes()


def test_the_email_is_written_with_the_line_ends_mail_uses(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    data = (tmp_path / "email" / "email-1.eml").read_bytes()
    assert b"\r\n" in data and b"\n" not in data.replace(b"\r\n", b"")


# The register's note travels with the chart


def test_a_registers_note_stands_after_the_line_that_names_the_register(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        INCIDENTS,
        'credit = "Contains data',
        'note = "Invented note: this register is not about AI."\ncredit = "Contains data',
    )
    write_one(root, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    assert (
        "Counts from the Example Incident Register, published by Example Institute.\n"
        "Invented note: this register is not about AI.\n"
        "Contains data from the Example Incident Register"
    ) in text


def test_the_licence_sentence_stands_after_the_credit_and_before_the_registers_address(
    tmp_path: Path,
) -> None:
    write_one(GOOD, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    register = sitedata.load(GOOD).register("example-incidents")
    # Since the quiet launch of 2026-11-29 the change notice stands between
    # the credit and the licence sentence, as on the pages.
    assert (
        f"{register.credit}\n{build.COUNTED}\n{build.counts_licence_words(register)}\n"
        f"The register: {register.url}\n"
    ) in text


@pytest.mark.parametrize("key", [KEY, NOTED])
def test_the_email_says_once_after_the_credit_that_this_study_counted_the_data_by_month(
    key: str, tmp_path: Path
) -> None:
    root = root_with_update_for(tmp_path, key)
    assert write_one(root, tmp_path / "email").code == 0
    message = read_message(tmp_path / "email" / "email-1.eml")
    text = body(message)
    assert build.COUNTED == "Counted by month by this study from the register's data."
    lines = text.splitlines()
    assert lines.count(build.COUNTED) == 1
    place = lines.index(build.COUNTED)
    register = sitedata.load(root).chart(key).register
    assert lines[place - 1] == register.credit
    assert lines[place + 1] == build.counts_licence_words(register)
    # The attached image carries it too.
    (image,) = images(message)
    drawn = image.get_payload(decode=True).decode("utf-8")
    assert drawn.count(">" + build.COUNTED.replace("'", "&#x27;") + "</text>") == 1
    # The sentence on the date of the data agrees with it.
    assert "own count" not in text
    assert "Each count is the number of items the register lists for that month" in text


# The chart's note travels with the chart


def test_the_charts_note_stands_beside_the_chart_before_the_line_that_names_the_image(
    tmp_path: Path,
) -> None:
    root = root_with_update_for(tmp_path, NOTED)
    outcome = write_one(root, tmp_path / "email")
    assert outcome.code == 0, outcome.lines
    message = read_message(tmp_path / "email" / "email-1.eml")
    assert body(message) == EXPECTED_NOTED
    note = sitedata.load(root).chart(NOTED).note
    assert body(message).count(note) == 1
    (image,) = images(message)
    assert image.get_filename() == f"{NOTED}.svg"


def test_a_chart_whose_file_gives_no_note_gets_no_line_in_its_place(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    assert sitedata.load(GOOD).chart(KEY).note is None
    assert (
        "Incidents listed by the Example Incident Register, by month\n\n"
        f"The chart is attached as an image: {KEY}.svg.\n\n"
    ) in text


def test_the_charts_note_is_given_as_its_file_gives_it_and_nothing_is_added(tmp_path: Path) -> None:
    root = root_with_update_for(tmp_path, NOTED)
    change(
        root,
        "data/charts/example-observatory-by-month.toml",
        'note = "Invented note: the list counts',
        'note = "Invented note, changed for this test: the list counts',
    )
    write_one(root, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    assert text == EXPECTED_NOTED.replace("Invented note:", "Invented note, changed for this test:")


# The standing lines, the line on AI help among them


def test_the_email_gives_the_three_standing_lines_the_spec_lists_in_the_order_of_the_notices() -> None:
    assert mail.STANDING == ("not_real_time", "not_security_advice", "ai_help")
    assert mail.AI_HELP in mail.NEEDED
    notices = [section["id"] for section in sitedata.load(GOOD).pages[sitedata.NOTICES].sections]
    assert [key for key in notices if key in mail.STANDING] == list(mail.STANDING)


def test_the_line_on_ai_help_stands_with_the_other_standing_lines(tmp_path: Path) -> None:
    write_one(GOOD, tmp_path / "email")
    text = body(read_message(tmp_path / "email" / "email-1.eml"))
    (part,) = [part for part in text.split("\n\n") if "Invented standing line: the study" in part]
    assert part.splitlines() == [
        "Invented standing line: the study is updated in batches, and is not real-time.",
        "Invented standing line: nothing here is security advice.",
        "Invented standing line: AI agents help compile the study, and the owner reviews every entry.",
    ]


# A missing fixed word is named in its place


@pytest.mark.parametrize("key", mail.NEEDED)
def test_a_missing_fixed_word_is_named_in_its_place_and_the_command_exits_1(tmp_path: Path, key: str) -> None:
    root = copy_good(tmp_path)
    path = root / EMAIL
    text = path.read_text(encoding="utf-8")
    start = text.index(f'[[sections]]\nid = "{key}"\n')
    end = text.find("[[sections]]", start + 1)
    path.write_text(text[:start] + (text[end:] if end != -1 else ""), encoding="utf-8", newline="\n")
    outcome = write_one(root, tmp_path / "email")
    assert outcome.code == 1
    what = f"the section `{key}` of pages/email.toml"
    assert f"email: missing text: {what}" in outcome.lines
    assert f"Missing text: {what}." in body(read_message(tmp_path / "email" / "email-1.eml"))


def test_without_the_emails_fixed_words_each_is_named(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / EMAIL).unlink()
    outcome = write_one(root, tmp_path / "email")
    assert outcome.code == 1
    assert [line for line in outcome.lines if line.startswith("email: missing text: ")] == [
        f"email: missing text: the section `{key}` of pages/email.toml" for key in mail.NEEDED
    ]


def test_a_link_in_a_fixed_word_is_written_as_its_words_and_its_address(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        EMAIL,
        "write to the owner through study.example.",
        "use [the page](/updates/).",
    )
    write_one(root, tmp_path / "email")
    assert "Invented text: to stop receiving this email, use the page (/updates/).\n" in body(
        read_message(tmp_path / "email" / "email-1.eml")
    )


# What the command refuses


def test_the_command_writes_nothing_when_the_validator_refuses_a_file(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    change(
        root,
        UPDATES,
        'chart = "example-incidents-by-month"',
        'chart = ["example-incidents-by-month", "example-observatory-by-month"]',
    )
    outcome = write_one(root, tmp_path / "email")
    assert outcome.code == 1
    assert outcome.lines == [
        "CK-56 data/updates.toml update[1].chart: names 2 where one is wanted",
        "email: the files do not pass `validate`, so nothing was written",
    ]
    assert not (tmp_path / "email").exists()


@pytest.mark.parametrize("number", [0, 2, -1])
def test_an_update_that_is_not_in_the_list_writes_nothing(tmp_path: Path, number: int) -> None:
    outcome = write_one(GOOD, tmp_path / "email", number)
    assert outcome.code == 1
    assert outcome.lines == [f"email: data/updates.toml has no update {number}, so nothing was written"]
    assert not (tmp_path / "email").exists()


def test_a_root_with_no_list_of_updates_writes_nothing(tmp_path: Path) -> None:
    root = copy_good(tmp_path)
    (root / UPDATES).unlink()
    outcome = write_one(root, tmp_path / "email")
    assert outcome.code == 1
    assert outcome.lines == ["email: data/updates.toml has no update 1, so nothing was written"]


@pytest.mark.parametrize("inside", ["out", "data/out", "pages/out", "."])
def test_the_command_writes_nothing_inside_the_root(tmp_path: Path, inside: str) -> None:
    root = copy_good(tmp_path)
    before = sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
    outcome = write_one(root, root / inside)
    assert outcome.code == 2
    assert outcome.lines == ["email: the folder to write is inside the root, and the email is written outside it"]
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == before


def test_the_command_writes_over_nothing(tmp_path: Path) -> None:
    out = tmp_path / "email"
    write(out, "email-1.eml", "Invented: a file already there.\n")
    outcome = write_one(GOOD, out)
    assert outcome.code == 2
    assert (out / "email-1.eml").read_text(encoding="utf-8") == "Invented: a file already there.\n"


# As a person runs it


def test_the_command_runs_as_python_m_fleetrecord_and_opens_no_connection(tmp_path: Path) -> None:
    out = tmp_path / "email"
    ran = run_command("email", "1", "--out", str(out), "--root", str(GOOD))
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert ran.stdout.splitlines() == [
        f"email: wrote email-1.eml for update 1, with the chart `{KEY}` as its one image. "
        "Nothing was sent"
    ]
    assert body(read_message(out / "email-1.eml")) == EXPECTED


def test_the_command_needs_a_number_and_a_folder(tmp_path: Path) -> None:
    assert run_command("email", "--out", str(tmp_path / "x"), "--root", str(GOOD)).returncode == 2
    assert run_command("email", "one", "--out", str(tmp_path / "x"), "--root", str(GOOD)).returncode == 2
    assert run_command("email", "1", "--root", str(GOOD)).returncode == 2


def test_the_module_that_writes_the_email_imports_no_module_that_sends_it() -> None:
    from fleetrecord import imports

    source = (REPO_ROOT / "fleetrecord" / "mail.py").read_text(encoding="utf-8")
    assert imports.network_imports(source) == []
    assert "smtplib" in imports.NETWORK_MODULES
