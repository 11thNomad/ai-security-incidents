"""Draw one chart as one still SVG image, with plain string formatting.

`SPEC.md`, "Charts and the page where the registers disagree", says what the
image is:

- one SVG file, composed by the build itself, with no script, no animation,
  no link and no reference to anything outside the file;
- it carries, as plain text inside it, the register's name, its address and
  the date of the data. Site check S-09 asks for the register's credit in the
  image as well, so the image carries the credit too. Since the quiet launch
  of 2026-11-29, the line `COUNTED` stands after the credit: the study, not
  the register, counted the register's data by month;
- only complete periods: a period still open when the data was fetched is
  left out;
- the count axis starts at zero;
- the same bytes every time: the parts are written in a fixed order, every
  number in a fixed form, and no date or time of the build's own is put in.

Both forms are flat: time runs across and the count runs up. `bars` draws one
bar for each series in each period. `line` draws one line for each series,
with a marker at each period.

Each mark carries its period, its series and its count as `data-` attributes.
The site check reads them to hold the image to the table on the same page
(S-10). They hold no text and load nothing.

The look follows the data-visualisation guidance the build step read: thin
marks, bars at most 24 pixels wide with a 4 pixel rounded end away from the
baseline, 2 pixel lines, markers 8 pixels across with a 2 pixel ring in the
surface colour, hairline gridlines, a legend only for two or more series, and
text in text colours, never in a series colour.

Since the design step of 2026-12-01, one chart is drawn in two looks and at
two widths. Each image is complete on its own: the same marks, the same text
and the same credit.

- The two looks are `LIGHT` and `DARK`. Each has its own surface. The dark
  one is not the light one turned over: its series colours are the same hues
  stepped for the dark surface, as the guidance's reference palette gives
  them, and its text colours are that palette's inks for a dark surface. A
  page shows the dark image when the reader's system asks for a dark scheme.
- The widths are `WIDTH` (or `NARROW` beside another image) and `SMALL`. A
  page shows the small image on a narrow screen and in a card. It is drawn
  for a phone's width, with larger text for its size, so that its text reads
  at about its own size on a phone.

Each paragraph of the image's text is one `text` element. Where it runs over
more than one line, each line is a `tspan`, and the space between two words
stays at the end of the first line. So the text of the element is the
paragraph, word for word. A word too long for a line, such as an address, is
broken after a `/` or a `-`, with nothing added.

Written by an AI builder session (Claude) in step E6. An AI builder session
(Claude) added the line `COUNTED` for the quiet launch, and the dark look and
the small width in the design step of 2026-12-01.
"""

from __future__ import annotations

import html
from dataclasses import dataclass

# The width of an image on a chart's own page, of each of the images set side
# by side on the page where the registers disagree, and of the small image
# that a narrow screen and a card show.
WIDTH = 720
NARROW = 480
SMALL = 360
FONT = "system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif"

# The light look's colours. The names stay as step E6 gave them.
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e4e3df"
AXIS = "#a9a8a3"
# The categorical colours, in a fixed order. A colour follows a series by its
# place in the chart file, never by its rank.
COLOURS = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
# The same eight hues, stepped for the dark surface, in the same order. They
# are the dark column of the guidance's reference palette.
DARK_COLOURS = ("#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#0ca30c", "#9085e9", "#e66767")


@dataclass(frozen=True)
class Look:
    """The colours of one look: its surface, its two inks, its gridlines,
    its baseline and its series colours."""

    name: str
    surface: str
    text: str
    muted: str
    grid: str
    axis: str
    colours: tuple[str, ...]


LIGHT = Look("light", SURFACE, TEXT, MUTED, GRID, AXIS, COLOURS)
# The dark surface and inks are the guidance's reference palette for a dark
# chart surface. The baseline is a step lighter than its gridline, as the
# light look's is a step darker.
DARK = Look("dark", "#1a1a19", "#f0efec", "#c3c2b7", "#2c2c2a", "#6e6d67", DARK_COLOURS)

# The line that stands beside a register's credit wherever the study shows
# its counts: on the pages, in each image and in the email. Asked "Before the
# first push, lawyer first or a quiet launch?", the owner answered "Quiet
# launch" on 2026-11-29. The option, as offered, had a builder add this line
# beside each chart before the push. It says that the study counted the
# register's data by month. The build and the email take it from here, so
# every image the study draws carries the same words as its page.
COUNTED = "Counted by month by this study from the register's data."

BAR_MOST = 24.0
GAP = 2.0
RADIUS = 4.0

# How wide a character is, as a share of the font size, for the sums that
# decide where a line wraps. A bold character is taken as wider. The sums err
# towards a shorter line.
CHARACTER = 0.56
BOLD_CHARACTER = 0.6


@dataclass(frozen=True)
class Sizes:
    """The sizes of one width of image: the margin round it, the room left of
    the plot for the counts and right of it, the plot's height, and each kind
    of text's size."""

    pad: int
    left: int
    right: int
    plot: int
    title: int
    text: int
    small: int
    tick: int


# A wide image is seen at about its own size on a wide screen, and at about
# four fifths of it on the narrowest screen that shows it. A small image is
# seen at about its own size on a phone.
WIDE_SIZES = Sizes(pad=16, left=56, right=24, plot=240, title=17, text=13, small=12, tick=12)
SMALL_SIZES = Sizes(pad=14, left=44, right=14, plot=200, title=16, text=13, small=12, tick=12)


def sizes_for(width: int) -> Sizes:
    return SMALL_SIZES if width <= SMALL else WIDE_SIZES


@dataclass(frozen=True)
class Series:
    """One series to draw: its key, the register's label for it, and its
    count in each period."""

    key: str
    label: str
    counts: dict[str, int]


@dataclass(frozen=True)
class Image:
    """What one image shows, and the text it carries."""

    title: str
    form: str
    axis: str
    register_name: str
    register_url: str
    credit: str
    fetched: str
    complete_through: str
    periods: list[str]
    series: list[Series]
    width: int = WIDTH


def _n(value: float) -> str:
    """A number in one fixed form: at most one decimal place, and no `.0`."""
    rounded = round(value, 1)
    if rounded == 0:
        return "0"
    text = f"{rounded:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _x(text: object) -> str:
    """Text made safe inside an element or an attribute."""
    return html.escape(str(text), quote=True)


def wrap(text: str, width: int) -> list[str]:
    """Words in lines of at most `width` characters. A word longer than a
    line stands on a line of its own and is not broken."""
    lines: list[str] = []
    line = ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}" if line else word
    if line:
        lines.append(line)
    return lines


def _broken(word: str, width: int) -> list[str]:
    """A word longer than a line, in pieces of at most `width` characters.
    Each piece but the last ends after a `/` where one falls in its second
    half, else after a `/` or a `-`, and is cut at the width where none does.
    Nothing is added or lost."""
    pieces: list[str] = []
    while len(word) > width:
        room = word[:width]
        cut = room.rfind("/")
        if cut < width // 2:
            cut = max(cut, room.rfind("-"))
        end = cut + 1 if cut > 0 else width
        pieces.append(word[:end])
        word = word[end:]
    pieces.append(word)
    return pieces


def lines_of(text: str, width: int) -> list[str]:
    """A paragraph in lines of at most `width` characters, so that the lines
    put together are the paragraph again: the space between two words stays
    at the end of the first line, and a word too long for a line is broken
    with nothing added."""
    # Each line, and whether it ends at the end of a word. `wrap` runs a line
    # over the width only when the line is one word, and that word is broken.
    pieces: list[tuple[str, bool]] = []
    for line in wrap(text, width):
        if len(line) <= width:
            pieces.append((line, True))
        else:
            broken = _broken(line, width)
            pieces.extend((piece, False) for piece in broken[:-1])
            pieces.append((broken[-1], True))
    last = len(pieces) - 1
    return [piece + (" " if word_ends and place < last else "") for place, (piece, word_ends) in enumerate(pieces)]


def characters(room: float, size: int, bold: bool = False) -> int:
    """How many characters of a size fit in a room of so many pixels."""
    return max(int(room / (size * (BOLD_CHARACTER if bold else CHARACTER))), 8)


def _text(x: float, y: float, words: str, size: int, colour: str, **extra: str) -> str:
    attributes = "".join(f' {name.replace("_", "-")}="{_x(value)}"' for name, value in extra.items())
    return (
        f'<text x="{_n(x)}" y="{_n(y)}" font-size="{size}" fill="{colour}"{attributes}>'
        f"{_x(words)}</text>"
    )


def _paragraph(
    x: float, y: float, words: str, size: int, colour: str, width: int, step: float, **extra: str
) -> tuple[str, float]:
    """One paragraph as one `text` element, and the place of the line after
    it. A paragraph of one line is a plain `text`. A longer one gives each
    line a `tspan` of its own, so the element's text is the paragraph."""
    lines = lines_of(words, width)
    if len(lines) == 1:
        return _text(x, y, lines[0], size, colour, **extra), y + step
    attributes = "".join(f' {name.replace("_", "-")}="{_x(value)}"' for name, value in extra.items())
    spans = "".join(
        f'<tspan x="{_n(x)}" y="{_n(y + step * place)}">{_x(line)}</tspan>'
        for place, line in enumerate(lines)
    )
    return (
        f'<text font-size="{size}" fill="{colour}"{attributes}>{spans}</text>',
        y + step * len(lines),
    )


def step_for(top: int) -> int:
    """The step between ticks on the count axis: 1, 2 or 5 times a power of
    ten, with at most five steps from zero to the top."""
    step = 1
    while True:
        for factor in (1, 2, 5):
            if -(-max(top, 1) // (step * factor)) <= 5:
                return step * factor
        step *= 10


def label_every(slot: float, room: float = 60) -> int:
    """How many periods apart the period labels stand, so that they do not run
    into each other. `room` is the space one label needs."""
    for every in (1, 2, 3, 4, 6, 12, 24, 60, 120):
        if slot * every >= room:
            return every
    return 240


def _bar(x: float, width: float, base: float, top: float) -> str:
    """A bar from the baseline up to `top`, square at the baseline and
    rounded at its end."""
    height = base - top
    radius = min(RADIUS, width / 2, height)
    if radius <= 0:
        return f'M{_n(x)},{_n(base)}H{_n(x + width)}'
    return (
        f"M{_n(x)},{_n(base)}V{_n(top + radius)}"
        f"Q{_n(x)},{_n(top)} {_n(x + radius)},{_n(top)}"
        f"H{_n(x + width - radius)}"
        f"Q{_n(x + width)},{_n(top)} {_n(x + width)},{_n(top + radius)}"
        f"V{_n(base)}Z"
    )


def svg(image: Image, look: Look = LIGHT) -> str:
    """The image as SVG text, in one look."""
    if image.form not in ("line", "bars"):
        raise ValueError(f"a chart is drawn as `line` or `bars`, not {image.form!r}")
    if len(image.series) > len(look.colours):
        raise ValueError("a chart of more than eight series cannot be told apart by colour")
    width = image.width
    size = sizes_for(width)
    room = width - 2 * size.pad
    body: list[str] = []
    y = float(size.pad + size.title)

    def paragraph(words: str, kind: int, colour: str, step: float, **extra: str) -> None:
        nonlocal y
        markup, y = _paragraph(
            size.pad, y, words, kind, colour, characters(room, kind, "font_weight" in extra), step, **extra
        )
        body.append(markup)

    paragraph(image.title, size.title, look.text, size.title + 6, font_weight="600")
    paragraph(image.register_name, size.text, look.muted, size.text + 5)
    paragraph(
        f"Counts by month as the register stood on {image.fetched}. Open months after "
        f"{image.complete_through} are left out.",
        size.text,
        look.muted,
        size.text + 5,
    )
    if len(image.series) > 1:
        y += 6
        x = float(size.pad)
        for place, one in enumerate(image.series):
            colour = look.colours[place]
            wide = 20 + size.text * CHARACTER * len(one.label)
            if x > size.pad and x + wide > width - size.pad:
                x = float(size.pad)
                y += size.text + 7
            if image.form == "bars":
                body.append(
                    f'<rect x="{_n(x)}" y="{_n(y - 9)}" width="10" height="10" rx="2" '
                    f'fill="{colour}"/>'
                )
            else:
                body.append(
                    f'<line x1="{_n(x)}" y1="{_n(y - 4)}" x2="{_n(x + 14)}" y2="{_n(y - 4)}" '
                    f'stroke="{colour}" stroke-width="2" stroke-linecap="round"/>'
                )
            body.append(_text(x + 20, y, one.label, size.text, look.text))
            x += wide + 18
        y += 14
    y += 14
    paragraph(image.axis, size.tick, look.muted, size.tick + 4)
    top_of_plot = y - size.tick + 12
    base = top_of_plot + size.plot
    left = size.left
    right = width - size.right
    counts = [one.counts[period] for one in image.series for period in image.periods]
    step = step_for(max(counts, default=0))
    top_value = step * -(-max(max(counts, default=0), 1) // step)

    def height_of(count: int) -> float:
        return base - size.plot * count / top_value

    for tick in range(0, top_value + 1, step):
        at = height_of(tick)
        colour = look.axis if tick == 0 else look.grid
        body.append(
            f'<line x1="{_n(left)}" y1="{_n(at)}" x2="{_n(right)}" y2="{_n(at)}" '
            f'stroke="{colour}" stroke-width="1"/>'
        )
        body.append(_text(left - 8, at + 4, f"{tick:,}", size.tick, look.muted, text_anchor="end"))
    if not image.periods:
        paragraph_y = top_of_plot + size.plot / 2
        markup, _ = _paragraph(
            left + 12,
            paragraph_y,
            "No month was complete when the data was fetched.",
            size.text,
            look.muted,
            characters(right - left - 24, size.text),
            size.text + 5,
        )
        body.append(markup)
    slot = (right - left) / max(len(image.periods), 1)
    every = label_every(slot, size.tick * CHARACTER * 7 + 14)
    for place, period in enumerate(image.periods):
        centre = left + slot * (place + 0.5)
        if place % every == 0:
            body.append(_text(centre, base + size.tick + 5, period, size.tick, look.muted, text_anchor="middle"))
    marks: list[str] = []
    if image.form == "bars":
        k = len(image.series)
        bar = max(min(BAR_MOST, (slot - GAP * (k + 1)) / k), 1.0)
        group = k * bar + (k - 1) * GAP
        for place, period in enumerate(image.periods):
            start = left + slot * (place + 0.5) - group / 2
            for position, one in enumerate(image.series):
                count = one.counts[period]
                x = start + position * (bar + GAP)
                marks.append(
                    f'<path d="{_bar(x, bar, base, height_of(count))}" '
                    f'fill="{look.colours[position]}" data-period="{_x(period)}" '
                    f'data-series="{_x(one.key)}" data-count="{count}"/>'
                )
    else:
        for position, one in enumerate(image.series):
            colour = look.colours[position]
            points = [
                (left + slot * (place + 0.5), height_of(one.counts[period]))
                for place, period in enumerate(image.periods)
            ]
            if len(points) > 1:
                marks.append(
                    '<polyline points="'
                    + " ".join(f"{_n(x)},{_n(y)}" for x, y in points)
                    + f'" fill="none" stroke="{colour}" stroke-width="2" '
                    f'stroke-linejoin="round" stroke-linecap="round"/>'
                )
            for (x, y_mark), period in zip(points, image.periods):
                marks.append(
                    f'<circle cx="{_n(x)}" cy="{_n(y_mark)}" r="4" fill="{colour}" '
                    f'stroke="{look.surface}" stroke-width="2" data-period="{_x(period)}" '
                    f'data-series="{_x(one.key)}" data-count="{one.counts[period]}"/>'
                )
    body.extend(marks)
    y = base + size.tick + 5 + 28
    paragraph(image.credit, size.small, look.muted, size.small + 4)
    paragraph(COUNTED, size.small, look.muted, size.small + 4)
    paragraph(image.register_url, size.small, look.muted, size.small + 4)
    height = y - size.small - 4 + size.pad + 4
    description = (
        f"{'Bar' if image.form == 'bars' else 'Line'} chart of counts by month from the "
        f"{image.register_name}, as the register stood on {image.fetched}. The page that "
        f"shows this image gives every number in a table."
    )
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{_n(height)}" '
        f'viewBox="0 0 {width} {_n(height)}" role="img" font-family="{_x(FONT)}">'
    )
    parts = [
        head,
        f"<title>{_x(image.title)}</title>",
        f"<desc>{_x(description)}</desc>",
        f'<rect x="0" y="0" width="{width}" height="{_n(height)}" fill="{look.surface}"/>',
        *body,
        "</svg>",
    ]
    return "\n".join(parts) + "\n"


def size_of(text: str) -> tuple[int, int]:
    """The width and height an image's text gives itself, in pixels."""
    head = text.split(">", 1)[0]
    width = int(head.split(' width="', 1)[1].split('"', 1)[0])
    height = float(head.split(' height="', 1)[1].split('"', 1)[0])
    return width, round(height)
