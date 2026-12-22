"""Build build/makendou_en.sfc: take the checked dump apart (tools/romparts.py), put the text of script/ and the pictures of gfx/ in, write it back, add the English text engine (asm/text.asm). A string without English keeps its Japanese."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
import fonts  # noqa: E402
import gfx  # noqa: E402
from bps import snes_checksum  # noqa: E402
from check_rom import check  # noqa: E402
from extract import texts  # noqa: E402
from romparts import repack, unpack  # noqa: E402

SRC = ROOT / "rom" / "Makeruna! Makendou (Japan).sfc"
OUT = ROOT / "build" / "makendou_en.sfc"
ASAR = ROOT / "tools" / "asar" / "asar.exe"


def staff_roll(rom):
    """The staff roll ($00:AE53, already English) with its three clipped headings completed (docs/decisions.md D13)."""
    roll = rom[0x2E53:0x3132]
    for heading in (b"EXECUTIVE PRODUCE", b"ASSISTANT PRODUCE", b"SOUND COMPOSE"):
        assert roll.count(heading + b"\xfe") == 1
        roll = roll.replace(heading, heading + b"R")
    return roll


def build(text, out=OUT):
    """Write the ROM with these texts, {block: {id: text}}."""
    out.unlink(missing_ok=True)  # a failed build must not leave the last one
    (ROOT / "build").mkdir(exist_ok=True)
    for name, data in zip(("latin_width", "latin_font"), fonts.dialogue_bins()):
        (ROOT / "build" / f"{name}.bin").write_bytes(data)
    (ROOT / "build" / "cards.bin").write_bytes(gfx.cards())
    rom, work = SRC.read_bytes(), out.with_suffix(".tmp")
    (ROOT / "build" / "staff.bin").write_bytes(staff_roll(rom))
    work.write_bytes(repack(rom, gfx.redraw(unpack(rom)) | text))
    subprocess.run([ASAR, "--fix-checksum=off", ROOT / "asm" / "text.asm", work], check=True)
    out.write_bytes(snes_checksum(work.read_bytes())[0])
    work.unlink()


if __name__ == "__main__":
    check()
    build(texts())
    print(f"built {OUT.relative_to(ROOT)}")
