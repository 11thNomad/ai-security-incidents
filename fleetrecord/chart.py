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
text in text colours, never in a series colour. The two series colours used
first passed that guidance's palette check for colour blindness and contrast
on the light surface. The image has its own light surface, so it reads the
same on any page.

Written by an AI builder session (Claude) in step E6. An AI builder session
(Claude) added the line `COUNTED` for the quiet launch.
"""

from __future__ import annotations

import html
from dataclasses import dataclass

# The width of an image on a chart's own page, and of each of the images set
# side by side on the page where the registers disagree.
WIDTH = 720
NARROW = 480
LEFT = 56
RIGHT = 24
PLOT_HEIGHT = 240
FONT = "system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif"

SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e4e3df"
AXIS = "#a9a8a3"
# The categorical colours, in a fixed order. A colour follows a series by its
# place in the chart file, never by its rank.
COLOURS = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")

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

# How many characters a line of text may hold before it wraps, by its size, in
# an image of the full width. A narrower image wraps sooner.
TITLE_WRAP = 76
TEXT_WRAP = 104
SMALL_WRAP = 114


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


def step_for(top: int) -> int:
    """The step between ticks on the count axis: 1, 2 or 5 times a power of
    ten, with at most five steps from zero to the top."""
    step = 1
    while True:
        for factor in (1, 2, 5):
            if -(-max(top, 1) // (step * factor)) <= 5:
                return step * factor
        step *= 10


def label_every(slot: float) -> int:
    """How many periods apart the period labels stand, so that they do not run
    into each other."""
    for every in (1, 2, 3, 4, 6, 12, 24, 60, 120):
        if slot * every >= 60:
            return every
    return 240


def _text(x: float, y: float, words: str, size: int, colour: str = TEXT, **extra: str) -> str:
    attributes = "".join(f' {name.replace("_", "-")}="{_x(value)}"' for name, value in extra.items())
    return (
        f'<text x="{_n(x)}" y="{_n(y)}" font-size="{size}" fill="{colour}"{attributes}>'
        f"{_x(words)}</text>"
    )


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


def svg(image: Image) -> str:
    """The image as SVG text."""
    if image.form not in ("line", "bars"):
        raise ValueError(f"a chart is drawn as `line` or `bars`, not {image.form!r}")
    if len(image.series) > len(COLOURS):
        raise ValueError("a chart of more than eight series cannot be told apart by colour")
    width = image.width
    title_wrap = TITLE_WRAP * width // WIDTH
    text_wrap = TEXT_WRAP * width // WIDTH
    small_wrap = SMALL_WRAP * width // WIDTH
    body: list[str] = []
    y = 30.0
    for line in wrap(image.title, title_wrap):
        body.append(_text(16, y, line, 16, TEXT, font_weight="600"))
        y += 22
    body.append(_text(16, y, image.register_name, 12, MUTED))
    y += 17
    for line in wrap(
        f"Counts by month as the register stood on {image.fetched}. Open months after "
        f"{image.complete_through} are left out.",
        text_wrap,
    ):
        body.append(_text(16, y, line, 12, MUTED))
        y += 17
    if len(image.series) > 1:
        y += 6
        x = 16.0
        for place, one in enumerate(image.series):
            colour = COLOURS[place]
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
            body.append(_text(x + 20, y, one.label, 12, TEXT))
            x += 20 + 7 * len(one.label) + 18
        y += 14
    y += 18
    body.append(_text(LEFT, y, image.axis, 11, MUTED))
    top_of_plot = y + 12
    base = top_of_plot + PLOT_HEIGHT
    right = width - RIGHT
    counts = [one.counts[period] for one in image.series for period in image.periods]
    step = step_for(max(counts, default=0))
    top_value = step * -(-max(max(counts, default=0), 1) // step)

    def height_of(count: int) -> float:
        return base - PLOT_HEIGHT * count / top_value

    for tick in range(0, top_value + 1, step):
        at = height_of(tick)
        colour = AXIS if tick == 0 else GRID
        body.append(
            f'<line x1="{_n(LEFT)}" y1="{_n(at)}" x2="{_n(right)}" y2="{_n(at)}" '
            f'stroke="{colour}" stroke-width="1"/>'
        )
        body.append(_text(LEFT - 8, at + 4, f"{tick:,}", 11, MUTED, text_anchor="end"))
    if not image.periods:
        body.append(
            _text(LEFT + 12, top_of_plot + PLOT_HEIGHT / 2, "No month was complete when the data "
                  "was fetched.", 12, MUTED)
        )
    slot = (right - LEFT) / max(len(image.periods), 1)
    every = label_every(slot)
    for place, period in enumerate(image.periods):
        centre = LEFT + slot * (place + 0.5)
        if place % every == 0:
            body.append(_text(centre, base + 16, period, 11, MUTED, text_anchor="middle"))
    marks: list[str] = []
    if image.form == "bars":
        k = len(image.series)
        bar = max(min(BAR_MOST, (slot - GAP * (k + 1)) / k), 1.0)
        group = k * bar + (k - 1) * GAP
        for place, period in enumerate(image.periods):
            start = LEFT + slot * (place + 0.5) - group / 2
            for position, one in enumerate(image.series):
                count = one.counts[period]
                x = start + position * (bar + GAP)
                marks.append(
                    f'<path d="{_bar(x, bar, base, height_of(count))}" '
                    f'fill="{COLOURS[position]}" data-period="{_x(period)}" '
                    f'data-series="{_x(one.key)}" data-count="{count}"/>'
                )
    else:
        for position, one in enumerate(image.series):
            colour = COLOURS[position]
            points = [
                (LEFT + slot * (place + 0.5), height_of(one.counts[period]))
                for place, period in enumerate(image.periods)
            ]
            if len(points) > 1:
                marks.append(
                    '<polyline points="'
                    + " ".join(f"{_n(x)},{_n(y)}" for x, y in points)
                    + f'" fill="none" stroke="{colour}" stroke-width="2" '
                    f'stroke-linejoin="round" stroke-linecap="round"/>'
                )
            for (x, y), period in zip(points, image.periods):
                marks.append(
                    f'<circle cx="{_n(x)}" cy="{_n(y)}" r="4" fill="{colour}" '
                    f'stroke="{SURFACE}" stroke-width="2" data-period="{_x(period)}" '
                    f'data-series="{_x(one.key)}" data-count="{one.counts[period]}"/>'
                )
    body.extend(marks)
    y = base + 44
    for line in wrap(image.credit, small_wrap) + wrap(COUNTED, small_wrap):
        body.append(_text(16, y, line, 11, MUTED))
        y += 15
    body.append(_text(16, y, image.register_url, 11, MUTED))
    height = y + 18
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
        f'<rect x="0" y="0" width="{width}" height="{_n(height)}" fill="{SURFACE}"/>',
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
