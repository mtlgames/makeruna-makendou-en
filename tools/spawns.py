"""Print each round's enemy spawn list ($13EC: 16-byte rows, X = 0 ends it) and the enemy handler table ($07:8FA7).

Row words: X, Y, flags, slot/type, sprite, ?, ?, ?. Used to find where each boss starts (docs/re/engine.md)."""
from pathlib import Path

ROM = (Path(__file__).resolve().parents[1] / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()
LISTS = 0x9B23, 0x9F75, 0xA497, 0xA839, 0xAB2B, 0xB12D, 0xB65F  # operands of the seven STA $13EC in $1E


def word(addr):  # bank $07
    return int.from_bytes(ROM[0x30000 + addr:0x30002 + addr], "little")


def rows(addr):
    while word(addr):
        yield [word(addr + i) for i in range(0, 16, 2)]
        addr += 16


if __name__ == "__main__":
    print("handlers", " ".join(f"{i:02X}:{word(0x8FA7 + i * 2):04X}" for i in range(48)))
    for n, start in enumerate(LISTS, 1):
        print(f"round {n} (07:{start:04X})")
        for i, row in enumerate(rows(start)):
            print(f"  {i:2}", " ".join(f"{v:04X}" for v in row))
