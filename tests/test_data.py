"""The repository's own data files, which step E4 wrote first.

The other tests check invented files. These check the real ones under `data/`:
the record file and one register file for each register the owner chose. They
read the files as they stand and open no network connection. They name no
register: each test reads every register file it finds.

Written by an AI builder session (Claude) in step E4. Step E6 added the tests
of the chart files and the comparison files, and of a build of the repository.
The correction after step E6 added the tests of a register's note. Step E7
added the tests of the page texts it drafted, and of the two notes it changed.
"""

from __future__ import annotations

import tomllib
from pathlib import Path


from fleetrecord import fetch, formats, robots
from fleetrecord.validator import validate
from support import REPO_ROOT

DATA = REPO_ROOT / "data"
REGISTERS = DATA / "registers"


def read_toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def register_files() -> list[Path]:
    return sorted(REGISTERS.glob("*.toml"))


def test_the_repositorys_own_data_passes_every_check_built_so_far() -> None:
    # `SPEC.md`, "Build order and handoff": step E4 is done when
    # `python -m fleetrecord validate data` exits 0.
    result = validate(REPO_ROOT, "data")
    assert [refusal.line() for refusal in result.refusals] == []
    assert register_files(), "the repository has no register file"


def test_the_record_file_gives_the_owners_handle_and_the_user_agent_the_owner_chose() -> None:
    record = read_toml(REPO_ROOT / formats.RECORD_PATH)
    assert record["owner"] == "11thNomad"
    # The owner chose the user agent on 2026-11-23, in the words "Start with
    # these". Step E5 wrote it as given. Step E8 changed its product token to
    # the repository's name, which the owner chose on 2026-11-28, and nothing
    # else in it. Any other change to it fails here.
    assert record["fetch_agent"] == (
        "ai-security-incidents/0.1 (fetches public registers for a study of AI in security "
        "incidents, about once a fortnight; contact: GitHub user 11thNomad)"
    )
    # The fetch command sends that token, and reads robots files for it.
    assert robots.product_token(record["fetch_agent"]) == "ai-security-incidents"


def test_the_record_file_gives_the_name_the_owner_chose() -> None:
    # The owner decided open question 1 on 2026-11-28: the study is "AI's part
    # in security incidents". The site and the email take the name from the
    # record file, and the titles of SPEC.md, CLAUDE.md and README.md take it
    # from the project template's answer. The two are the same name.
    record = read_toml(REPO_ROOT / formats.RECORD_PATH)
    assert record["name"] == "AI's part in security incidents"
    assert record["name"] != "Agent Fleet Record"
    answers = (REPO_ROOT / ".copier-answers.yml").read_text(encoding="utf-8")
    assert f"\nproject_name: {record['name']}\n" in answers


def test_the_record_file_gives_the_sites_address_on_the_host_the_owner_chose() -> None:
    # The owner chose the host on 2026-11-28: GitHub Pages on its free address
    # under the owner's handle, with no domain, for the repository named in
    # open question 1. The email gives each page's full address under it.
    record = read_toml(REPO_ROOT / formats.RECORD_PATH)
    assert record["site_url"] == "https://" + "11thnomad.github.io/ai-security-incidents/"
    assert record["site_url"].endswith("/")


def test_each_register_file_says_that_an_ai_session_wrote_it_for_the_owners_approval() -> None:
    for path in register_files():
        text = path.read_text(encoding="utf-8")
        assert text.startswith("# A register the owner chose on 2026-11-23"), path.name
        assert "An AI builder session (Claude) wrote this file" in text, path.name
        assert "The owner approves this file." in text, path.name


def test_each_register_used_for_data_names_one_address_the_fetch_command_would_ask_for() -> None:
    # The fetch command reads one address for a register, and refuses a
    # register's file that names more. It asks for an `https` address only.
    used = [read_toml(path) for path in register_files()]
    used = [content for content in used if content["use"] == "data"]
    assert used, "no register is used for data"
    for content in used:
        assert len(content["data_urls"]) == 1, content["key"]
        assert fetch.not_fetchable(content["data_urls"][0]) is None, content["key"]


# The chart files and the comparison files, which step E6 wrote first


def chart_files() -> list[Path]:
    return sorted((DATA / "charts").glob("*.toml"))


def comparison_files() -> list[Path]:
    return sorted((DATA / "comparisons").glob("*.toml"))


def test_each_chart_and_comparison_says_an_ai_session_wrote_it_for_the_owners_approval() -> None:
    files = chart_files() + comparison_files()
    assert chart_files() and comparison_files()
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert 'The owner asked for the' in text and '"Start the charts"' in text, path.name
        assert "An AI builder session (Claude) wrote this file in step E6." in text, path.name
        assert "The owner approves this file. Until then it is a session's draft." in text, path.name


def test_each_register_used_for_data_has_one_chart_whose_title_names_it() -> None:
    used = {content["key"]: content for content in map(read_toml, register_files()) if content["use"] == "data"}
    charts = [read_toml(path) for path in chart_files()]
    assert sorted(chart["register"] for chart in charts) == sorted(used)
    for chart in charts:
        register = used[chart["register"]]
        assert register["name"] in chart["title"], chart["key"]
        assert chart["form"] in ("line", "bars"), chart["key"]
        assert [series["key"] for series in register["series"]] == chart["series"], chart["key"]


def test_a_chart_of_a_register_that_is_not_about_ai_leaves_that_to_the_registers_note() -> None:
    # A register's file says in a comment when the owner chose it as a
    # backdrop that is not about AI. Since step E7 the register's own note
    # says so, and every page that names the register shows that note. Its
    # chart's note no longer says it a second time, and does not speak for
    # the owner. The register's note is held by the test after this one.
    backdrops = [
        read_toml(path)["key"]
        for path in register_files()
        if "It is not about AI" in path.read_text(encoding="utf-8")
    ]
    assert backdrops, "no register is marked as a backdrop"
    for chart in map(read_toml, chart_files()):
        if chart["register"] in backdrops:
            note = chart.get("note", "")
            assert "not about AI" not in note, chart["key"]
            assert "owner" not in note.lower(), chart["key"]


def test_a_register_that_is_not_about_ai_says_so_in_its_own_note() -> None:
    # Since the correction after step E6, a register's file may give a note,
    # which every page that names the register shows beside its name. A
    # register that the owner chose as a backdrop says plainly in its note
    # that it is not about AI. The note is in the study's own words, and does
    # not speak for the owner.
    backdrops = [
        read_toml(path)
        for path in register_files()
        if "It is not about AI" in path.read_text(encoding="utf-8")
    ]
    assert backdrops, "no register is marked as a backdrop"
    for register in backdrops:
        note = register.get("note", "")
        assert "not about AI" in note, register["key"]
        assert "owner" not in note.lower(), register["key"]


def test_a_build_of_the_repository_shows_each_registers_note_and_the_download_carries_it(
    tmp_path: Path,
) -> None:
    import html
    import json

    from fleetrecord import build

    noted = [content for content in map(read_toml, register_files()) if content.get("note")]
    assert noted, "no register gives a note"
    out = tmp_path / "preview"
    # The build writes every page, whether or not it names a missing page text.
    assert build.build(REPO_ROOT, out, preview=True).code in (0, 1)
    registers_page = (out / "registers" / "index.html").read_text(encoding="utf-8")
    data_page = (out / "data" / "index.html").read_text(encoding="utf-8")
    charts_page = (out / "charts" / "index.html").read_text(encoding="utf-8")
    download = json.loads((out / "data" / "record.json").read_text(encoding="utf-8"))
    in_download = {register["key"]: register for register in download["registers"]}
    for register in noted:
        shown = html.escape(register["note"], quote=True)
        assert shown in registers_page, register["key"]
        assert in_download[register["key"]]["note"] == register["note"], register["key"]
        if register["use"] == "data":
            assert shown in data_page, register["key"]
            assert shown in charts_page, register["key"]
            for chart in map(read_toml, chart_files()):
                if chart["register"] == register["key"]:
                    page = out / "charts" / chart["key"] / "index.html"
                    assert shown in page.read_text(encoding="utf-8"), chart["key"]


def test_the_comparison_sets_two_registers_side_by_side_and_its_note_names_each() -> None:
    names = {content["key"]: content["name"] for content in map(read_toml, register_files())}
    for comparison in map(read_toml, comparison_files()):
        registers = [item["register"] for item in comparison["series"]]
        assert len(registers) == len(set(registers)) == 2
        for key in registers:
            assert names[key] in comparison["note"], key
        assert comparison["note"].startswith("The two registers do not count the same thing.")
        # Since step E7 the note ends by saying that each register's chart is
        # drawn on its own scale, as the build draws it.
        assert comparison["note"].endswith(" Each register's chart below is drawn on its own scale.")


def test_the_repositorys_own_data_passes_as_a_release() -> None:
    result = validate(REPO_ROOT, "data", release=True)
    assert [refusal.line() for refusal in result.refusals] == []


def test_the_repository_builds_every_page_and_names_only_the_texts_it_lacks(
    tmp_path: Path,
) -> None:
    # Step E7 drafts the page texts one file at a time, so this test holds at
    # each step of the way. The build writes every page, and names each fixed
    # page text it needs and does not find. Each text it names is truly not
    # there. The build exits 1 when it names one, and 0 when it names none.
    # The site check refuses the standing lines and the banner while the
    # notices are not there, and nothing once they are.
    import re

    from fleetrecord import build, sitedata
    from fleetrecord.sitecheck import check_site, expected_pages

    outcome = build.build(REPO_ROOT, tmp_path / "preview", preview=True, check=True)
    assert outcome.lines[-1].startswith("build --check: a second build gave the same bytes")
    written = {path.relative_to(tmp_path / "preview").as_posix() for path in (tmp_path / "preview").rglob("*")}
    site = sitedata.load(REPO_ROOT)
    assert set(expected_pages(site)) <= written
    prefix = "build: missing page text: "
    missing = [line.removeprefix(prefix) for line in outcome.lines if line.startswith(prefix)]
    assert outcome.code == (1 if missing else 0), outcome.lines
    for what in missing:
        named = re.fullmatch(r"(?:the (?:section|line) `([^`]+)` of )?(pages/[a-z-]+\.toml)", what)
        assert named, what
        key, name = named.groups()
        page = site.pages.get(name)
        if key is None or page is None:
            assert page is None, what
        elif name == sitedata.NOTICES:
            assert key not in site.notices, what
        else:
            assert page.section(key) is None, what
    refused = {refusal.check for refusal in check_site(tmp_path / "preview", REPO_ROOT)}
    if (REPO_ROOT / sitedata.NOTICES).exists():
        assert refused == set()
    else:
        assert refused == {"S-02", "S-08"}


# The page texts that step E7 drafted for the owner


PAGES = REPO_ROOT / "pages"
PAGE_TEXTS = [
    "about.toml",
    "contribution-policy.toml",
    "corrections-policy.toml",
    "email.toml",
    "notices.toml",
    "updates.toml",
]


def sections_of(name: str) -> dict[str, list[str]]:
    return {section["id"]: section["paragraphs"] for section in read_toml(PAGES / name)["sections"]}


def test_the_page_texts_are_the_six_files_the_spec_names_and_pass_every_check() -> None:
    assert sorted(path.name for path in PAGES.iterdir()) == PAGE_TEXTS
    result = validate(REPO_ROOT, "pages")
    assert [refusal.line() for refusal in result.refusals] == []
    assert result.files == 6


def test_each_page_text_says_an_ai_session_drafted_it_for_the_owners_approval() -> None:
    for name in PAGE_TEXTS:
        text = (PAGES / name).read_text(encoding="utf-8")
        assert "An AI builder session (Claude) drafted" in text, name
        assert "The words are the owner's: the owner approves every word at the merge." in text, name


def test_the_ai_system_and_its_maker_are_named_only_where_the_about_page_must_name_them() -> None:
    # CK-21 asks the section `compiled-with` to name both. CLAUDE.md, hard
    # rule 11, lets a statement of the study's own AI involvement name them.
    # No other page text names them.
    record = read_toml(DATA / "record.toml")["compiled_with"]
    for name in PAGE_TEXTS:
        for key, paragraphs in sections_of(name).items():
            words = " ".join(paragraphs)
            if (name, key) == ("about.toml", "compiled-with"):
                assert record["system"] in words and record["maker"] in words
                continue
            assert record["system"] not in words, (name, key)
            assert record["maker"] not in words, (name, key)


def test_the_about_page_gives_the_owners_handle_alone_and_no_page_text_holds_a_link() -> None:
    # At the merge of step E7, on 2026-11-26, the owner chose to drop the
    # link to the owner's profile. The about page gives the handle alone.
    from fleetrecord import detect

    owner = read_toml(DATA / "record.toml")["owner"]
    paragraphs = sections_of("about.toml")["owner"]
    assert paragraphs == [f"The owner of this study is {owner}.", "The study is a trial. It may stop."]
    for name in PAGE_TEXTS:
        for key, texts in sections_of(name).items():
            assert [link for text in texts for link in detect.links(text)] == [], (name, key)
            assert not any("://" in text for text in texts), (name, key)


def test_the_about_page_says_the_study_is_a_trial_that_may_stop_with_no_date() -> None:
    words = " ".join(sections_of("about.toml")["owner"])
    assert "The study is a trial. It may stop." in words
    import re

    assert not re.search(r"\d{4}", words.replace(read_toml(DATA / "record.toml")["owner"], ""))


def test_the_home_page_shows_two_or_three_sentences_of_what_the_study_is() -> None:
    sentences = [part for text in sections_of("about.toml")["the-study"] for part in text.split(". ")]
    assert 2 <= len(sentences) <= 3


# The home page while the site has the charts alone
#
# On 2026-12-01 the owner saw the home page say that the study's parts are
# "charts of counts from public registers, pages on claimed AI-agent attacks,
# and a registry of fleet sightings". The site opens with the charts alone, so
# it has only the first. The owner's words were "fix the home page wording
# now". The home page shows the paragraphs of the about page's section
# `the-study`. Step E13 builds the pages of the entries. When it does, these
# tests fail, and the words are looked at again.

# Words that name a part of the study that the site does not publish while it
# has no page of entries: the attack entries, the registry of fleet sightings
# and its records, the methods guide, the corrections page, the change-log
# page and the email.
UNPUBLISHED_PART = r"attack|fleet|sighting|registry|\bentr(?:y|ies)\b|\brecords?\b|\bmethods?\b|guide|correction|change.log|email"

# The folders of the entries and the guide, and the addresses of their pages.
ENTRY_FOLDERS = ("fleets", "adjacent", "attacks", "methods", "guide")
ENTRY_PAGES = ("fleets/", "adjacent/", "attacks/", "methods/", "corrections/", "changes/")


def sentences_of(paragraphs: list[str]) -> list[str]:
    import re

    return [part for text in paragraphs for part in re.split(r"(?<=\.)\s+", text) if part]


def test_the_site_has_no_published_entry_and_no_page_of_entries_yet() -> None:
    # The tests below hold the words to a site with the charts alone. A
    # `draft` entry is never published, so step E10 may write drafts and this
    # test still holds. It fails once an entry leaves the state `draft`, or
    # the build writes a page of entries.
    from fleetrecord import build

    for folder in ENTRY_FOLDERS:
        for path in sorted((DATA / folder).glob("*.toml")):
            assert read_toml(path)["publication"]["state"] == "draft", path.name
    assert not [target for _, target in build.NAVIGATION if target.startswith(ENTRY_PAGES)]


def test_the_home_page_names_a_part_the_site_does_not_publish_only_to_say_it_is_not_published() -> None:
    import re

    paragraphs = sections_of("about.toml")["the-study"]
    for sentence in sentences_of(paragraphs):
        if re.search(UNPUBLISHED_PART, sentence, flags=re.IGNORECASE):
            assert "not published" in sentence, sentence
    # It says what the site publishes: the charts, and the page where the
    # registers disagree.
    words = " ".join(paragraphs)
    assert "charts of counts from public registers" in words
    assert "where the registers disagree" in words


def test_a_build_of_the_repository_shows_on_its_home_page_only_what_the_site_publishes(tmp_path: Path) -> None:
    import html
    import re

    from fleetrecord import build

    out = tmp_path / "preview"
    assert build.build(REPO_ROOT, out, preview=True).code in (0, 1)
    home = (out / "index.html").read_text(encoding="utf-8")
    # The words of the study stand in the page's main part, above the latest chart.
    main = home[home.index("<main") : home.index("<h2>The latest chart</h2>")]
    shown = [html.unescape(text) for text in re.findall(r"<p>(.*?)</p>", main, flags=re.DOTALL)]
    assert shown == sections_of("about.toml")["the-study"]
    for sentence in sentences_of(shown):
        if re.search(UNPUBLISHED_PART, sentence, flags=re.IGNORECASE):
            assert "not published" in sentence, sentence


# The parts of the study that the about page names, and that the site does
# not have while no entry is published.
UNPUBLISHED_PAGES = ("the registry", "the methods guide", "the corrections page", "the change-log page")


def test_the_about_page_says_no_entry_is_published_yet_and_that_the_ai_systems_maker_may_appear() -> None:
    # Until 2026-12-01 the section `compiled-with` said that the maker of the
    # AI system "appears in this study's records". No record is published, so
    # that was not true of the site. A rule on how entries are handled is true
    # as a rule, and stays. CLAUDE.md, hard rule 11, keeps the maker's name
    # out of comments, so the test reads it from the record file.
    sections = sections_of("about.toml")
    assert sections["what-it-is"][0] == "No entry is published yet."
    record = read_toml(DATA / "record.toml")["compiled_with"]
    compiled = " ".join(sections["compiled-with"])
    assert f"{record['maker']} may appear in this study's entries. No entry is published yet." in compiled
    assert f"An entry that names {record['maker']} is treated like any other." in compiled
    assert f"Every entry page that names {record['maker']} says so, and links to this page." in compiled
    everything = " ".join(" ".join(paragraphs) for paragraphs in sections.values())
    assert "appears in this study's records" not in everything
    assert "The owner reviews every entry before it is published." in everything


def test_a_section_of_the_about_page_that_names_a_part_the_site_lacks_says_it_is_not_published() -> None:
    import re

    # "Not published yet" says that a part is not there today. The section
    # `what-it-is` also says that a gap in the numbering is an ID given to a
    # case that "was not published", which says nothing of the kind.
    for key, paragraphs in sections_of("about.toml").items():
        words = " ".join(paragraphs)
        named = [part for part in UNPUBLISHED_PAGES if part in words.lower()]
        if named:
            assert re.search(r"\b(?:is|are) not published yet\.|\bNo entry is published yet\.", words), (key, named)
    sections = sections_of("about.toml")
    assert "The methods guide is not published yet." in sections["not-security-advice"]
    # The section `corrections` still says where corrections are logged, as
    # the spec's table for the about page asks.
    assert sections["corrections"][1] == (
        "Every correction is logged in public, with its date, in the change log. "
        "The corrections page and the change-log page are not published yet."
    )


def test_the_about_page_says_what_a_count_is_as_the_credit_and_the_change_notice_say_it() -> None:
    # Until 2026-12-01 the section `registers` began "Every count in this
    # study is one register's count for one month". Since the quiet launch,
    # each credit stands with the line "Counted by month by this study from
    # the register's data.", and the sentence on the date of the data says
    # what each count is in the spec's own terms. The about page now says
    # the same, as step E8a's report suggested.
    from fleetrecord import build

    first = sections_of("about.toml")["registers"][0]
    assert first == (
        "Every count in this study is the number of items one register lists for one month, as "
        "the register stood on the day its data was fetched. This study counts them by month "
        "from the register's data."
    )
    assert "register's count" not in " ".join(sections_of("about.toml")["registers"])
    # The credit's two sentences, and the about page, say what a count is in
    # the same words. The repository's own latest count files give the dates.
    from fleetrecord import sitedata

    site = sitedata.load(REPO_ROOT)
    assert site.charts
    for one in site.charts:
        assert build.fetched_words(one.counts).startswith(
            "Each count is the number of items the register lists for that month"
        )
    assert "the number of items one register lists for one month" in first
    assert build.COUNTED == "Counted by month by this study from the register's data."
    assert "by month from the register's data." in first


def test_the_contribution_policy_takes_no_contributions_for_the_first_publication() -> None:
    sections = sections_of("contribution-policy.toml")
    words = " ".join(" ".join(paragraphs) for paragraphs in sections.values())
    assert "This study takes corrections to what it publishes." in words
    assert "For its first publication it takes no other contributions." in words
    assert "Corrections go through this page." in words


def test_the_contact_is_the_public_repositorys_issues_named_in_words_until_the_address_exists() -> None:
    # Asked "Until the address exists, use the repository's GitHub issues as
    # the contact?", the owner answered "Use issues for now" on 2026-12-01.
    # CK-10 refuses the address of the issues as a run of 32 or more
    # characters, so the section names the repository in words, with no link.
    owner = read_toml(DATA / "record.toml")["owner"]
    contact = sections_of("contribution-policy.toml")["contact"]
    assert contact == [
        f"Corrections go to the issues of the study's public repository on GitHub, {owner}/ai-security-incidents.",
        "An issue is public. Anyone can read it. Put no private detail in an issue.",
        "Opening an issue needs a GitHub account. There is no private way to write to the study yet.",
    ]
    # The repository is the one the record file's site address is the GitHub
    # Pages address of.
    site_url = read_toml(DATA / "record.toml")["site_url"]
    assert site_url == f"https://{owner.lower()}.github.io/ai-security-incidents/"


def test_the_emails_fixed_words_leave_out_how_to_stop_until_the_owner_chooses_a_service() -> None:
    from fleetrecord import mail

    sections = sections_of("email.toml")
    assert sorted(sections) == sorted(key for key in mail.NEEDED if key != mail.STOP)


def test_a_build_of_the_repository_names_no_missing_text_and_its_report_page_gives_the_contact(
    tmp_path: Path,
) -> None:
    # Until 2026-12-01 the build named the section `contact` as missing, and
    # exited 1. The section is there now, so a release build exits 0.
    from fleetrecord import build
    from fleetrecord.sitecheck import check_site

    outcome = build.build(REPO_ROOT, tmp_path / "preview", preview=True, check=True)
    assert outcome.code == 0, outcome.lines
    assert [line for line in outcome.lines if line.startswith("build: missing page text: ")] == []
    assert check_site(tmp_path / "preview", REPO_ROOT) == []
    release = build.build(REPO_ROOT, tmp_path / "release")
    assert release.code == 0, release.lines
    assert check_site(tmp_path / "release", REPO_ROOT) == []
    report = (tmp_path / "release" / "report" / "index.html").read_text(encoding="utf-8")
    assert '<section id="contact"><h2>Contact</h2>' in report
    assert "public repository on GitHub, 11thNomad/ai-security-incidents.</p>" in report
    assert 'class="missing"' not in report


def test_the_email_of_an_invented_update_on_the_real_data_names_only_how_to_stop_as_missing(
    tmp_path: Path,
) -> None:
    # The repository has no list of updates: which update comes first is the
    # owner's choice. A copy of its data and page texts, with an invented
    # update that exists only in this test's folder, shows the form the email
    # takes with the real data.
    import shutil

    from fleetrecord import mail

    root = tmp_path / "copy"
    shutil.copytree(DATA, root / "data")
    shutil.copytree(PAGES, root / "pages")
    chart = sorted(path.stem for path in chart_files())[0]
    (root / "data" / "updates.toml").write_text(
        f'# Invented example.\n[[update]]\nn = 1\ndate = 2026-11-25\nchart = "{chart}"\n',
        encoding="utf-8",
    )
    outcome = mail.write_email(root, 1, tmp_path / "email")
    assert outcome.code == 1
    assert [line for line in outcome.lines if line.startswith("email: missing text: ")] == [
        "email: missing text: the section `stop` of pages/email.toml"
    ]
    assert not (REPO_ROOT / "data" / "updates.toml").exists()


def test_the_email_of_an_invented_update_on_the_real_data_gives_each_note_and_the_line_on_ai_help(
    tmp_path: Path,
) -> None:
    # The correction after step E7 added the chart's note and the line on AI
    # help to what the email holds. Each chart of the repository goes in an
    # invented update that exists only in this test's folder.
    import email
    import email.policy
    import shutil

    from fleetrecord import mail

    ai_help = " ".join(sections_of("email.toml")[mail.AI_HELP])
    assert ai_help == " ".join(sections_of("notices.toml")["ai_help"])
    for number, path in enumerate(sorted(chart_files()), start=1):
        root = tmp_path / path.stem
        shutil.copytree(DATA, root / "data")
        shutil.copytree(PAGES, root / "pages")
        (root / "data" / "updates.toml").write_text(
            f'# Invented example.\n[[update]]\nn = 1\ndate = 2026-11-25\nchart = "{path.stem}"\n',
            encoding="utf-8",
        )
        out = tmp_path / f"email-{number}"
        mail.write_email(root, 1, out)
        message = email.message_from_bytes((out / "email-1.eml").read_bytes(), policy=email.policy.default)
        text = message.get_body(("plain",)).get_content().replace("\r\n", "\n")
        chart = read_toml(path)
        register = read_toml(DATA / "registers" / f"{chart['register']}.toml")
        for words in (chart.get("note"), register.get("note"), ai_help):
            if words:
                assert text.count(words) == 1, (path.name, words)
