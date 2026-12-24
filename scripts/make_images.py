"""Draw the images used in the profile README.

Run with: python scripts/make_images.py   (needs fonttools)

Text is drawn as outlines, so it looks the same on every device. Every image has
its own background, so one file works in both light and dark mode.
"""

from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
FONTS = Path("C:/Windows/Fonts")
NAVY, SKY, CORAL, GREEN, AMBER, WHITE = "#10233F", "#9AD4F0", "#F0533A", "#1B8576", "#F6A723", "#FFFFFF"
NAME, ROLE = "Ahmed Mustafa Erfan", "AI and Data Engineer"


def num(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


class Font:
    def __init__(self, file):
        self.font = TTFont(FONTS / file)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.upm

    def draw(self, text, x, y, size, fill):
        scale = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=num)
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


BOLD = Font("TCB_____.TTF")  # Tw Cen MT Bold
PLAIN = Font("TCM_____.TTF")  # Tw Cen MT


def svg(width, height, shown, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{shown}" height="{shown * height / width:.0f}" '
        f'viewBox="0 0 {num(width)} {num(height)}" role="img"><title>{escape(title)}</title>{"".join(body)}</svg>\n'
    )


# Each letter of AHMED, made from a few plain shapes in a 110 x 110 square: (tile colour, shapes).
LETTERS = (
    (SKY, f'<path d="M0 110L55 0L110 110Z" fill="{NAVY}"/><circle cx="55" cy="83" r="13" fill="{SKY}"/>'),
    (CORAL, f'<path d="M0 0H34V110H0ZM76 0H110V110H76Z" fill="{WHITE}"/><circle cx="55" cy="55" r="21.5" fill="{WHITE}"/>'),
    (NAVY, f'<path d="M0 110V0L55 69L110 0V110Z" fill="{AMBER}"/>'),
    (GREEN, f'<path d="M6 0H104V28H6ZM6 41H86V69H6ZM6 82H104V110H6Z" fill="{WHITE}"/>'),
    (AMBER, f'<path d="M8 0H47A55 55 0 0 1 47 110H8Z" fill="{NAVY}"/>'),
)


def tiles(width):
    """A row of five square tiles across the whole width."""
    side = width / len(LETTERS)
    scale, edge = side * 0.65 / 110, side * 0.175
    body = []
    for i, (colour, shapes) in enumerate(LETTERS):
        body.append(f'<rect x="{num(i * side)}" width="{num(side + 0.5)}" height="{num(side)}" fill="{colour}"/>')
        body.append(f'<g transform="translate({num(i * side + edge)} {num(edge)}) scale({scale:.4f})">{shapes}</g>')
    return side, body


def header(width, height, shown, left, name_at, name_size, role_at, role_size):
    side, row = tiles(width)
    # The navy block starts a little early so no gap shows under the tiles.
    return svg(width, height, shown, f"{NAME}, {ROLE}", [
        *row,
        f'<rect y="{num(side - 0.7)}" width="{width}" height="{num(height - side + 0.7)}" fill="{NAVY}"/>',
        BOLD.draw(NAME, left, name_at, name_size, WHITE),
        PLAIN.draw(ROLE, left + 1, role_at, role_size, SKY),
    ])


def button(label, fill):
    size, height, pad = 18, 40, 18
    width = round(BOLD.width(label, size) + 2 * pad)
    return svg(width, height, width, label, [
        f'<rect width="{width}" height="{height}" fill="{fill}"/>',
        BOLD.draw(label, (width - BOLD.width(label, size)) / 2, 26, size, NAVY),
    ])


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    phone_name = (360 - 2 * 20) / BOLD.width(NAME, 1)  # the name fills the phone width
    files = {
        "header.svg": header(846, 296, 846, 32, 228, 44, 265, 29),
        "header-narrow.svg": header(360, 182, 480, 20, 118, phone_name, 151, 26),
        "button-email.svg": button("Email me", AMBER),
        "button-linkedin.svg": button("LinkedIn", SKY),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(name, len(content))
