"""Check the detectors behind CK-07, CK-10 and CK-11.

Every address and every credential-shaped string here is invented and is put
together at run time, so that this file holds none. The IP addresses come from
the blocks reserved for documentation, and the host names end in `.example`.

The tests run offline and make no model calls.

Written by an AI builder session (Claude) in step E2.
"""

from __future__ import annotations

import pytest

from fleetrecord import detect

# Invented addresses from the documentation blocks.
V4 = ".".join(["192", "0", "2", "17"])
V6 = ":".join(["2001", "db8", "", "5"])
V6_FULL = ":".join(["2001", "db8", "0", "0", "0", "0", "0", "5"])
# The shortest form an address can take: two colons and one digit.
V6_SHORTEST = ":".join(["", "", "1"])

SCHEME = "https" + "://"


# CK-07: IP addresses


@pytest.mark.parametrize(
    "sample",
    [
        V4,
        f"see {V4}.",
        f"{V4}:8080",
        f"{V4}/24",
        f"{SCHEME}{V4}/path",
        f"host{V4}",
        f"{V4}th",
        V4.replace(".", "[.]"),
        V4.replace(".", "(.)"),
        V4.replace(".", "{.}"),
        V4.replace(".", " dot "),
        V4.replace(".", " DOT "),
        V4.replace(".", "[dot]"),
        V4.replace(".", "(dot)"),
        V4.replace(".", " [dot] "),
    ],
)
def test_an_ipv4_address_is_found(sample: str) -> None:
    assert len(detect.ipv4_addresses(sample)) == 1, sample


@pytest.mark.parametrize(
    "sample",
    [
        V6,
        f"at {V6},",
        f"at {V6}: seen twice",
        V6_FULL,
        V6_FULL.upper(),
        f"{V6}/32",
        f"{SCHEME}[{V6}]/path",
        f"[{V6}]:443",
        V6.replace(":", "[:]"),
        V6.replace(":", "(:)"),
        V6_SHORTEST,
    ],
)
def test_an_ipv6_address_is_found(sample: str) -> None:
    assert len(detect.ipv6_addresses(sample)) == 1, sample


@pytest.mark.parametrize(
    "sample",
    [
        "Python 3.11 or later, TOML 1.0.0, template v0.1.0",
        "fetched on 2031-05-02 at 06:10:00",
        "sections 1.2.3.4.5 of a long document",
        "999.999.999.999",
        "61 addresses, by the finders' count",
        "Example Open Data Licence 1.0.",
        "a decade of added, faded, cafe: bad::words",
        'separators=(",", ":")',
        "tests/test_detect.py::test_name",
        "about 4,000 posts over 3 weeks",
        "",
    ],
)
def test_ordinary_text_holds_no_ip_address(sample: str) -> None:
    assert detect.ipv4_addresses(sample) == [], sample
    assert detect.ipv6_addresses(sample) == [], sample


def test_the_two_families_are_told_apart() -> None:
    assert detect.ipv4_addresses(V6) == []
    assert detect.ipv6_addresses(V4) == []


# CK-10: credential-shaped strings

FAKE = "FAKE"
FAKE_VALUE = "-".join([FAKE, "not", "real"])  # 13 characters, no space
HYPHENS = "-" * 5
PRIVATE_KEY_LINE = f"{HYPHENS}BEGIN {FAKE} PRIVATE " + f"KEY{HYPHENS}"
LONG_RUN = (FAKE + "0") * 7  # 35 characters, letters and digits


@pytest.mark.parametrize(
    "sample",
    [
        PRIVATE_KEY_LINE,
        f"first line\n{PRIVATE_KEY_LINE}\nlast line",
        PRIVATE_KEY_LINE.lower(),
        f"-- the {FAKE} private " + "key --",
    ],
)
def test_a_private_key_line_is_found(sample: str) -> None:
    assert detect.credential_shapes(sample) == [detect.PRIVATE_KEY_LINE], sample


@pytest.mark.parametrize("word", ["password", "secret", "token", "authorization"])
@pytest.mark.parametrize("separator", ["=", ":", " = ", ": "])
def test_a_named_secret_is_found(word: str, separator: str) -> None:
    sample = f"the {word}{separator}{FAKE_VALUE} was posted"
    assert detect.credential_shapes(sample) == [detect.NAMED_SECRET], sample


@pytest.mark.parametrize(
    "sample",
    [
        "api key" + "=" + FAKE_VALUE,
        "api_key" + "=" + FAKE_VALUE,
        "API-KEY" + ": " + FAKE_VALUE,
        "apikey" + ":" + FAKE_VALUE,
        "access_token" + "=" + FAKE_VALUE,
        "client_secret" + "=" + FAKE_VALUE,
        "PASSWORD" + "=" + FAKE_VALUE,
        '"password"' + ": " + f'"{FAKE_VALUE}"',
    ],
)
def test_a_named_secret_is_found_however_the_word_is_written(sample: str) -> None:
    assert detect.credential_shapes(sample) == [detect.NAMED_SECRET], sample


# One more word may stand between the name and the value, as the scheme word
# does in an authorization line. The spec gained this on 2026-11-22, after
# step E2. Each sample is put together here, so that this file holds none.
AUTHORIZATION = "Authorization"
SCHEME_WORDS = ["Bearer", "bearer", "Basic", "Digest", "token", "ApiKey", "SCRAM-SHA-256"]
# A word with a digit, a hyphen or an underscore in it. Each is shorter than
# eight characters, so it is not taken for the value itself.
SHORT_WORDS_NOT_OF_LETTERS_ALONE = ["OAuth2", "X-Key", "my_key", "v2"]


@pytest.mark.parametrize("scheme_word", SCHEME_WORDS + SHORT_WORDS_NOT_OF_LETTERS_ALONE)
def test_a_named_secret_is_found_behind_one_scheme_word(scheme_word: str) -> None:
    sample = f"{AUTHORIZATION}: {scheme_word} {FAKE_VALUE}"
    assert len(FAKE_VALUE) < 32, "the run rule must not be what finds it"
    assert detect.credential_shapes(sample) == [detect.NAMED_SECRET], sample


def test_the_short_words_are_too_short_to_be_taken_for_a_value() -> None:
    # Without the value behind it, each short word alone is refused nowhere.
    for word in SHORT_WORDS_NOT_OF_LETTERS_ALONE:
        assert len(word) < 8
        assert detect.credential_shapes(f"{AUTHORIZATION}: {word}") == [], word


@pytest.mark.parametrize(
    "sample",
    [
        f"{AUTHORIZATION}:Bearer {FAKE_VALUE}",
        f"{AUTHORIZATION} = Bearer {FAKE_VALUE}",
        f"{AUTHORIZATION}: Bearer  {FAKE_VALUE}",
        f'"{AUTHORIZATION}": "Bearer {FAKE_VALUE}"',
        f"the header {AUTHORIZATION.lower()}: Bearer {FAKE_VALUE} was posted",
        "token" + ": Bearer " + FAKE_VALUE,
        "api_key" + "=ApiKey " + FAKE_VALUE,
        "password" + ": is " + FAKE_VALUE,
    ],
)
def test_a_named_secret_behind_one_word_is_found_however_it_is_written(sample: str) -> None:
    assert detect.credential_shapes(sample) == [detect.NAMED_SECRET], sample


@pytest.mark.parametrize(
    "sample",
    [
        # The value is shorter than eight characters, with or without the word.
        f"{AUTHORIZATION}: Bearer short",
        f"{AUTHORIZATION}: Bearer",
        f"{AUTHORIZATION}: Bearer of a short one",
        # The rule allows one word before the value, and not two.
        f"{AUTHORIZATION}: Bearer of {FAKE_VALUE}",
        # No `=` and no `:` after the name.
        f"{AUTHORIZATION} Bearer {FAKE_VALUE}",
    ],
)
def test_the_rule_for_one_word_before_the_value_goes_no_further(sample: str) -> None:
    assert detect.credential_shapes(sample) == [], sample


def test_an_address_with_a_user_name_and_password_is_found() -> None:
    sample = f"{SCHEME}{FAKE}-user:{FAKE}-word@register.example/"
    assert detect.credential_shapes(sample) == [detect.ADDRESS_WITH_PASSWORD]


@pytest.mark.parametrize(
    "sample",
    [
        LONG_RUN,
        f"the value {LONG_RUN} was posted",
        ("a1" * 16),
        "a" * 31 + "1",
        "ab12+/_-=" * 4,
    ],
)
def test_a_long_run_is_found(sample: str) -> None:
    assert detect.credential_shapes(sample) == [detect.LONG_RUN], sample
    # The spec lifts the run rule for a few fields, and only that rule.
    assert detect.credential_shapes(sample, run_rule=False) == []


def test_the_other_shapes_hold_where_the_run_rule_is_lifted() -> None:
    sample = f"{PRIVATE_KEY_LINE}\npassword={LONG_RUN}"
    assert detect.credential_shapes(sample) == [
        detect.PRIVATE_KEY_LINE,
        detect.NAMED_SECRET,
        detect.LONG_RUN,
    ]
    assert detect.credential_shapes(sample, run_rule=False) == [
        detect.PRIVATE_KEY_LINE,
        detect.NAMED_SECRET,
    ]


@pytest.mark.parametrize(
    "sample",
    [
        "The forum reset each password. No token was posted.",
        "password: short",
        "tokens: several thousand of them",
        "the private key was not published",
        "PRIVATE KEY",
        "a" * 40,
        "1" * 40,
        "a" * 31 + " " + "1" * 31,
        "a1" * 15 + "a",
        "Contains data from the Example Incident Register, Example Institute, under the "
        "Example Open Data Licence 1.0.",
        f"{SCHEME}register.example/data/incidents.csv",
        f"{SCHEME}data.observatory.example/list.json",
        "",
    ],
)
def test_ordinary_text_is_not_credential_shaped(sample: str) -> None:
    assert detect.credential_shapes(sample) == [], sample


# CK-11: web addresses and percent-encoding


@pytest.mark.parametrize(
    ("sample", "parts"),
    [
        (f"{SCHEME}register.example", [detect.SCHEME]),
        (f"{SCHEME}register.example/", [detect.SCHEME]),
        ("http" + "://register.example", [detect.SCHEME]),
        ("hxxp" + "://register.example", [detect.SCHEME]),
        (f"see {SCHEME}register.example/data/incidents.csv", [detect.SCHEME, detect.PATH]),
        (f"{SCHEME}register.example/list?page=2", [detect.SCHEME, detect.PATH, detect.QUERY]),
        ("register.example/data/incidents.csv", [detect.PATH]),
        ("see data.observatory.example/list.json for it", [detect.PATH]),
        ("register.example:8080/data", [detect.PATH]),
        ("register.example/.well-known/list", [detect.PATH]),
        ("register.example?page=2", [detect.QUERY]),
        ("register.example/?page=2", [detect.QUERY]),
        ("register.example/list?page=2", [detect.PATH, detect.QUERY]),
    ],
)
def test_a_web_address_with_a_scheme_a_path_or_a_query_is_found(
    sample: str, parts: list[str]
) -> None:
    assert detect.web_address_parts(sample) == parts, sample


@pytest.mark.parametrize(
    "sample",
    [
        "register.example",
        "The data is on data.observatory.example, another host.",
        "Is it on register.example? Nobody says.",
        "It is on register.example/.",
        "register.example/",
        "tags and/or categories",
        "counted 1/2 of them, e.g. the first",
        "the file data/registers/example-incidents.toml",
        "Example Open Data Licence 1.0",
        "a ratio of 3:2",
        "",
    ],
)
def test_a_bare_host_name_and_ordinary_text_hold_no_web_address(sample: str) -> None:
    assert detect.web_address_parts(sample) == [], sample


@pytest.mark.parametrize("sample", ["a%20b", "%2F", "list%3fpage", "50%25"])
def test_a_percent_encoded_sequence_is_found(sample: str) -> None:
    assert detect.has_percent_encoding(sample), sample


@pytest.mark.parametrize("sample", ["about 40% of posts", "100%", "40%-60%", "5% growth", ""])
def test_a_plain_percent_sign_is_not_percent_encoding(sample: str) -> None:
    assert not detect.has_percent_encoding(sample), sample
