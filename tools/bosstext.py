"""The second text system: tile-number strings (BG3 page) printed by $1EB709 (boss speech) and by the menu printers.

  python -X utf8 tools/bosstext.py           list the 18 boss speeches (id, bytes, pointer sites, text)
  python -X utf8 tools/bosstext.py --calls   list every printer call in the code with the string it prints
Codes: docs/re/text.md. `/` = FF (next line); a second FF ends a speech."""
import sys
from pathlib import Path

ROM = (Path(__file__).resolve().parents[1] / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()
KANA = ("\u3000アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワンヲ\u3000"
        "\u3000あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわんを\u3000"
        "っゃゅょッャュョ゜゛。、「」・！")
CHARS = {0x70 + i: c for i, c in enumerate(KANA)} | {i: chr(i) for i in range(0x20, 0x60)}
SPEECH = 0xC986, 0xCE68  # bank $00: 18 speeches back to back
SAY = 0x1EB709
PRINTERS = {0x1E8000: 0xA2, 0x008A14: 0xA0, 0x008A41: 0xA0, SAY: 0xA0}  # routine -> opcode loading the string


def decode(data):
    return "".join("/" if b == 0xFF else CHARS.get(b, f"<{b:02X}>") for b in data)


def calls():
    """(call address, routine, string address or None), from the immediate load closest before each call."""
    for bank in (0x00, 0x01, 0x1E, 0x1F):
        code = ROM[bank * 0x8000:(bank + 1) * 0x8000]
        for routine, op in PRINTERS.items():
            long, near = bytes([0x22]) + routine.to_bytes(3, "little"), bytes([0x20]) + (routine & 0xFFFF).to_bytes(2, "little")
            for pat in (long, near) if bank == routine >> 16 else (long,):
                i = -1
                while (i := code.find(pat, i + 1)) >= 0:
                    k = code.rfind(bytes([op]), max(0, i - 12), i - 2)
                    yield bank << 16 | 0x8000 + i, routine, (code[k + 1] | code[k + 2] << 8) if k >= 0 else None, k


def speeches():
    """(address, raw bytes) of each boss speech."""
    pos = SPEECH[0]
    while pos < SPEECH[1]:
        end = ROM.index(b"\xff\xff", pos - 0x8000) + 2
        yield pos, ROM[pos - 0x8000:end]
        pos = end + 0x8000


if __name__ == "__main__":
    found = list(calls())
    if "--calls" in sys.argv:
        for at, routine, text, _ in sorted(found, key=lambda c: (c[2] or 0, c[0])):
            shown = decode(ROM[text - 0x8000:ROM.index(b"\xff", text - 0x8000)]) if text and text >= 0x8000 else "?"
            print(f"{at:06X} {routine:06X} {text or 0:04X} {shown[:60]}")
    else:
        for pos, raw in speeches():
            sites = [f"{at >> 16:02X}:{0x8000 + k + 1:04X}" for at, routine, text, k in found if routine == SAY and text == pos]
            print(f"{pos:04X}", len(raw), " ".join(sites) or "-", decode(raw), sep="\t")
