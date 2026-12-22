"""Render a whole stage's foreground map to PNG from a stage dump (tools/debug/stage_dump.lua): stagemap.py DUMP_PREFIX OUT.png [ROWS=8, 0 = block sheet]

Map: bank:addr at DP $CF/$D1, rows of 64 block ids (2 bytes each). Block = 8x8 tilemap words (128 bytes) at $7E8000 + id*128.
Tiles: 4bpp at VRAM word $3000. docs/re/graphics.md"""
import sys
from pathlib import Path

from PIL import Image

ROM = Path(__file__).resolve().parents[1] / "rom" / "Makeruna! Makendou (Japan).sfc"


def palette(pal):
    cols = [int.from_bytes(pal[i:i + 2], "little") for i in range(0, 512, 2)]
    return [tuple((c >> s & 31) * 255 // 31 for s in (0, 5, 10)) for c in cols]


def draw_block(words, vram, cols):
    im = Image.new("RGB", (64, 64), cols[0])
    px = im.load()
    for i in range(64):
        w = words[i * 2] | words[i * 2 + 1] << 8
        base, pal = 0x6000 + (w & 0x3FF) * 32, (w >> 10 & 7) * 16
        for y in range(8):
            r = base + 2 * (7 - y if w & 0x8000 else y)
            p = vram[r], vram[r + 1], vram[r + 16], vram[r + 17]
            for x in range(8):
                b = x if w & 0x4000 else 7 - x
                c = sum((p[k] >> b & 1) << k for k in range(4))
                if c:
                    px[i % 8 * 8 + x, i // 8 * 8 + y] = cols[pal + c]
    return im


def main(prefix, out, rows=8):
    vram, pal, ram = (Path(f"{prefix}.{e}.bin").read_bytes() for e in ("vram", "pal", "ram"))
    rom, cols = ROM.read_bytes(), palette(pal)
    src = ((ram[0xD1] & 0x7F) << 15) + (ram[0xCF] | (ram[0xD0] & 0x7F) << 8)
    print(f"map ${ram[0xD1]:02X}:{ram[0xD0]:02X}{ram[0xCF]:02X} = file {src:06X}")
    if rows == 0:  # every block the stage can use, 16 per row: the graphics-text survey
        im = Image.new("RGB", (1024, 1024))
        for i in range(256):
            im.paste(draw_block(ram[0x8000 + i * 128:0x8080 + i * 128], vram, cols), (i % 16 * 64, i // 16 * 64))
        im.save(out)
        return
    cache, im = {}, Image.new("RGB", (4096, rows * 64))
    for i in range(rows * 64):
        bid = int.from_bytes(rom[src + i * 2:src + i * 2 + 2], "little")
        if bid >= 0x100:  # blocks end at $7EFFFF
            continue
        if bid not in cache:
            cache[bid] = draw_block(ram[0x8000 + bid * 128:0x8080 + bid * 128], vram, cols)
        im.paste(cache[bid], (i % 64 * 64, i // 64 * 64))
    im.save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:4]))
