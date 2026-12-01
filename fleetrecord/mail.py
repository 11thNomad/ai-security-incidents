"""Write one email for one update: `python -m fleetrecord email <n> --out <folder>`.

`SPEC.md`, "The email", says what the email holds, in this order: the study's
name; the opening line; the chart's title; the chart, with the chart's note
where the chart's file gives one; a plain table of the same numbers; the
register's name and publisher, the register's note where its file gives one,
the register's credit, the sentence that the counts stay under the register's
own licence, and the register's address; the date of the data; the standing
lines that the study is not real-time, that it is not security advice, and
that AI agents help compile it and the owner reviews every entry; the
addresses of the chart's page and of the corrections page; and how to stop
receiving it. Its fixed words come from `pages/email.toml`. It holds one
chart, and nothing else. The correction after step E7 added the chart's note
and the line on AI help, and wrote into the spec the register's note and the
licence sentence, which step E7 built.

The owner decided open question 22 on 2026-11-25: "The SVG image as an
attachment, the same numbers as a table in the text, and a link to the
chart's page." So the command writes one file in the form of an email,
`email-<n>.eml`: a plain text part, and the chart's SVG image as an
attachment. The image is the one the build draws for the chart's page.

The command sends nothing. Sending is the owner's act. It opens no connection
and reads no clock, and it writes the same bytes from the same files. It runs
the validator first, and writes nothing if the validator refuses anything. It
writes into an empty folder outside the root it reads.

The module is named `mail`, and not `email`, so that it does not stand in the
way of the standard library's `email` package, which it uses.

Where the spec left a point open, the command took a reading. Step E7's
report listed each, and the correction after step E7 wrote them into the
spec:

- `pages/email.toml` is a fixed page text like the others. The command finds
  its words by section `id`: `opening`, `not_real_time`, `not_security_advice`,
  `ai_help` and `stop`. Where one is missing, the email names it in its place,
  as the build does for a page, and the command exits 1.
- The opening line stands after the study's name.
- The chart's note stands before the line that names the attached image, as
  the chart's page shows the note above the image.
- The table gives the months the chart draws: the months that had ended when
  the data was fetched.
- The credit is given as the pages give it: the register's name and
  publisher, the register's note where its file gives one, the credit, and the
  sentence that the counts stay under the register's own licence. The owner's
  decision of open question 2 asks for that sentence beside every chart and
  every table. Since the quiet launch of 2026-11-29, the line
  `build.COUNTED` stands between the credit and that sentence, as on the
  pages.
- The line on AI help is the email's own section `ai_help`, as its other
  standing lines are its own sections. The spec says the email's fixed words
  come from `pages/email.toml`.
- The site had no address in step E7. So the email gave each page's address
  as its path on the site, such as `/charts/<key>/`. Since step E8 the record
  file gives the site's address as `site_url`, and the email gives each page's
  full address under it. A record file without `site_url`, such as an
  invented one in the tests, still gives the path.
- The subject is the study's name and the chart's title.
- A link in a fixed word, written `[words](address)`, is written as the words
  and then the address in brackets, because the email is plain text.

Written by an AI builder session (Claude) in step E7. An AI builder session
(Claude) added the chart's note and the line on AI help in the correction
after step E7, the full addresses in step E8, and the line `build.COUNTED`
for the quiet launch.
"""

from __future__ import annotations

import email.policy
import hashlib
from dataclasses import dataclass, field
from email.message import EmailMessage
from pathlib import Path

from fleetrecord import build, chart, detect, sitedata
from fleetrecord.validator import validate

# The sections of `pages/email.toml` that the email needs, by `id`. The
# standing lines are given in the order of `pages/notices.toml`.
OPENING = "opening"
AI_HELP = "ai_help"
STANDING = ("not_real_time", "not_security_advice", AI_HELP)
STOP = "stop"
NEEDED = (OPENING, *STANDING, STOP)

# The addresses of the pages the email names, as paths on the site.
CORRECTIONS_PAGE = "/corrections/"


def chart_page_path(key: str) -> str:
    return f"/charts/{key}/"


def full_address(site: str | None, path: str) -> str:
    """A page's address: the path under the site's address, when the record
    file gives one, and the path alone otherwise."""
    if not site:
        return path
    return site.rstrip("/") + path


def chart_page_address(key: str, site: str | None = None) -> str:
    return full_address(site, chart_page_path(key))


def file_name(number: int) -> str:
    return f"email-{number}.eml"


def image_name(key: str) -> str:
    return f"{key}.svg"


def plain(text: str) -> str:
    """A fixed word as plain text: each link is written as its words, then its
    address in brackets."""
    return detect.LINK.sub(lambda found: f"{found.group(1)} ({found.group(2)})", text)


@dataclass
class Letter:
    """One email before it is written: its subject, its text, its one image,
    and each fixed word it needed and did not find."""

    subject: str
    text: str
    image: bytes
    image_name: str
    missing: list[str] = field(default_factory=list)


def _words(site: sitedata.Site, letter_missing: list[str], key: str) -> str:
    """One section of the email's fixed words, as plain text, or the line that
    names it as missing."""
    page = site.pages.get(sitedata.EMAIL)
    section = page.section(key) if page else None
    paragraphs = section.get("paragraphs", []) if section else []
    text = " ".join(part.strip() for part in paragraphs if isinstance(part, str)).strip()
    if text:
        return plain(text)
    what = f"the section `{key}` of {sitedata.EMAIL}"
    if what not in letter_missing:
        letter_missing.append(what)
    return f"Missing text: {what}."


def table(one: sitedata.Chart) -> list[str]:
    """The same numbers as the chart, as a plain table: a row for each month
    the chart draws, and a column for each series."""
    periods = one.counts.complete(one.series[0])
    rows = [[build.MONTH, *(one.register.series(key)["label"] for key in one.series)]]
    rows += [[period, *(str(one.counts.count(key, period)) for key in one.series)] for period in periods]
    widths = [max(len(row[place]) for row in rows) for place in range(len(rows[0]))]
    return [
        "  ".join(
            cell.ljust(widths[place]) if place == 0 else cell.rjust(widths[place])
            for place, cell in enumerate(row)
        ).rstrip()
        for row in rows
    ]


def compose(site: sitedata.Site, update: dict) -> Letter:
    """The email for one update, as the spec orders what it holds."""
    one = site.chart(update["chart"])
    if one is None:
        raise ValueError(f"the update names the chart {update['chart']!r}, which has no file")
    register, counts = one.register, one.counts
    missing: list[str] = []
    image = chart.svg(build.chart_picture(one)).encode("utf-8")
    attached = image_name(one.key)
    parts: list[list[str]] = [
        # The study's name, and the opening line.
        [site.name],
        [_words(site, missing, OPENING)],
        # The chart's title, and the chart with its note where its file gives
        # one, as the chart's page shows the note above the image.
        [one.title],
        [line for line in (one.note, f"The chart is attached as an image: {attached}.") if line],
        # A plain table of the same numbers.
        [
            f"{register.name}: counts by month, as the register stood on {counts.fetched}",
            "",
            *table(one),
        ],
        # The register's credit and its address.
        [
            line
            for line in (
                f"Counts from the {register.name}, published by {register.content['publisher']}.",
                register.note,
                register.credit,
                build.COUNTED,
                build.counts_licence_words(register),
                f"The register: {register.url}",
            )
            if line
        ],
        # The date of the data.
        [build.fetched_words(counts)],
        # The standing lines.
        [_words(site, missing, key) for key in STANDING],
        # The addresses of the chart's page and of the corrections page.
        [
            f"The chart's page: {chart_page_address(one.key, site.site_url)}",
            f"The corrections page: {full_address(site.site_url, CORRECTIONS_PAGE)}",
        ],
        # How to stop receiving it.
        [_words(site, missing, STOP)],
    ]
    text = "\n\n".join("\n".join(part) for part in parts) + "\n"
    return Letter(f"{site.name}: {one.title}", text, image, attached, missing)


def message_bytes(letter: Letter) -> bytes:
    """The email as a message file: a plain text part, and the image as an
    attachment. The boundary between the parts is made from their content, so
    the same email gives the same bytes."""
    message = EmailMessage(policy=email.policy.default)
    message["Subject"] = letter.subject
    message.set_content(letter.text)
    message.add_attachment(
        letter.image, maintype="image", subtype="svg+xml", filename=letter.image_name
    )
    digest = hashlib.sha256(letter.text.encode("utf-8") + letter.image).hexdigest()
    message.set_boundary(f"fleetrecord-email-{digest[:24]}")
    return message.as_bytes(policy=email.policy.default.clone(linesep="\r\n"))


@dataclass
class Outcome:
    """What the command prints, and its exit code."""

    lines: list[str]
    code: int


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
    except ValueError:
        return False
    return True


def write_email(root: Path, number: int, out: Path) -> Outcome:
    """Write the email for update `number` of a root into a folder outside it."""
    if _inside(out, root):
        return Outcome(
            ["email: the folder to write is inside the root, and the email is written outside it"], 2
        )
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        return Outcome(
            ["email: the folder to write is not an empty folder, and the email writes over nothing"],
            2,
        )
    result = validate(root, modules=False)
    if not result.passed:
        return Outcome(
            [refusal.line() for refusal in result.refusals]
            + ["email: the files do not pass `validate`, so nothing was written"],
            1,
        )
    site = sitedata.load(root)
    update = site.update(number)
    if update is None:
        return Outcome(
            [f"email: {sitedata.UPDATES_LIST} has no update {number}, so nothing was written"], 1
        )
    letter = compose(site, update)
    out.mkdir(parents=True, exist_ok=True)
    name = file_name(number)
    (out / name).write_bytes(message_bytes(letter))
    lines = [
        f"email: wrote {name} for update {number}, with the chart `{update['chart']}` as "
        f"its one image. Nothing was sent"
    ]
    lines += [f"email: missing text: {what}" for what in letter.missing]
    if letter.missing:
        lines.append("email: the email was written, and each missing text is named in its place")
    return Outcome(lines, 1 if letter.missing else 0)
