"""Graphics rows as pictures: which tile of docs/re/graphics.tsv sits where on screen, and the English art of gfx/*.txt.

    python -X utf8 tools/gfx.py show ROW [en]    print a row's picture, one hex digit (colour index) a pixel

gfx/<row>.txt holds a row's English picture in the form `show` prints; tools/draw_gfx.py writes them. The build puts
them in place of the Japanese tiles, gives the logo a new tilemap and hands the round titles to asm/text.asm."""
import sys
from pathlib import Path

from romparts import LOGO
from tiles import encode

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "gfx"
LAYOUT = {  # row: (columns, tile numbers in reading order); a tile shown twice must get the same pixels twice
    "ippon": (10, range(40)),
    "hud_ki": (4, range(4)),
    "hud_hp": (4, range(4)),
    "hud_boss": (3, range(3)),
    "bus": (4, [0, 1, 6, 7, 2, 3, 4, 5]),
    "ikidomari": (2, range(12)),
    "station": (6, [*range(16), 13, *range(16, 29)]),
    "pillar": (2, range(12)),
    "soba": (6, [*range(4, 10), 3, *range(10, 15)]),
}
ROUNDS = [f"round{n}" for n in range(1, 8)]


def picture(tiles, cols, order, flips=None):
    """Rows of colour indices: tile order[i] in cell i, cols cells a row; flips[i] bit 0 = left-right, bit 1 = upside down."""
    order = list(order)
    flips = flips or [0] * len(order)
    pic = [[0] * (cols * 8) for _ in range(len(order) // cols * 8)]
    for i, (t, flip) in enumerate(zip(order, flips)):
        for j, c in enumerate(tiles[t]):
            x, y = (7 - j % 8 if flip & 1 else j % 8), (7 - j // 8 if flip & 2 else j // 8)
            pic[i // cols * 8 + y][i % cols * 8 + x] = c
    return pic


def original(row, parts):
    """The Japanese picture of a row (not the round titles: tools/roundtitles.py draws those)."""
    if row == "logo":
        words = parts["logo_map"]
        return picture(parts["gfx"]["logo"], LOGO[1], [w & 0x3FF for w in words], [w >> 14 for w in words])
    return picture(parts["gfx"][row], *LAYOUT[row])


def logo_palette(col, row):
    """3 holds yellow, cyan and the sword; 2 the flames below line 64, right of the sword."""
    return 2 if row >= 10 and col >= 6 or row >= 8 and col >= 8 else 3


def cut(pic):
    """The 8x8 tiles of a picture in reading order, each a flat list of 64."""
    return [[pic[y + j][x + i] for j in range(8) for i in range(8)] for y in range(0, len(pic), 8) for x in range(0, len(pic[0]), 8)]


def english(row):
    return [[int(c, 16) for c in line] for line in (ART / f"{row}.txt").read_text(encoding="ascii").split()]


def redraw(parts):
    """parts of romparts.unpack with the English pictures in."""
    gfx = dict(parts["gfx"])
    for row, (_, order) in LAYOUT.items():
        cells, order, tiles, done = cut(english(row)), list(order), list(gfx[row]), {}
        if len(cells) != len(order):
            raise ValueError(f"gfx/{row}.txt: {len(cells)} tiles, the row has {len(order)}")
        for t, cell in zip(order, cells):
            if done.setdefault(t, cell) != cell:
                raise ValueError(f"gfx/{row}.txt: tile {t} is on screen twice with different pixels")
            tiles[t] = cell
        gfx[row] = tiles
    blank = [0] * 64
    tiles, words = [blank], []
    for i, cell in enumerate(cut(english("logo"))):
        if cell not in tiles:
            tiles.append(cell)
        words.append(0x2000 | logo_palette(i % LOGO[1], i // LOGO[1]) << 10 | tiles.index(cell))
    if len(tiles) > len(gfx["logo"]):
        raise ValueError(f"gfx/logo.txt: {len(tiles)} different tiles, there is room for {len(gfx['logo'])}")
    gfx["logo"] = tiles + [blank] * (len(gfx["logo"]) - len(tiles))
    for row in ROUNDS:  # their tiles moved to cards()
        gfx[row] = [blank] * len(gfx[row])
    return parts | {"gfx": gfx, "logo_map": words}


def cards():
    """The 7 round titles for asm/text.asm: 28 x 2 tiles each, 2bpp."""
    return b"".join(encode("snes2", cell) for row in ROUNDS for cell in cut(english(row)))


def show(pic):
    return "\n".join("".join(f"{c:x}" for c in line) for line in pic)


if __name__ == "__main__":
    from romparts import unpack
    row = sys.argv[2]
    rom = (ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()
    print(show(english(row) if sys.argv[3:] else original(row, unpack(rom))))
