"""Build build/makendou_en.sfc: take the checked dump apart (tools/romparts.py) and put it back. No edits yet, so the output is the dump."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
from check_rom import check  # noqa: E402
from romparts import repack, unpack  # noqa: E402

SRC = ROOT / "rom" / "Makeruna! Makendou (Japan).sfc"
OUT = ROOT / "build" / "makendou_en.sfc"

if __name__ == "__main__":
    check()
    rom = SRC.read_bytes()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(repack(rom, unpack(rom)))
    print(f"built {OUT.relative_to(ROOT)}")
