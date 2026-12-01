"""Check the validator's frame: reading the files, naming a field, the checks
that hold for every file, and the `validate` command.

The files these tests check are written into a temporary folder. Each is
invented. The tests run offline and make no model calls.

Written by an AI builder session (Claude) in step E2.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from fleetrecord import fields
from fleetrecord.checks import CHECKS, Refusal
from fleetrecord.cli import main, one_line
from fleetrecord.tree import read_tree
from fleetrecord.validator import validate
from support import (
    ADDRESS,
    NAMED_SECRET,
    V4,
    V6,
    refused,
    run_command,
    write,
)

# A file at a path that no format covers. The checks that hold for every file
# still read it.
LOOSE = "data/loose.toml"


# Reading the files


def test_a_root_without_the_checked_folders_holds_no_file(tmp_path: Path) -> None:
    write(tmp_path, "elsewhere/note.toml", 'text = "not checked"\n')
    assert read_tree(tmp_path) == []
    result = validate(tmp_path)
    assert result.files == 0 and result.passed


def test_every_file_under_data_and_pages_is_read_in_a_fixed_order(tmp_path: Path) -> None:
    for name in ("pages/b.toml", "data/z.toml", "data/inner/deep/a.toml", "data/a.toml"):
        write(tmp_path, name, 'text = "invented"\n')
    assert [file.path for file in read_tree(tmp_path)] == [
        "data/a.toml",
        "data/inner/deep/a.toml",
        "data/z.toml",
        "pages/b.toml",
    ]


def test_a_file_that_is_not_toml_is_refused(tmp_path: Path) -> None:
    write(tmp_path, "data/note.txt", "an invented note\n")
    write(tmp_path, "data/broken.toml", 'text = "no closing quote\n')
    (tmp_path / "data" / "latin.toml").write_bytes('text = "café"\n'.encode("latin-1"))
    result = validate(tmp_path)
    assert refused(result) == {
        ("CK-27", "data/note.txt", "-"),
        ("CK-27", "data/broken.toml", "-"),
        ("CK-27", "data/latin.toml", "-"),
    }
    messages = {refusal.file: refusal.message for refusal in result.refusals}
    assert messages["data/note.txt"] == "not a TOML file"
    assert messages["data/broken.toml"].startswith("not valid TOML: ")
    assert messages["data/latin.toml"] == "not UTF-8"


def test_a_file_with_no_format_is_refused_and_never_passed_unchecked(tmp_path: Path) -> None:
    write(tmp_path, LOOSE, 'text = "invented, and harmless"\n')
    result = validate(tmp_path)
    assert refused(result) == {("CK-27", LOOSE, "-")}
    assert result.refusals[0].message == "the validator has no format for this file"


# Naming a field


@pytest.mark.parametrize(
    ("path", "shown"),
    [
        ((), "-"),
        (("name",), "name"),
        (("compiled_with", "system"), "compiled_with.system"),
        (("readings", 2, "by"), "readings[3].by"),
        (("series", 0, "where", 1, "equals"), "series[1].where[2].equals"),
        (("data_urls", 0), "data_urls[1]"),
        (("two words",), '"two words"'),
        (("a", "b.c"), 'a."b.c"'),
        (("line\nbreak",), '"line\\nbreak"'),
        (("café",), '"caf\\u00e9"'),
    ],
)
def test_a_field_is_named_by_its_path_with_list_items_counted_from_one(
    path: fields.FieldPath, shown: str
) -> None:
    assert fields.show(path) == shown


def test_every_string_in_a_file_is_given_with_its_field() -> None:
    content = {
        "name": "one",
        "count": 3,
        "open": True,
        "inner": {"label": "two"},
        "list": ["three", {"text": "four"}],
    }
    assert list(fields.strings(content)) == [
        (("name",), "name"),
        (("name",), "one"),
        (("count",), "count"),
        (("open",), "open"),
        (("inner",), "inner"),
        (("inner", "label"), "label"),
        (("inner", "label"), "two"),
        (("list",), "list"),
        (("list", 0), "three"),
        (("list", 1, "text"), "text"),
        (("list", 1, "text"), "four"),
    ]


def test_a_path_is_inside_a_field_when_it_is_the_field_or_something_in_it() -> None:
    assert fields.inside(("data_urls",), ("data_urls",))
    assert fields.inside(("data_urls", 0), ("data_urls",))
    assert fields.inside(("data_urls", 7, "deeper"), ("data_urls",))
    assert not fields.inside(("data_url",), ("data_urls",))
    assert not fields.inside(("series", 0, "data_urls"), ("data_urls",))
    assert not fields.inside((), ("url",))


# The checks that hold for every file


@pytest.mark.parametrize(
    ("text", "check", "message"),
    [
        (f"seen from {V4} twice", "CK-07", "holds an IPv4 address"),
        (f"seen from {V6} twice", "CK-07", "holds an IPv6 address"),
        (f"posted with {NAMED_SECRET}", "CK-10", "holds a word such as password or token"),
        (f"listed at {ADDRESS}", "CK-11", "holds a web address with a scheme and a path"),
        ("listed as a%20b", "CK-11", "holds a percent-encoded sequence"),
    ],
)
def test_each_check_for_every_file_refuses_its_shape_in_any_field(
    tmp_path: Path, text: str, check: str, message: str
) -> None:
    write(tmp_path, LOOSE, f'[[items]]\ntext = "ordinary"\n\n[[items]]\ntext = "{text}"\n')
    found = [refusal for refusal in validate(tmp_path).refusals if refusal.check == check]
    assert [(refusal.file, refusal.field) for refusal in found] == [(LOOSE, "items[2].text")]
    assert found[0].message.startswith(message)
    # No other check for every file refuses it. CK-27 does, because the file
    # has no format.
    assert {refusal.check for refusal in validate(tmp_path).refusals} == {check, "CK-27"}


def test_a_shape_in_a_fields_name_is_refused_too(tmp_path: Path) -> None:
    write(tmp_path, LOOSE, f'"{V4}" = 3\n')
    assert ("CK-07", LOOSE, f'"{V4}"') in refused(validate(tmp_path))


def test_a_refusal_never_repeats_what_it_refuses(tmp_path: Path) -> None:
    write(
        tmp_path,
        LOOSE,
        f'a = "{V4}"\nb = "{V6}"\nc = "{NAMED_SECRET}"\nd = "{ADDRESS}"\n',
    )
    result = validate(tmp_path)
    assert {refusal.check for refusal in result.refusals} == {"CK-07", "CK-10", "CK-11", "CK-27"}
    for refusal in result.refusals:
        for secret in (V4, V6, NAMED_SECRET, ADDRESS):
            assert secret not in refusal.line()


def test_ordinary_text_passes_the_checks_for_every_file(tmp_path: Path) -> None:
    write(
        tmp_path,
        LOOSE,
        'name = "Example Incident Register"\n'
        'note = "61 addresses, by the finders\' count. About 40% were on register.example."\n'
        "fetched = 2031-05-02\n"
        "count = 14\n",
    )
    assert refused(validate(tmp_path)) == {("CK-27", LOOSE, "-")}


def test_the_built_checks_are_listed_in_the_order_of_their_ids() -> None:
    ids = [check.id for check in CHECKS]
    assert ids == sorted(ids) and len(ids) == len(set(ids))
    names = [check.name for check in CHECKS]
    assert len(names) == len(set(names))


# Checking one folder alone


def test_one_folder_can_be_checked_alone(tmp_path: Path) -> None:
    write(tmp_path, "data/a.toml", f'text = "{V4}"\n')
    write(tmp_path, "pages/b.toml", f'text = "{V6}"\n')
    assert {refusal.file for refusal in validate(tmp_path).refusals} == {
        "data/a.toml",
        "pages/b.toml",
    }
    data = validate(tmp_path, "data")
    assert data.files == 1 and {refusal.file for refusal in data.refusals} == {"data/a.toml"}
    pages = validate(tmp_path, "pages")
    assert pages.files == 1 and {refusal.file for refusal in pages.refusals} == {"pages/b.toml"}
    with pytest.raises(ValueError):
        validate(tmp_path, "tests")


# The command


def test_a_refusal_prints_as_one_line_of_plain_ascii() -> None:
    refusal = Refusal("data/café.toml", "CK-27", '"line\\nbreak"', "unknown field")
    assert refusal.line() == 'CK-27 data/café.toml "line\\nbreak": unknown field'
    assert one_line(refusal.line()) == 'CK-27 data/caf\\xe9.toml "line\\nbreak": unknown field'
    assert one_line("two\nlines\tand a tab") == "two\\nlines\\tand a tab"


def test_validate_prints_one_line_for_each_refusal_and_exits_non_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(tmp_path, LOOSE, f'a = "{V4}"\nb = "{NAMED_SECRET}"\n')
    assert main(["validate", "--root", str(tmp_path)]) == 1
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert lines == [
        f"CK-07 {LOOSE} a: holds an IPv4 address",
        f"CK-10 {LOOSE} b: holds a word such as password or token, followed by a value",
        f"CK-27 {LOOSE} -: the validator has no format for this file",
    ]
    assert captured.err == "validate: 1 file checked, 3 refusals\n"


def test_validate_prints_plain_ascii_whatever_a_file_or_a_field_is_called(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(tmp_path, "data/café.toml", f'"line\\nbreak" = "{V4}"\n')
    assert main(["validate", "--root", str(tmp_path)]) == 1
    printed = capsys.readouterr().out
    assert printed.isascii()
    assert printed.splitlines() == [
        'CK-07 data/caf\\xe9.toml "line\\nbreak": holds an IPv4 address',
        "CK-27 data/caf\\xe9.toml -: the validator has no format for this file",
    ]


def test_validate_exits_zero_and_prints_no_line_when_nothing_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["validate", "--root", str(tmp_path)]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "validate: 0 files checked, 0 refusals\n"


def test_validate_takes_one_folder_to_check_alone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(tmp_path, "pages/b.toml", f'text = "{V6}"\n')
    assert main(["validate", "data", "--root", str(tmp_path)]) == 0
    assert capsys.readouterr().out == ""
    assert main(["validate", "pages", "--root", str(tmp_path)]) == 1
    assert capsys.readouterr().out.startswith("CK-07 pages/b.toml text: ")


def test_a_wrong_command_line_exits_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate", "--root", str(tmp_path / "missing")]) == 2
    assert "no such folder" in capsys.readouterr().err
    for wrong in (["validate", "tests"], ["no-such-command"], []):
        with pytest.raises(SystemExit) as stopped:
            main(wrong)
        assert stopped.value.code == 2
        capsys.readouterr()


def test_the_command_runs_as_python_m_fleetrecord(tmp_path: Path) -> None:
    write(tmp_path, LOOSE, f'a = "{V4}"\n')
    ran = run_command("validate", "--root", str(tmp_path))
    assert ran.returncode == 1
    assert ran.stdout.splitlines() == [
        f"CK-07 {LOOSE} a: holds an IPv4 address",
        f"CK-27 {LOOSE} -: the validator has no format for this file",
    ]
    assert ran.stderr == "validate: 1 file checked, 2 refusals\n"


def test_without_a_root_the_command_works_on_the_folder_it_is_run_in(tmp_path: Path) -> None:
    write(tmp_path, LOOSE, f'a = "{V4}"\n')
    ran = run_command("validate", cwd=tmp_path)
    assert ran.returncode == 1
    assert ran.stdout.startswith(f"CK-07 {LOOSE} a: ")


def test_the_repositorys_own_files_pass() -> None:
    """Exit criterion 2 of the spec, for the checks built so far."""
    ran = run_command("validate")
    assert ran.returncode == 0, ran.stdout
    assert ran.stdout == ""
