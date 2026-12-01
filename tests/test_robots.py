"""Check the second reading of a robots file, by RFC 9309's own rules.

`fleetrecord/robots.py` reads a robots file as the RFC says, and the fetch
command fetches an address only when that reading and the standard library's
parser both allow it. These tests hold the reading to the RFC's own examples
first: section 5's two examples, and the figures of sections 2.2.1, 2.2.2 and
2.2.3. The robots files in those examples are the RFC's. Their hosts are
`.example` hosts here, and the user agents other than the RFC's crawler names
are invented.

Then they hold it to each rule the module states, and to each case the RFC
leaves open, as the module reads it.

The tests open no connection and make no model calls. The command's tests,
in `tests/test_fetch.py`, show where this reading and the library's disagree.

Written by an AI builder session (Claude) for the correction after step E4.
An AI builder session opened RFC 9309 on 2026-11-23 and read it in full
before the module and these tests were written.
"""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from fleetrecord import imports, robots

HOST = "https://www.site.example"


def allowed(text: str, agent: str, path: str) -> bool:
    return robots.allows(text, agent, HOST + path)


# Section 5.1, "Simple Example": four groups, read for each crawler it names
# and for one it does not name. The RFC ends the file with a line `EOF`, to
# mark where the file ends. That line is not part of the file, and is left out.

SIMPLE = """\
User-Agent: *
Disallow: *.gif$
Disallow: /example/
Allow: /publications/

User-Agent: foobot
Disallow:/
Allow:/example/page.html
Allow:/example/allowed.gif

User-Agent: barbot
User-Agent: bazbot
Disallow: /example/page.html

User-Agent: quxbot
"""


@pytest.mark.parametrize(
    ("path", "fetched"),
    [
        ("/publications/", True),
        ("/publications/report.html", True),
        ("/example/", False),
        ("/example/page.html", False),
        ("/picture.gif", False),
        ("/deep/down/picture.gif", False),
        # A `.gif` suffix, and not merely `.gif` inside the path.
        ("/picture.gif.html", True),
        ("/other.html", True),
        ("/", True),
    ],
)
def test_the_rfcs_simple_example_for_a_crawler_it_does_not_name(path: str, fetched: bool) -> None:
    # "A group that's relevant to all user agents that don't have an
    # explicitly defined matching group."
    assert allowed(SIMPLE, "otherbot/1.0 (invented)", path) is fetched


@pytest.mark.parametrize(
    ("path", "fetched"),
    [
        ("/example/page.html", True),
        ("/example/allowed.gif", True),
        ("/example/other.html", False),
        ("/publications/", False),
        ("/", False),
    ],
)
def test_the_rfcs_simple_example_for_foobot(path: str, fetched: bool) -> None:
    # "The crawler only has access to two URL path prefixes on the site --
    # /example/page.html and /example/allowed.gif." Its rules have no space
    # after the colon, which the RFC says is acceptable.
    assert allowed(SIMPLE, "foobot", path) is fetched


@pytest.mark.parametrize("agent", ["barbot", "bazbot", "BazBot/2 (invented)"])
def test_the_rfcs_simple_example_for_barbot_and_bazbot(agent: str) -> None:
    # One group for two crawlers: only `/example/page.html` is disallowed.
    assert allowed(SIMPLE, agent, "/example/page.html") is False
    assert allowed(SIMPLE, agent, "/example/page.html.old") is False
    assert allowed(SIMPLE, agent, "/example/other.html") is True
    # The `*` group's rules do not reach a crawler that has a group of its own.
    assert allowed(SIMPLE, agent, "/picture.gif") is True


def test_the_rfcs_simple_example_for_quxbot() -> None:
    # "An empty group at the end of the file. The crawler has unrestricted
    # access to the URLs on the site."
    for path in ("/", "/example/page.html", "/picture.gif", "/publications/"):
        assert allowed(SIMPLE, "quxbot", path) is True, path


# Section 5.2, "Longest Match".

LONGEST = """\
User-Agent: foobot
Allow: /example/page/
Disallow: /example/page/disallowed.gif
"""


def test_the_rfcs_longest_match_example() -> None:
    assert allowed(LONGEST, "foobot", "/example/page/disallowed.gif") is False
    assert allowed(LONGEST, "foobot", "/example/page/other.gif") is True
    assert allowed(LONGEST, "foobot", "/example/") is True


def test_the_address_the_longest_match_examples_words_name() -> None:
    # The words under the example name the address `.../disallow.gif`, and
    # the rule ends `disallowed.gif`. By section 2.2.2, a rule matches only
    # when the end of its path is reached before the octets differ. So the
    # rule does not match that address, the allow rule does, and the address
    # is allowed. The example seems to mean `disallowed.gif`, which the test
    # above checks. The report of the correction after step E4 notes this.
    assert allowed(LONGEST, "foobot", "/example/page/disallow.gif") is True


# Section 2.2.1: groups.


def test_two_groups_for_one_crawler_are_combined() -> None:
    # Figure 2.
    text = "user-agent: ExampleBot\ndisallow: /foo\ndisallow: /bar\n\nuser-agent: ExampleBot\ndisallow: /baz\n"
    for path in ("/foo", "/bar", "/baz"):
        assert allowed(text, "ExampleBot", path) is False, path
    assert allowed(text, "ExampleBot", "/qux") is True


def test_with_no_group_of_its_own_a_crawler_obeys_the_star_group() -> None:
    # Figure 3.
    text = "user-agent: *\ndisallow: /foo\ndisallow: /bar\n\nuser-agent: BazBot\ndisallow: /baz\n"
    assert allowed(text, "ExampleBot", "/foo") is False
    assert allowed(text, "ExampleBot", "/bar") is False
    assert allowed(text, "ExampleBot", "/baz") is True
    assert allowed(text, "BazBot", "/baz") is False
    assert allowed(text, "BazBot", "/foo") is True


def test_with_no_group_that_applies_no_rule_applies() -> None:
    assert allowed("user-agent: BazBot\ndisallow: /\n", "ExampleBot", "/") is True
    assert allowed("", "ExampleBot", "/") is True
    assert allowed("# comments only\n", "ExampleBot", "/") is True


def test_the_product_token_is_matched_without_regard_to_case() -> None:
    assert allowed("User-agent: EXAMPLEBOT\nDisallow: /\n", "examplebot", "/a") is False
    assert allowed("User-agent: examplebot\nDisallow: /\n", "ExampleBot/0.1", "/a") is False


def test_a_group_is_matched_by_the_whole_product_token() -> None:
    # A part of the token is not the token.
    text = "User-agent: Example\nDisallow: /\n\nUser-agent: *\nDisallow:\n"
    assert allowed(text, "ExampleBot", "/a") is True
    text = "User-agent: ExampleBotTwo\nDisallow: /\n"
    assert allowed(text, "ExampleBot", "/a") is True


def test_two_star_groups_are_combined() -> None:
    text = "User-agent: *\nDisallow: /private/\n\nUser-agent: *\nDisallow: /data/\n"
    assert allowed(text, "otherbot", "/data/x") is False
    assert allowed(text, "otherbot", "/private/x") is False


def test_a_group_may_name_several_crawlers_and_empty_lines_may_stand_inside_it() -> None:
    # The grammar lets empty lines stand among the user-agent lines and among
    # the rules of a group.
    text = "User-agent: onebot\n\nUser-agent: twobot\n\nDisallow: /a\n\nDisallow: /b\n"
    for agent in ("onebot", "twobot"):
        assert allowed(text, agent, "/a") is False, agent
        assert allowed(text, agent, "/b") is False, agent
        assert allowed(text, agent, "/c") is True, agent


def test_a_user_agent_line_after_a_rule_starts_a_new_group() -> None:
    text = "User-agent: onebot\nDisallow: /a\nUser-agent: twobot\nDisallow: /b\n"
    assert allowed(text, "onebot", "/b") is True
    assert allowed(text, "twobot", "/a") is True
    # An empty rule is a rule, and ends the user-agent lines all the same.
    text = "User-agent: onebot\nDisallow:\nUser-agent: twobot\nDisallow: /\n"
    assert allowed(text, "onebot", "/a") is True


def test_another_record_neither_starts_nor_ends_a_group() -> None:
    # Section 2.2.4: a Sitemaps record must not end a group.
    text = (
        "User-agent: onebot\nSitemap: https://www.site.example/map.xml\nUser-agent: twobot\n"
        "Crawl-delay: 5\nDisallow: /a\nSitemap: https://www.site.example/other.xml\nDisallow: /b\n"
    )
    for agent in ("onebot", "twobot"):
        assert allowed(text, agent, "/a") is False, agent
        assert allowed(text, agent, "/b") is False, agent


def test_a_rule_before_the_first_user_agent_line_is_passed_over() -> None:
    text = "Disallow: /\nUser-agent: *\nDisallow: /private/\n"
    assert allowed(text, "otherbot", "/data/x") is True
    assert allowed(text, "otherbot", "/private/x") is False


def test_a_line_that_is_not_a_record_is_passed_over() -> None:
    text = "User-agent: *\nthis line is not a record\nDisallow: /a\n"
    assert allowed(text, "otherbot", "/a") is False


# Section 2.2.2: allow and disallow lines.


def test_the_longest_match_wins_whatever_the_order() -> None:
    for text in (
        "User-agent: *\nAllow: /\nDisallow: /data/\n",
        "User-agent: *\nDisallow: /data/\nAllow: /\n",
    ):
        assert allowed(text, "otherbot", "/data/x") is False, text
        assert allowed(text, "otherbot", "/other") is True, text
    for text in (
        "User-agent: *\nDisallow: /\nAllow: /data/\n",
        "User-agent: *\nAllow: /data/\nDisallow: /\n",
    ):
        assert allowed(text, "otherbot", "/data/x") is True, text
        assert allowed(text, "otherbot", "/other") is False, text


def test_an_allow_rule_wins_over_a_disallow_rule_of_the_same_length() -> None:
    text = "User-agent: *\nDisallow: /page\nAllow: /page\n"
    assert allowed(text, "otherbot", "/page") is True
    text = "User-agent: *\nDisallow: /p*ge\nAllow: /pa*e\n"
    assert allowed(text, "otherbot", "/page") is True


def test_matching_starts_at_the_first_octet_of_the_path() -> None:
    text = "User-agent: *\nDisallow: /data/\n"
    assert allowed(text, "otherbot", "/data/x") is False
    assert allowed(text, "otherbot", "/old/data/x") is True
    # A pattern that does not start with `/` or `*` never matches.
    assert allowed("User-agent: *\nDisallow: data/\n", "otherbot", "/data/x") is True


def test_matching_is_case_sensitive() -> None:
    text = "User-agent: *\nDisallow: /Data/\n"
    assert allowed(text, "otherbot", "/data/x") is True
    assert allowed(text, "otherbot", "/Data/x") is False


def test_an_empty_rule_matches_nothing() -> None:
    assert allowed("User-agent: *\nDisallow:\n", "otherbot", "/a") is True
    assert allowed("User-agent: *\nDisallow: \t\n", "otherbot", "/a") is True
    # An empty allow rule does not open what a disallow rule closes.
    assert allowed("User-agent: *\nDisallow: /\nAllow:\n", "otherbot", "/a") is False


def test_with_no_rule_that_matches_the_address_is_allowed() -> None:
    assert allowed("User-agent: *\nDisallow: /a\n", "otherbot", "/b") is True
    assert allowed("User-agent: *\n", "otherbot", "/b") is True


def test_the_robots_file_itself_is_always_allowed() -> None:
    assert robots.allows("User-agent: *\nDisallow: /\n", "otherbot", HOST + "/robots.txt") is True
    assert robots.allows("User-agent: *\nDisallow: /\n", "otherbot", HOST + "/robots.txt.old") is False


def test_the_query_is_part_of_the_path_matched() -> None:
    # Figure 4, first row: `/foo/bar?baz=quz`.
    text = "User-agent: *\nDisallow: /foo/bar?baz=quz\n"
    assert allowed(text, "otherbot", "/foo/bar?baz=quz") is False
    assert allowed(text, "otherbot", "/foo/bar?baz=other") is True
    assert allowed(text, "otherbot", "/foo/bar") is True
    assert allowed("User-agent: *\nDisallow: /*?\n", "otherbot", "/foo/bar?baz=quz") is False
    assert allowed("User-agent: *\nDisallow: /*?\n", "otherbot", "/foo/bar") is True


def test_an_address_with_no_path_is_matched_as_slash() -> None:
    assert robots.allows("User-agent: *\nDisallow: /$\n", "otherbot", HOST) is False
    assert robots.path_of(HOST) == "/"


# Section 2.2.2, figure 4: percent-encoding. Each pair is a pattern and an
# address path that it must match.

ENCODED = [
    # The second row: the reserved characters of a query value, encoded.
    ("/foo/bar?baz=https%3A%2F%2Ffoo.bar", "/foo/bar?baz=https%3A%2F%2Ffoo.bar"),
    ("/foo/bar?baz=https%3A%2F%2Ffoo.bar", "/foo/bar?baz=https%3a%2f%2ffoo.bar"),
    # The third and fourth rows: a character outside ASCII, as its UTF-8 octets.
    ("/foo/bar/\u30c4", "/foo/bar/%E3%83%84"),
    ("/foo/bar/%E3%83%84", "/foo/bar/%E3%83%84"),
    ("/foo/bar/%e3%83%84", "/foo/bar/%E3%83%84"),
    ("/foo/bar/\u30c4", "/foo/bar/%e3%83%84"),
    # The fifth row: unreserved characters, encoded, are matched as themselves.
    ("/foo/bar/baz", "/foo/bar/%62%61%7A"),
    ("/foo/bar/%62%61%7A", "/foo/bar/baz"),
    ("/foo/bar/%62%61%7a", "/foo/bar/%62a%7A"),
]


@pytest.mark.parametrize(("pattern", "path"), ENCODED)
def test_a_pattern_matches_the_same_path_however_it_is_encoded(pattern: str, path: str) -> None:
    assert allowed(f"User-agent: *\nDisallow: {pattern}\n", "otherbot", path) is False


def test_an_encoded_reserved_character_is_not_the_character_itself() -> None:
    # `%2F` is a reserved character, encoded. It stays encoded, and does not
    # match a plain `/`.
    assert allowed("User-agent: *\nDisallow: /a%2Fb\n", "otherbot", "/a/b") is True
    assert allowed("User-agent: *\nDisallow: /a/b\n", "otherbot", "/a%2Fb") is True


def test_the_length_of_a_rule_is_counted_once_it_is_encoded() -> None:
    # The allow rule is 6 characters as written, and 14 octets once encoded.
    # The disallow rule is 11 octets either way. Both match the address. The
    # allow rule is the longer once encoded, so it wins.
    text = "User-agent: *\nDisallow: /foo/%E3%83\nAllow: /foo/\u30c4\n"
    assert allowed(text, "otherbot", "/foo/%E3%83%84") is True
    assert robots.pattern_of("/foo/\u30c4") == "/foo/%E3%83%84"
    assert len(robots.pattern_of("/foo/%E3%83")) == 11


# Section 2.2.3: special characters.


def test_a_hash_starts_a_comment() -> None:
    # Figure 5: `allow: / # comment in line` and a comment on its own line.
    text = "# comment on its own line\nUser-agent: *\ndisallow: / # comment in line\n"
    assert allowed(text, "otherbot", "/a") is False
    # The comment is not part of the pattern.
    assert robots.groups(text)[0].rules == [robots.Rule(False, "/")]
    text = "User-agent: * # every crawler\nDisallow: /a\n"
    assert allowed(text, "otherbot", "/a") is False


def test_a_dollar_at_the_end_of_a_pattern_ends_the_match() -> None:
    # Figure 5: `allow: /this/path/exactly$`.
    text = "User-agent: *\nDisallow: /this/path/exactly$\n"
    assert allowed(text, "otherbot", "/this/path/exactly") is False
    assert allowed(text, "otherbot", "/this/path/exactly/more") is True
    assert allowed(text, "otherbot", "/this/path/exactlyx") is True


def test_a_star_stands_for_any_run_of_characters() -> None:
    # Figure 5: `allow: /this/*/exactly`.
    text = "User-agent: *\nDisallow: /this/*/exactly\n"
    assert allowed(text, "otherbot", "/this/one/exactly") is False
    assert allowed(text, "otherbot", "/this/one/two/exactly") is False
    assert allowed(text, "otherbot", "/this//exactly") is False
    assert allowed(text, "otherbot", "/this/exactly") is True
    # A `*` may stand for the `/` too, as section 5.1 says of `*.gif$`.
    assert allowed("User-agent: *\nDisallow: /a*b\n", "otherbot", "/a/x/b") is False


def test_a_star_or_a_dollar_meant_as_itself_is_written_encoded() -> None:
    # Figure 6, with an `.example` host for the RFC's.
    text = "User-agent: *\nDisallow: /path/file-with-a-%2A.html\n"
    assert allowed(text, "otherbot", "/path/file-with-a-*.html") is False
    assert allowed(text, "otherbot", "/path/file-with-a-b.html") is True
    text = "User-agent: *\nDisallow: /path/foo-%24\n"
    assert allowed(text, "otherbot", "/path/foo-$") is False
    assert allowed(text, "otherbot", "/path/foo-") is True


def test_a_dollar_that_is_not_last_is_a_plain_dollar() -> None:
    # The RFC gives `$` as the end of the pattern. One that is not last is
    # read as the character itself.
    text = "User-agent: *\nDisallow: /a$b\n"
    assert allowed(text, "otherbot", "/a$b") is False
    assert allowed(text, "otherbot", "/a") is True
    assert robots.pattern_of("/a$b$") == "/a%24b$"


# Lines, keys and spaces (section 2.2, the grammar).


@pytest.mark.parametrize("end", ["\n", "\r\n", "\r"])
def test_each_of_the_three_line_ends_ends_a_line(end: str) -> None:
    text = end.join(["User-agent: *", "Disallow: /a", "Disallow: /b", ""])
    assert allowed(text, "otherbot", "/a") is False
    assert allowed(text, "otherbot", "/b") is False


def test_keys_are_matched_without_regard_to_case_and_spaces_and_tabs_are_trimmed() -> None:
    text = "  USER-AGENT \t:\t*  \n\tdIsAlLoW :  /a \t\n"
    assert allowed(text, "otherbot", "/a") is False
    assert allowed(text, "otherbot", "/b") is True


def test_a_space_inside_a_pattern_is_part_of_it() -> None:
    # The grammar has no space inside a pattern. One that stands there is
    # kept, and so never matches an address the command would ask for.
    assert allowed("User-agent: *\nDisallow: /a b\n", "otherbot", "/a") is True


# The cases the RFC leaves open, as the module reads them.


@pytest.mark.parametrize(
    ("agent", "token"),
    [
        ("example-study-fetch/1 (the fetch command of the Example Study)", "example-study-fetch"),
        ("ExampleBot", "ExampleBot"),
        ("Example_Bot-2", "Example_Bot-"),
        ("example study fetch", "example"),
        ("(compatible; ExampleBot/0.1)", ""),
        ("", ""),
    ],
)
def test_the_product_token_is_the_start_of_the_user_agent(agent: str, token: str) -> None:
    assert robots.product_token(agent) == token


def test_a_user_agent_with_no_product_token_obeys_only_the_star_group() -> None:
    text = "User-agent: compatible\nDisallow: /\n\nUser-agent: *\nDisallow: /a\n"
    assert allowed(text, "(compatible; ExampleBot/0.1)", "/b") is True
    assert allowed(text, "(compatible; ExampleBot/0.1)", "/a") is False
    # An empty user-agent line names nobody, even a crawler with no token.
    assert allowed("User-agent:\nDisallow: /\n", "(invented)", "/b") is True


def test_a_user_agent_line_names_the_product_token_at_the_start_of_its_value() -> None:
    # A value with a version after the token names the token, as the user
    # agent in the RFC's first figure does.
    text = "User-agent: ExampleBot/0.1\nDisallow: /\n"
    assert allowed(text, "examplebot", "/a") is False
    assert robots.groups(text)[0].agents == ["examplebot"]
    # A value that only starts with `*` is not the `*` group.
    assert robots.groups("User-agent: *bot\nDisallow: /\n")[0].agents == [""]
    assert allowed("User-agent: *bot\nDisallow: /\n", "otherbot", "/a") is True


def test_the_fixtures_user_agent_finds_its_own_group() -> None:
    agent = "example-study-fetch/1 (the fetch command of the Example Study; contact: the owner, through study.example)"
    text = "User-agent: *\nDisallow:\n\nUser-agent: Example-Study-Fetch\nDisallow: /data/\n"
    assert allowed(text, agent, "/data/incidents.csv") is False
    assert allowed(text, agent, "/other") is True


# Robustness: a robots file is not to be trusted (section 3).


def test_many_stars_do_not_make_the_matching_slow() -> None:
    # A pattern that would make a backtracking regular expression run for a
    # very long time. The module's matching takes no more steps than the two
    # lengths multiplied.
    text = "User-agent: *\nDisallow: /" + "*a" * 200 + "b\n"
    path = "/" + "a" * 2000
    started = time.perf_counter()
    assert allowed(text, "otherbot", path) is True
    assert time.perf_counter() - started < 5


def test_a_pattern_that_matches_the_whole_path_or_only_its_start() -> None:
    assert robots.matches("/a*", "/abc") is True
    assert robots.matches("/a*c$", "/abc") is True
    assert robots.matches("/a*c$", "/abcd") is False
    assert robots.matches("*", "/") is True
    assert robots.matches("$", "/") is False
    assert robots.matches("/abc", "/ab") is False


def test_the_module_reads_text_and_opens_nothing() -> None:
    source = Path(robots.__file__).read_text(encoding="utf-8")
    assert imports.network_imports(source) == []
