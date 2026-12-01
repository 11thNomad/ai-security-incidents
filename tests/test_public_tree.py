"""The public tree carries no private detail.

`SPEC.md`, "What stays out of the repository", keeps out anything personal
about the owner beyond the public handle. Step E8's brief names three things
the public tree must not carry: a path that holds a user name; a person's
name other than the owner's handle and the registers' published authors; and
an email address. These tests export this repository into a test's folder
and scan every file of the tree, by its path and by its text.

What the scan looks for:

- A path that holds a user name: a Windows path into a user's folder, such
  as one under `C:\\Users\\`, a macOS path under `/Users/`, and a Linux path
  under `/home/`. Also the home folder of the account that runs the tests,
  and that account's name, as a word.
- A person's name: each name that git holds for this repository, in its
  settings and as the author or committer of each of its commits, other than
  the owner's handle. A mechanical scan can find only names it is given.
  Another person's name, anywhere, rests on the owner's read (CK-09).
- An email address: any string with the shape of one, with an at sign or a
  full-width at sign. Three kinds pass. One is an address at a name reserved
  for examples by RFC 2606, which can reach nobody. One is the placeholder
  that the README's publishing steps give, which holds `<id>` in place of a
  number. The third is the study's own address, which the owner creates: one
  address may stand in the section `contact` of
  `pages/contribution-policy.toml`, and nowhere else. A second address in
  that section is refused, and so is that address anywhere else, in the same
  file or in another. Each address that git holds for this repository is
  looked for as well, whatever its shape.

The owner has not given the address. Since 2026-12-01 the section `contact`
of this repository names the public repository's issues on GitHub in words,
and holds no address. So the rule on the contact is tried on an invented root,
the good fixture, whose section `contact` holds an invented address on a host
kept for examples. Such an address passes the scan anywhere. The tests of
the rule therefore scan with `examples_pass=False`, so that the invented
address is held to the same places as the owner's would be.

A failure names the file and the kind of detail, and never repeats what it
found, so that the test's own output carries nothing private either.

Written by an AI builder session (Claude) in step E8. An AI builder session
(Claude) added the rule on the contact for the quiet launch, as step E8's
report recommended.
"""

from __future__ import annotations

import getpass
import os
import re
import subprocess
import tomllib
from pathlib import Path

import pytest

from fleetrecord import export
from support import GOOD, REPO_ROOT, change
from test_export import repository

HANDLE = "11thNomad"

# The one address placeholder the README's publishing steps give. The owner
# puts the number GitHub gives in place of `<id>`.
PLACEHOLDER = "<id>+" + HANDLE + "@users.noreply.github.com"

# Names reserved for examples and tests by RFC 2606: four top-level names,
# and three second-level names under `.com`, `.net` and `.org`.
RESERVED = (".example", ".test", ".invalid", ".localhost")
RESERVED_SECOND = ("example.com", "example.net", "example.org")

AT = "[@\uff20]"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+" + AT + r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
# The patterns are put together from parts, so that this file's own text
# holds no path into a user's folder for the scan to find.
SEPARATOR = r"[\\/]+"
FOLDER_NAME = r"[^\\/\s\"'`]+"
USER_PATHS = (
    re.compile(r"\b[A-Za-z]:" + SEPARATOR + "Users" + SEPARATOR + FOLDER_NAME, re.IGNORECASE),
    re.compile(r"(?<![\w.])/" + "Users" + "/" + FOLDER_NAME),
    re.compile(r"(?<![\w.])/" + "home" + "/" + FOLDER_NAME),
)


def reserved(address: str) -> bool:
    host = re.split(AT, address, maxsplit=1)[1].lower()
    return host.endswith(RESERVED) or any(
        host == name or host.endswith("." + name) for name in RESERVED_SECOND
    )


def emails_in(text: str, examples_pass: bool = True) -> list[str]:
    """Each email address in a text that is not the README's placeholder and,
    unless `examples_pass` is false, is not reserved for examples."""
    text = text.replace(PLACEHOLDER, "")
    return [found for found in EMAIL.findall(text) if not (examples_pass and reserved(found))]


# The one place where the study's own address may stand. The owner chose the
# contact on 2026-11-28: a new email address made only for the study.
CONTACT_FILE = "pages/contribution-policy.toml"
CONTACT_SECTION = "contact"


def contact_words(text: str) -> list[str]:
    """The words of the section `contact` of a fixed page text: its heading and
    its paragraphs. Empty when the text has no such section."""
    try:
        sections = tomllib.loads(text).get("sections", [])
    except tomllib.TOMLDecodeError:
        return []
    words: list[str] = []
    for section in sections if isinstance(sections, list) else []:
        if isinstance(section, dict) and section.get("id") == CONTACT_SECTION:
            words += [section["heading"]] if isinstance(section.get("heading"), str) else []
            words += [part for part in section.get("paragraphs", []) if isinstance(part, str)]
    return words


def addresses_refused(tree: dict[str, str], examples_pass: bool = True) -> list[str]:
    """Each file of a tree that holds an email address it may not hold, with
    the kind of fault. One address may stand in the section `contact` of
    `pages/contribution-policy.toml`, as often as that section needs it, and
    nowhere else."""
    found: set[str] = set()
    in_section = [
        address
        for words in contact_words(tree.get(CONTACT_FILE, ""))
        for address in emails_in(words, examples_pass)
    ]
    contact = {address.lower() for address in in_section}
    if len(contact) > 1:
        found.add(f"{CONTACT_FILE}: more than one email address in the section `{CONTACT_SECTION}`")
        contact = set()
    for name, text in tree.items():
        held = emails_in(name + "\n" + text, examples_pass)
        allowed = [address for address in held if name == CONTACT_FILE and address.lower() in contact]
        if len(held) > len(allowed):
            found.add(f"{name}: an email address")
        if len(allowed) > len(in_section):
            found.add(f"{name}: the contact's address outside the section `{CONTACT_SECTION}`")
    return sorted(found)


def user_paths_in(text: str) -> list[str]:
    return [found for pattern in USER_PATHS for found in pattern.findall(text)]


def _git(*args: str) -> list[str]:
    ran = subprocess.run(
        ["git", "-C", str(REPO_ROOT), *args], capture_output=True, text=True, check=False
    )
    return [line.strip() for line in ran.stdout.splitlines() if line.strip()]


def names_git_holds() -> set[str]:
    """Every person's name git holds for this repository: in its settings,
    and as the author or committer of each commit. The owner's handle is not
    among them, because the tree may name it."""
    names = set(_git("config", "user.name")) | set(_git("log", "--format=%an%n%cn"))
    return {name for name in names if name.lower() != HANDLE.lower()}


def addresses_git_holds() -> set[str]:
    return set(_git("config", "user.email")) | set(_git("log", "--format=%ae%n%ce"))


def account() -> tuple[str, list[str]]:
    """The home folder of the account that runs the tests, and its names."""
    names = {Path.home().name}
    try:
        names.add(getpass.getuser())
    except OSError:
        pass
    names |= {os.environ.get(key, "") for key in ("USERNAME", "USER")}
    return str(Path.home()), sorted(name for name in names if len(name) >= 3)


@pytest.fixture(scope="module")
def tree(tmp_path_factory: pytest.TempPathFactory) -> dict[str, str]:
    """This repository's public tree, as each file's path and text."""
    out = tmp_path_factory.mktemp("public") / "tree"
    outcome = export.export(REPO_ROOT, out)
    assert outcome.code == 0, outcome.lines
    files = {}
    for path in sorted(out.rglob("*")):
        if path.is_file():
            name = path.relative_to(out).as_posix()
            try:
                files[name] = path.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                pytest.fail(f"{name} is not UTF-8 text, so the scan cannot read it")
    assert files
    return files


def test_no_path_in_the_tree_holds_a_user_name(tree: dict[str, str]) -> None:
    home, names = account()
    words = [re.compile(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", re.IGNORECASE) for name in names]
    found = []
    for name, text in tree.items():
        for where in (name, text):
            if user_paths_in(where):
                found.append(f"{name}: a path into a user's folder")
            if home.lower() in where.lower() or home.replace("\\", "/").lower() in where.lower():
                found.append(f"{name}: the home folder of the account that runs the tests")
            if any(word.search(where) for word in words):
                found.append(f"{name}: the name of the account that runs the tests")
    assert found == []


def test_the_tree_names_no_person_that_git_holds_but_the_owners_handle(tree: dict[str, str]) -> None:
    names = names_git_holds()
    found = [
        f"{name}: a name git holds for this repository"
        for name, text in tree.items()
        if any(person.lower() in (name + "\n" + text).lower() for person in names)
    ]
    assert found == []


def test_the_tree_holds_no_email_address(tree: dict[str, str]) -> None:
    # Since the quiet launch, one address may stand in the section `contact`
    # of the contribution policy. The tests below hold that rule.
    held = {address.lower() for address in addresses_git_holds()}
    found = addresses_refused(tree)
    for name, text in tree.items():
        if any(address in text.lower() for address in held):
            found.append(f"{name}: an address git holds for this repository")
    assert found == []


def test_the_section_contact_names_the_issues_in_words_and_holds_no_address(tree: dict[str, str]) -> None:
    # The owner has not given the study's email address. On 2026-12-01 the
    # owner chose the public repository's issues on GitHub until it exists.
    # The section names the repository in words, with no link and no email
    # address, so nothing there passes under the rule on the contact.
    assert CONTACT_FILE in tree
    words = contact_words(tree[CONTACT_FILE])
    assert words
    joined = " ".join(words)
    assert "11thNomad/ai-security-incidents" in joined
    assert EMAIL.findall(joined) == []
    assert "://" not in joined
    assert addresses_refused(tree) == []


def test_the_one_placeholder_is_where_the_publishing_steps_are(tree: dict[str, str]) -> None:
    holding = sorted(name for name, text in tree.items() if PLACEHOLDER in text)
    assert holding == ["README.md"]


# The scan finds what it looks for. Each sample is put together at run time,
# so that this file holds none of them.


@pytest.mark.parametrize(
    "sample",
    [
        "C:" + "\\" + "Users" + "\\" + "someone" + "\\" + "work",
        "c:/" + "users/" + "someone/work",
        "/" + "Users/" + "someone/work",
        "/" + "home/" + "someone/work",
    ],
)
def test_the_scan_finds_a_path_into_a_users_folder(sample: str) -> None:
    assert user_paths_in(f"see {sample} for it") != []


def test_the_scan_leaves_an_address_on_the_web_alone() -> None:
    assert user_paths_in("https" + "://" + "register.example/Users/list.csv") == []
    assert user_paths_in("the users of the site") == []


@pytest.mark.parametrize(
    "sample",
    [
        "someone" + "@" + "provider" + "." + "org",
        "first.last+tag" + "@" + "mail" + "." + "provider" + "." + "net",
        "someone" + "\uff20" + "provider" + "." + "org",
        "7" + "+" + HANDLE + "@" + "users.noreply.github" + "." + "com",
    ],
)
def test_the_scan_finds_an_email_address(sample: str) -> None:
    assert emails_in(f"write to {sample} now") != []


def test_the_scan_lets_pass_an_address_reserved_for_examples_and_the_placeholder() -> None:
    for sample in (
        "someone" + "@" + "study.example",
        "someone" + "@" + "example" + "." + "org",
        "reader" + "@" + "register.example",
        PLACEHOLDER,
    ):
        assert emails_in(f"write to {sample} now") == [], sample


# The study's own address, in the section `contact` and nowhere else. The
# rule is tried on the good fixture, whose section `contact` holds one
# invented address on a host kept for examples. Each break below is made in a
# copy of its tree, with that same address, so that this file holds none.


def read_tree(out: Path) -> dict[str, str]:
    return {
        path.relative_to(out).as_posix(): path.read_bytes().decode("utf-8")
        for path in sorted(out.rglob("*"))
        if path.is_file()
    }


@pytest.fixture(scope="module")
def invented_tree(tmp_path_factory: pytest.TempPathFactory) -> dict[str, str]:
    """The public tree of the good fixture, made a git repository of its own."""
    root = repository(tmp_path_factory.mktemp("invented"))
    out = tmp_path_factory.mktemp("invented-public") / "tree"
    outcome = export.export(root, out)
    assert outcome.code == 0, outcome.lines
    return read_tree(out)


def the_contacts_address(tree: dict[str, str]) -> str:
    (address,) = {
        found for words in contact_words(tree[CONTACT_FILE]) for found in EMAIL.findall(words)
    }
    return address


def test_one_invented_address_stands_in_the_section_contact_of_the_fixture(
    invented_tree: dict[str, str],
) -> None:
    address = the_contacts_address(invented_tree)
    assert reserved(address)
    assert address.split("@")[1].endswith(".example")
    assert (GOOD / CONTACT_FILE).read_text(encoding="utf-8").count(address) == 1
    # It passes as the contact's address, not as an address kept for examples.
    assert addresses_refused(invented_tree, examples_pass=False) == []
    assert addresses_refused(invented_tree) == []


def broken(tree: dict[str, str], name: str, old: str, new: str) -> dict[str, str]:
    changed = dict(tree)
    assert changed[name].count(old) == 1, (name, old)
    changed[name] = changed[name].replace(old, new)
    return changed


def test_the_contacts_address_in_another_section_of_the_same_file_is_refused(
    invented_tree: dict[str, str],
) -> None:
    address = the_contacts_address(invented_tree)
    tree = broken(
        invented_tree,
        CONTACT_FILE,
        "takes no first-hand reports.",
        f"takes no first-hand reports. Write to {address}.",
    )
    assert addresses_refused(tree, examples_pass=False) == [
        f"{CONTACT_FILE}: the contact's address outside the section `contact`"
    ]


def test_the_contacts_address_in_a_comment_of_the_same_file_is_refused(
    invented_tree: dict[str, str],
) -> None:
    address = the_contacts_address(invented_tree)
    tree = broken(invented_tree, CONTACT_FILE, 'title = "', f'# Invented: {address}\ntitle = "')
    assert addresses_refused(tree, examples_pass=False) == [
        f"{CONTACT_FILE}: the contact's address outside the section `contact`"
    ]


def test_the_contacts_address_in_another_file_is_refused(invented_tree: dict[str, str]) -> None:
    address = the_contacts_address(invented_tree)
    tree = dict(invented_tree)
    tree["pages/about.toml"] += f"# Invented: {address}\n"
    assert addresses_refused(tree, examples_pass=False) == ["pages/about.toml: an email address"]
    # A section `contact` of another file of fixed page texts gets no leave.
    tree = dict(invented_tree)
    tree["pages/updates.toml"] = invented_tree[CONTACT_FILE]
    assert addresses_refused(tree, examples_pass=False) == ["pages/updates.toml: an email address"]
    # Nor does the same file at another path in the tree.
    tree = dict(invented_tree)
    tree["tests/invented/" + CONTACT_FILE] = tree.pop(CONTACT_FILE)
    assert addresses_refused(tree, examples_pass=False) == [
        f"tests/invented/{CONTACT_FILE}: an email address"
    ]


def test_a_second_address_in_the_section_contact_is_refused(invented_tree: dict[str, str]) -> None:
    address = the_contacts_address(invented_tree)
    other = "second." + address
    tree = broken(invented_tree, CONTACT_FILE, f"to {address},", f"to {address} or {other},")
    assert (
        f"{CONTACT_FILE}: more than one email address in the section `contact`"
        in addresses_refused(tree, examples_pass=False)
    )
