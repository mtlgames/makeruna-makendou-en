"""The English fonts (fonts/*.bdf, ASCII only) in the ROM's formats. Sources and licences: docs/fonts.md."""
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASCII = range(0x20, 0x7F)


def load(name, height, baseline):
    """[(advance, [one byte of pixels per row, bit 7 = left])] for each code of ASCII; baseline = rows above it."""
    glyphs, code, rows = {}, None, None
    for line in (ROOT / "fonts" / f"{name}.bdf").read_text(encoding="utf-8").splitlines():
        key, *args = line.split()
        if key == "ENCODING":
            code = int(args[0])
        elif key == "DWIDTH":
            advance = int(args[0])
        elif key == "BBX":
            w, h, left, bottom = map(int, args)
        elif key == "BITMAP":
            rows = []
        elif key == "ENDCHAR":
            cell, top = [0] * height, baseline - bottom - h
            assert left >= 0 and left + w <= 8 and (not h or 0 <= top <= height - h), f"{name}: {code:#x} leaves its cell"
            cell[top:top + h] = [row >> left for row in rows]
            glyphs[code], rows = (advance, cell), None
        elif rows is not None:
            rows.append(int(key, 16))
    return [glyphs[c] for c in ASCII]


@cache
def dialogue():
    return load("dialogue", 16, 12)


def dialogue_bins():
    """(widths, glyphs) for asm/text.asm."""
    font = dialogue()
    return bytes(advance for advance, _ in font), b"".join(bytes(cell) for _, cell in font)


DROP = {"?": 3, "$": 1, "&": 5, "0": 2, "2": 5, "3": 2, "4": 0, "E": 2, "F": 2, "K": 1, "S": 2, "k": 1}


def bubble():
    """The bubble font with its seven-row letters cut to six: lines are 8 pixels apart, and a tail would touch the next one.
    The row that goes is the first of two equal ones, or DROP's."""
    out = []
    for code, (_, cell) in zip(ASCII, load("bubble", 8, 7)):
        if cell[0]:
            k = next((k for k in range(6) if cell[k] == cell[k + 1]), DROP.get(chr(code), 3))
            cell = [0, *cell[:k], *cell[k + 1:]]
        out.append(cell)
    return out


def bubble_tiles():
    """2bpp tiles in the kana tiles' colours: ink 3 on paper 2."""
    return b"".join(bytes(b for row in cell for b in (row, 0xFF)) for cell in bubble())


def width(text):
    """Pixels a dialogue line takes, without the blank column after its last letter."""
    font = dialogue()
    return max(sum(font[ord(c) - 0x20][0] for c in text) - 1, 0)
