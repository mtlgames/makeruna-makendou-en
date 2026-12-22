"""Render the 7 round-title cards as the game draws them: roundtitles.py OUT.png

$1E:9EEE copies $0280 bytes of 2bpp tiles from $06:F000 + word at $01:81D6[round] to VRAM word $2400 (tiles $80 up), then draws
two rows of tile numbers (FF-ended each) from the pointer at $00:C135[round], at tilemap byte $038C and $03CC."""
import sys
from pathlib import Path

from PIL import Image

ROM = Path(__file__).resolve().parents[1] / "rom" / "Makeruna! Makendou (Japan).sfc"


def word(rom, at):
    return rom[at] | rom[at + 1] << 8


def cards(rom):
    """(tile file offset, [row, row], their file offset) per round."""
    for r in range(7):
        gfx = 0x37000 + word(rom, 0x81D6 + r * 2)
        at = word(rom, 0x4135 + r * 2) & 0x7FFF
        rows, p = [], at
        for _ in range(2):
            end = rom.index(b"\xff", p)
            rows.append(rom[p:end])
            p = end + 1
        yield gfx, rows, at


if __name__ == "__main__":
    rom = ROM.read_bytes()
    im = Image.new("L", (32 * 8, 7 * 24), 60)
    for r, (gfx, rows, at) in enumerate(cards(rom)):
        print(f"round {r + 1}: tiles {gfx:06X}, rows {at:06X}, {len(rows[0])}+{len(rows[1])} cells, last tile {max(rows[1]):02X}")
        for y, row in enumerate(rows):
            for x, t in enumerate(row):
                if t < 0x80:
                    continue
                for py in range(8):
                    a, b = rom[gfx + (t - 0x80) * 16 + py * 2:][:2]
                    for px in range(8):
                        c = a >> 7 - px & 1 | (b >> 7 - px & 1) << 1
                        im.putpixel((x * 8 + px, r * 24 + y * 8 + py), (0, 90, 170, 255)[c])
    im.resize((im.width * 4, im.height * 4), 0).save(sys.argv[1])
