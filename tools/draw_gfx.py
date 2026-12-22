"""Draw the English pictures of the graphics rows into gfx/*.txt (form: tools/gfx.py). Needs Pillow and the original ROM;
the build only reads the results, so run it after a change here:  python -X utf8 tools/draw_gfx.py [ROW ..]"""
import sys

from PIL import Image, ImageDraw, ImageFont

import fonts
from gfx import ART, ROOT, original, show
from romparts import unpack

PARTS = unpack((ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes())
TITLES = ["Might Makes Makendo!", "Hardcore Enka! Do I Sea Japan!?", "Mai-day! Mai-day on the Seabed!",
          "Super-Alloy Ding-Dong Hall!", "I've Been Warring on the Railroad.", "Ah, Beautiful Love, Guts and Youth",
          "Final Battle! The School Gate, at Last!!"]
SMALL = {  # narrow capitals, 5 rows; TALL repeats rows for the taller sizes
    "A": ".#. #.# ### #.# #.#", "B": "##. #.# ##. #.# ##.", "D": "##. #.# #.# #.# ##.", "E": "### #.. ##. #.. ###",
    "G": ".## #.. #.# #.# .##", "H": "#.# #.# ### #.# #.#", "I": "# # # # #", "K": "#.# #.# ##. #.# #.#",
    "L": "#.. #.. #.. #.. ###", "M": "#...# ##.## #.#.# #...# #...#", "N": "#..# ##.# #.## #..# #..#",
    "O": "### #.# #.# #.# ###", "P": "##. #.# ##. #.. #..", "R": "##. #.# ##. #.# #.#", "S": ".## #.. .#. ..# ##.",
    "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###", "W": "#...# #...# #.#.# ##.## #...#",
    "Y": "#.# #.# .#. .#. .#.", " ": ". . . . .",
}
TALL = {5: [0, 1, 2, 3, 4], 7: [0, 1, 1, 2, 3, 3, 4], 9: [0, 1, 1, 1, 2, 3, 3, 3, 4]}


def small(text, height):
    """Rows of booleans, one blank column between letters."""
    glyphs = [SMALL[c].split() for c in text]
    return [[c == "#" for c in ".".join(g[r] for g in glyphs)] for r in TALL[height]]


def art(rows):
    return [[c == "#" for c in row] for row in rows]


def put(pic, mask, x, y, ink):
    for j, row in enumerate(mask):
        for i, on in enumerate(row):
            if on:
                pic[y + j][x + i] = ink


def fill(pic, x0, y0, x1, y1, paper):
    for y in range(y0, y1):
        pic[y][x0:x1] = [paper] * (x1 - x0)


def centre(mask, x0, x1):
    return x0 + (x1 - x0 - len(mask[0])) // 2


def around(x, y, w, h):
    """(x, y) and its neighbours, corners too, inside a w x h picture."""
    return [(i, j) for j in range(max(y - 1, 0), min(y + 2, h)) for i in range(max(x - 1, 0), min(x + 2, w))]


def outline(mask, ink, edge):
    """Colour indices: the mask in ink, every pixel touching it in edge."""
    h, w = len(mask), len(mask[0])
    return [[ink if mask[y][x] else edge if any(mask[j][i] for i, j in around(x, y, w, h)) else 0 for x in range(w)] for y in range(h)]


def lettering(font, text, w, h, stroke):
    """Mask of text in a display font, stretched to fill w x h exactly."""
    big = ImageFont.truetype(ROOT / "fonts" / f"{font}-Regular.ttf", 200)
    x0, y0, x1, y1 = big.getbbox(text, stroke_width=stroke)
    im = Image.new("L", (int(x1 - x0), int(y1 - y0)))
    ImageDraw.Draw(im).text((-x0, -y0), text, 255, font=big, stroke_width=stroke)
    im = im.resize((w, h), Image.Resampling.BOX)
    return [[im.getpixel((x, y)) > 120 for x in range(w)] for y in range(h)]


def hud(row, text, ink, paper, x0, x1):
    """A label on the bars: letters 7 high in the top 7 pixels, like the kana."""
    pic, mask = original(row, PARTS), small(text, 7)
    fill(pic, x0, 0, x1, 8, paper)
    put(pic, mask, centre(mask, x0, x1), 0, ink)
    return pic


def ippon():
    pic = [[False] * 80 for _ in range(32)]
    put(pic, lettering("KaushanScript", "Ippon!", 78, 30, 5), 1, 1, True)
    return outline(pic, 1, 2)


def bus():
    pic, mask = original("bus", PARTS), small("HERORIN", 7)
    for line in pic:  # the kana's reds; the blue small print stays
        line[2:30] = [7 if c in (9, 0xA, 0xB) else c for c in line[2:30]]
    put(pic, mask, centre(mask, 2, 30), 4, 0xA)
    return pic


def ikidomari():
    pic = original("ikidomari", PARTS)
    for y in range(4, 46):
        pic[y][1:15] = [c if c in (7, 8) else 8 for c in pic[y][1:15]]
    for text, y in (("NO", 7), ("WAY", 20), ("OUT", 33)):
        mask = small(text, 9)
        put(pic, mask, centre(mask, 1, 15), y, 1)
    return pic


def station():
    """The name, mountains for the kanji 山奥 (only 16 pixels of that line are free), and the next stop."""
    pic = original("station", PARTS)
    fill(pic, 9, 6, 39, 16, 0xD)
    fill(pic, 16, 16, 32, 23, 0xD)  # the cells beside these two share one tile
    put(pic, small("YAMAOKU", 7), 9, 7, 8)
    put(pic, art(["......#.........", ".....#.#...#....", "....#...#.#.#...", "...#.....#...#..", "..#...........#.",
                  ".#.............#"]), 16, 16, 9)
    line = next(y for y in range(20, 28) if pic[y][30] == 8)  # the rule under the name
    fill(pic, 9, line + 1, 39, 33, 0xD)
    for y in range(line + 1, 32):
        pic[y][19] = 8
    # T and o share their gap: the space is 16 pixels wide
    put(pic, art(["###.............", ".#..............", ".#.###.#...#.###", ".#.#.#.#.#.#.#.#", ".#.#.#.#.#.#.#.#",
                  ".#.###..#.#..#.#"]), 22, line + 2, 8)
    return pic


def pillar():
    """The school's name reads downwards, turned a quarter to the right, in two lines (the first on the right)."""
    pic = original("pillar", PARTS)
    fill(pic, 2, 2, 14, 45, 0xE)
    for text, right in (("UTSUKUSHI", 13), ("GAHAHARA", 7)):
        mask = small(text, 5)
        top = 2 + (43 - len(mask[0])) // 2
        for j, row in enumerate(mask):
            for i, on in enumerate(row):
                if on:
                    pic[top + i][right - j] = 0xC
    return pic


def soba():
    pic, mask = original("soba", PARTS), small("SOBA UDON", 9)
    fill(pic, 6, 0, 44, 16, 6)
    put(pic, mask, centre(mask, 6, 44), 1, 1)
    return pic


def title(text):
    """A round title: 28 x 2 tiles, ink 3 with an outline of 1 like the Japanese ones."""
    pic, pen = [[False] * 224 for _ in range(16)], (224 - fonts.width(text)) // 2
    for c in text:
        advance, cell = fonts.dialogue()[ord(c) - 0x20]
        put(pic, [[bool(bits & 0x80 >> x) for x in range(8)] for bits in cell], pen, 0, True)
        pen += advance
    return outline(pic, 3, 1)


def orb(old):
    """The burning orb over 魔: its yellow, flooded from two seeds, and the black line round it."""
    todo, seen = [(80, 32), (88, 12)], set()
    while todo:
        x, y = todo.pop()
        if (x, y) not in seen and 66 <= x < 98 and 0 <= y < 54 and old[y][x] in (12, 13):
            seen.add((x, y))
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return seen


def sword(old):
    """The bamboo sword: the white and yellow within 5 pixels of its axis."""
    return {(x, y) for y in range(20, 109) for x in range(36, 58)
            if old[y][x] in (12, 13, 14, 15) and abs(x - 55 + (y - 23) / 6) <= 5 and (x < 57 or y < 35)}


def eyes(old):
    return {(x, y) for y in range(79, 90) for x in range(70, 92) if old[y][x] in (14, 15)}


FLAME = [(64, 13), (68, 9), (72, 8), (76, 7), (80, 6), (84, 5), (88, 4), (92, 3), (112, 2)]  # (end line, colour)
MAKENDO = [("M", 56, 31, 22, 107), ("A", 77, 50, 27, 104), ("K", 104, 28, 20, 108), ("E", 124, 35, 16, 104),
           ("N", 140, 27, 20, 108), ("D", 160, 33, 18, 104), ("O", 178, 26, 19, 107)]  # letter, x, top, width, bottom
CYAN = {  # letters 27 high for MAKE / RUNA!: "repeat row .."
    "M": "3 ###...### 2 ####.#### 5 ######### 3 ###.#.### 14 ###...###",
    "A": "2 ..###.. 3 .#####. 9 ###..## 5 ####### 8 ###..##",
    "K": "6 ###..### 3 ###.###. 3 ######.. 3 #####... 3 ######.. 3 ###.###. 6 ###..###",
    "E": "5 ####### 6 ###.... 5 ######. 6 ###.... 5 #######",
    "R": "2 #####.. 3 ####### 6 ###..## 3 ####### 3 #####.. 10 ###..##",
    "U": "21 ###..## 3 ####### 3 .#####.",
    "N": "4 ###..### 4 ####.### 7 ######## 4 ###.#### 8 ###..###",
    "!": "18 ### 4 ... 5 ###",
}
OVER_A = 9# the orb and the eyes move right this far, onto the A


def logo():
    """MAKERUNA! in the cyan of 負けるな, MAKENDO in the flames of 魔剣道; sword, orb and eyes are the original's pixels.
    The build keeps each cell's palette: 3 (yellow, cyan) down to line 64 and left of x 48, else 2 (flames)."""
    old = original("logo", PARTS)
    h, w = len(old), len(old[0])
    pic = [[0] * w for _ in range(h)]

    def paint(pixels, colour):
        """Black line round the pixels first, then the pixels."""
        for x, y in pixels:
            for i, j in around(x, y, w, h):
                pic[j][i] = 1
        for x, y in pixels:
            pic[y][x] = colour(x, y)

    def letters(font, text, x, y, width, height, stroke, colour):
        mask = lettering(font, text, width, height, stroke)
        paint([(x + i, y + j) for j, row in enumerate(mask) for i, on in enumerate(row) if on], colour)

    for c, x, top, width, bottom in MAKENDO:
        letters("Shojumaru", c, x, top, width, bottom - top, 0, lambda x, y: next(c for end, c in FLAME if y < end))
    for text, x, top in (("MAKE", 5, 36), ("RUNA!", 1, 68)):
        for c in text:
            spec = CYAN[c].split()
            rows = [row for n, row in zip(spec[::2], spec[1::2]) for _ in range(int(n))]
            paint([(x + i + (26 - j) // 6, top + j) for j, row in enumerate(rows) for i, on in enumerate(row) if on == "#"],
                  lambda x, y: 3)  # leaning like the sword
            x += len(rows[0]) + 1
    for part in (orb(old), eyes(old)):
        paint([(x + OVER_A, y) for x, y in part], lambda x, y: old[y][x - OVER_A])
    paint(sword(old), lambda x, y: old[y][x])
    return pic


DRAW = {"hud_ki": lambda: hud("hud_ki", "SPIRIT", 1, 3, 3, 26), "hud_hp": lambda: hud("hud_hp", "HEALTH", 1, 3, 3, 26),
        "hud_boss": lambda: hud("hud_boss", "BOSS", 3, 1, 1, 23), "ippon": ippon, "bus": bus, "ikidomari": ikidomari,
        "station": station, "pillar": pillar, "soba": soba, "logo": logo,
        **{f"round{n}": lambda text=text: title(text) for n, text in enumerate(TITLES, 1)}}

if __name__ == "__main__":
    ART.mkdir(exist_ok=True)
    for name in sys.argv[1:] or DRAW:
        (ART / f"{name}.txt").write_text(show(DRAW[name]()) + "\n", encoding="ascii", newline="\n")
        print(name)
