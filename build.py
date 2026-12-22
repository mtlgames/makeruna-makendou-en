"""Build build/makendou_en.sfc: take the checked dump apart (tools/romparts.py), put the text of script/ in, write it back. A string without English keeps its Japanese."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
from check_rom import check  # noqa: E402
from extract import texts  # noqa: E402
from romparts import repack, unpack  # noqa: E402

SRC = ROOT / "rom" / "Makeruna! Makendou (Japan).sfc"
OUT = ROOT / "build" / "makendou_en.sfc"

if __name__ == "__main__":
    check()
    rom = SRC.read_bytes()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(repack(rom, unpack(rom) | texts()))
    print(f"built {OUT.relative_to(ROOT)}")
