"""List every graphics page list the code loads: `LDX #list / JSL $008C63` (docs/re/graphics.md).

A list in bank $00 is [0, page, bank] .. page/bank pairs, high bit in the next page = end; each pair is $0800 bytes at bank:page00.
Prints caller, VRAM word address (last `LDA #/STA $0EC0` before the call) and the file offsets."""
from pathlib import Path

ROM = Path(__file__).resolve().parents[1] / "rom" / "Makeruna! Makendou (Japan).sfc"


def lists(rom):
    for bank in (0x00, 0x1E, 0x1F):
        code = rom[bank * 0x8000:(bank + 1) * 0x8000]
        pos = code.find(b"\x22\x63\x8c\x00")
        while pos >= 0:
            if code[pos - 3] == 0xA2:
                ptr = int.from_bytes(code[pos - 2:pos], "little")
                dest = code.rfind(b"\x8d\xc0\x0e", max(0, pos - 24), pos)
                vram = int.from_bytes(code[dest - 2:dest], "little") if dest > 0 and code[dest - 3] == 0xA9 else None
                pages, x = [], ptr & 0x7FFF
                while True:
                    pages.append(((rom[x + 2] & 0x7F) << 15) + ((rom[x + 1] << 8) & 0x7FFF))
                    x += 2
                    if rom[x + 1] == 0xFF or rom[x + 2] == 0xFF or len(pages) > 32 or rom[x + 1] < 0x80:
                        break
                yield "%02X:%04X" % (bank, pos | 0x8000), ptr, vram, pages
            pos = code.find(b"\x22\x63\x8c\x00", pos + 1)


if __name__ == "__main__":
    for caller, ptr, vram, pages in lists(ROM.read_bytes()):
        print(caller, "list %04X" % ptr, "vram %s" % ("----" if vram is None else "%04X" % vram), " ".join("%05X" % p for p in pages))
