"""Take the ROM apart into the parts we translate and put them back: both text blocks (with their pointers) and the graphics rows.

    parts = unpack(rom); new = repack(rom, parts)   # parts unchanged -> new == rom (tests/test_identity.py)

Text goes back to back from the block's start, then on into SPARE; every pointer site gets the string's new address.
Lists: docs/re/*.tsv."""
import re
from pathlib import Path

import fonts
from bps import snes_checksum
from tbl import TOKEN, Table
from tiles import SIZE, decode, encode

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = {  # name: (first byte, end, table, list); all in bank $00, which the readers assume
    "dialogue": (0x3151, 0x4093, "jp.tbl", "strings.tsv"),
    "speeches": (0x4986, 0x4E68, "jp_speech.tbl", "speeches.tsv"),
}
SPARE = (0x64C0, 0x7C80)  # unused FF bytes in bank $00, up to the staff roll of asm/text.asm; the FFs before it end a wave table (docs/re/text.md "Free space")
KANA_TILES = 0x40700  # 8x8 kana of the speech font, tile $70 on; the English speeches put ASCII there
LOGO = (0x3E1CD, 25, 14)  # title logo tilemap: file offset, columns, rows of 16-bit words
LETTERS = [c for c in fonts.ASCII if chr(c) not in "{}[]"]  # those four are markup in script/


def rows(name):
    head, *lines = (ROOT / "docs" / "re" / name).read_text(encoding="utf-8").splitlines()
    return [dict(zip(head.split("\t"), ln.split("\t"), strict=True)) for ln in lines]


def sites(row):
    """File offsets of the 16-bit pointers to a string."""
    for site in row["pointer_sites"].split():
        if site != "-":
            bank, addr = (int(x, 16) for x in site.split(":"))
            yield bank * 0x8000 + (addr & 0x7FFF)


def spans(row):
    """(first byte, end) of each tile range of a graphics row."""
    return [tuple(int(x, 16) for x in span.split("-")) for span in row["file_ranges"].split()]


def owned():
    """Every (first byte, end) that repack writes when nothing is translated, header checksum included."""
    for lo, hi, _, tsv in BLOCKS.values():
        yield lo, hi
        yield from ((at, at + 2) for r in rows(tsv) for at in sites(r))
    for r in rows("graphics.tsv"):
        yield from spans(r)
    yield LOGO[0], LOGO[0] + LOGO[1] * LOGO[2] * 2
    yield 0x7FDC, 0x7FE0


def table(name, english=False):
    """Dialogue has room for both languages in one table; speeches have one byte a character, so one or the other."""
    lines = (ROOT / "tbl" / BLOCKS[name][2]).read_text(encoding="utf-8").splitlines()
    if name == "dialogue":
        return Table(lines + [f"{c:02X}01=" + (chr(c) if c > 0x20 else r"\s") for c in LETTERS])
    if english:
        return Table(["FF={nl}", "FFFF={end}"] + [f"{0x50 + c:02X}=" + (chr(c) if c > 0x20 else r"\s") for c in LETTERS])
    return Table(lines)


def is_english(name, texts):
    """True if the speeches are in English. They share their tiles with the kana, so a mix can't be built."""
    if name != "speeches":
        return False
    plain = [TOKEN.sub("", t) for t in texts]
    latin, japanese = any(re.search("[A-Za-z]", t) for t in plain), any(re.search("[^ -~]", t) for t in plain)
    if latin and japanese:
        raise ValueError("speeches: some English, some Japanese; the build needs all of them in one language")
    return latin


def unpack(rom):
    """{block: {string id: text}} plus "gfx": {row id: [one list of 64 colour indices per tile]} and "logo_map": [word]."""
    parts = {name: {r["id"]: table(name).decode(rom, int(r["file"], 16))[0] for r in rows(tsv)}
             for name, (_, _, _, tsv) in BLOCKS.items()}
    parts["gfx"] = {}
    for r in rows("graphics.tsv"):
        fmt = f"snes{r['bpp']}"
        parts["gfx"][r["id"]] = [decode(fmt, rom[at:at + SIZE[fmt]]) for lo, hi in spans(r) for at in range(lo, hi, SIZE[fmt])]
    at, cols, lines = LOGO
    parts["logo_map"] = [int.from_bytes(rom[i:i + 2], "little") for i in range(at, at + cols * lines * 2, 2)]
    return parts


def repack(rom, parts):
    rom, spare = bytearray(rom), SPARE[0]
    for name, (lo, hi, _, tsv) in BLOCKS.items():
        english, pos = is_english(name, parts[name].values()), lo
        codes = table(name, english)
        for r in rows(tsv):
            raw = codes.encode(parts[name][r["id"]])
            if pos + len(raw) <= hi:
                at, pos = pos, pos + len(raw)
            else:
                at, spare = spare, spare + len(raw)
            if spare > SPARE[1]:
                raise ValueError(f"{name}: string {r['id']} ends {spare - SPARE[1]} bytes past the spare room")
            rom[at:at + len(raw)] = raw
            for site in sites(r):
                rom[site:site + 2] = (at | 0x8000).to_bytes(2, "little")
        rom[pos:hi] = b"\xff" * (hi - pos)
        if english:
            tiles = fonts.bubble_tiles()
            rom[KANA_TILES:KANA_TILES + len(tiles)] = tiles
    for r in rows("graphics.tsv"):
        fmt, tiles = f"snes{r['bpp']}", iter(parts["gfx"][r["id"]])
        for lo, hi in spans(r):
            for at in range(lo, hi, SIZE[fmt]):
                rom[at:at + SIZE[fmt]] = encode(fmt, next(tiles))
    rom[LOGO[0]:LOGO[0] + LOGO[1] * LOGO[2] * 2] = b"".join(w.to_bytes(2, "little") for w in parts["logo_map"])
    return snes_checksum(rom)[0]
