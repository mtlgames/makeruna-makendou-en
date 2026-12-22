"""Find 65816 code that touches a WRAM address or calls a routine: xref.py ADDR [ADDR..] (hex; 4 digits = abs, 6 = long).

Opcode-byte scan of the code banks only ($00, $01, $1E, $1F), no flow analysis: expect a few false hits in data."""
import sys
from pathlib import Path

ROM = Path(__file__).resolve().parents[1] / "rom" / "Makeruna! Makendou (Japan).sfc"
ABS = {0xAD: "LDA", 0xAE: "LDX", 0xAC: "LDY", 0x8D: "STA", 0x8E: "STX", 0x8C: "STY", 0x9C: "STZ", 0xEE: "INC", 0xCE: "DEC",
       0xCD: "CMP", 0xEC: "CPX", 0xCC: "CPY", 0x6D: "ADC", 0xED: "SBC", 0x0D: "ORA", 0x2D: "AND", 0x2C: "BIT", 0x0E: "ASL",
       0xBD: "LDA,x", 0xB9: "LDA,y", 0x9D: "STA,x", 0x99: "STA,y", 0x20: "JSR", 0x4C: "JMP", 0xFC: "JSR(,x)", 0x7C: "JMP(,x)",
       0x0C: "TSB", 0x1C: "TRB", 0xA9: "LDA#", 0xA2: "LDX#", 0xA0: "LDY#"}
LONG = {0x22: "JSL", 0x5C: "JML", 0xAF: "LDA.l", 0xBF: "LDA.l,x", 0x8F: "STA.l", 0x9F: "STA.l,x"}


def xref(rom, addr, digits):
    n = 3 if digits > 4 else 2
    ops, key = (LONG, addr.to_bytes(3, "little")) if n == 3 else (ABS, addr.to_bytes(2, "little"))
    for bank in (0x00, 0x01, 0x1E, 0x1F):
        base = bank * 0x8000
        pos = rom.find(key, base + 1)
        while 0 <= pos < base + 0x8000:
            if rom[pos - 1] in ops:
                yield "%02X:%04X" % (bank, (pos - 1) & 0x7FFF | 0x8000), ops[rom[pos - 1]]
            pos = rom.find(key, pos + 1)


if __name__ == "__main__":
    data = ROM.read_bytes()
    assert ("1F:A54C", "LDA#") in list(xref(data, 0xB34D, 4))  # self-check: known text pointer
    for arg in sys.argv[1:]:
        print(arg, " ".join(f"{a}[{o}]" for a, o in xref(data, int(arg, 16), len(arg))))
