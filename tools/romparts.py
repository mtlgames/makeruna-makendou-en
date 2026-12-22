"""Take the ROM apart into the parts we translate and put them back: both text blocks (with their pointers) and the graphics rows.

    parts = unpack(rom); new = repack(rom, parts)   # parts unchanged -> new == rom (tests/test_identity.py)

Text goes back to back from the block's start and every pointer site gets the string's new address. Lists: docs/re/*.tsv."""
from pathlib import Path

from bps import snes_checksum
from tbl import Table
from tiles import SIZE, decode, encode

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = {  # name: (first byte, end, table, list); all in bank $00, which the readers assume
    "dialogue": (0x3151, 0x4093, "jp.tbl", "strings.tsv"),
    "speeches": (0x4986, 0x4E68, "jp_speech.tbl", "speeches.tsv"),
}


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
    """Every (first byte, end) that repack writes, header checksum included."""
    for lo, hi, _, tsv in BLOCKS.values():
        yield lo, hi
        yield from ((at, at + 2) for r in rows(tsv) for at in sites(r))
    for r in rows("graphics.tsv"):
        yield from spans(r)
    yield 0x7FDC, 0x7FE0


def unpack(rom):
    """{block: {string id: text}} plus "gfx": {row id: [one list of 64 colour indices per tile]}."""
    parts = {name: {r["id"]: Table.load(ROOT / "tbl" / tbl).decode(rom, int(r["file"], 16))[0] for r in rows(tsv)}
             for name, (_, _, tbl, tsv) in BLOCKS.items()}
    parts["gfx"] = {}
    for r in rows("graphics.tsv"):
        fmt = f"snes{r['bpp']}"
        parts["gfx"][r["id"]] = [decode(fmt, rom[at:at + SIZE[fmt]]) for lo, hi in spans(r) for at in range(lo, hi, SIZE[fmt])]
    return parts


def repack(rom, parts):
    rom = bytearray(rom)
    for name, (lo, hi, tbl, tsv) in BLOCKS.items():
        table, pos = Table.load(ROOT / "tbl" / tbl), lo
        for r in rows(tsv):
            raw = table.encode(parts[name][r["id"]])
            if pos + len(raw) > hi:
                raise ValueError(f"{name}: string {r['id']} ends {pos + len(raw) - hi} bytes past the block")
            rom[pos:pos + len(raw)] = raw
            for at in sites(r):
                rom[at:at + 2] = (pos | 0x8000).to_bytes(2, "little")
            pos += len(raw)
        rom[pos:hi] = b"\xff" * (hi - pos)
    for r in rows("graphics.tsv"):
        fmt, tiles = f"snes{r['bpp']}", iter(parts["gfx"][r["id"]])
        for lo, hi in spans(r):
            for at in range(lo, hi, SIZE[fmt]):
                rom[at:at + SIZE[fmt]] = encode(fmt, next(tiles))
    return snes_checksum(rom)[0]
