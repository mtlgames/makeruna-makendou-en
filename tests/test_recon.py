"""Phase 1: the facts in docs/re/ hold on the original ROM (text coverage, roundtrip, pointer sites, graphics rows)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from tbl import Table  # noqa: E402

ROM = (ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()
JP = Table.load(ROOT / "tbl" / "jp.tbl")
TEXT = 0x3151, 0x4093  # $00:B151-$00:C092


def rows(name):
    lines = (ROOT / "docs" / "re" / name).read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    cells = [ln.split("\t") for ln in lines[1:]]
    assert all(len(c) == len(head) for c in cells)
    return [dict(zip(head, c)) for c in cells]


def test_text_range_fully_covered_and_roundtrips():
    pos = TEXT[0]
    for r in rows("strings.tsv"):
        assert int(r["file"], 16) == pos and int(r["id"], 16) == pos | 0x8000
        text, used = JP.decode(ROM, pos)
        assert (text, used) == (r["jp"], int(r["bytes"]))
        assert "[" not in text and text.endswith("{end}")
        assert JP.encode(text) == ROM[pos:pos + used]
        pos += used
    assert pos == TEXT[1]


def test_every_pointer_site_holds_its_string():
    sites = 0
    for r in rows("strings.tsv"):
        if r["pointer_sites"] == "-":
            assert r["id"] == "C019"  # the one unused string
            continue
        for site in r["pointer_sites"].split():
            bank, addr = (int(x, 16) for x in site.split(":"))
            at = bank * 0x8000 + (addr & 0x7FFF)
            assert int.from_bytes(ROM[at:at + 2], "little") == int(r["id"], 16), site
            sites += 1
    assert sites == 27


def test_table_covers_the_whole_font():
    assert len(JP.dec) == 256 and len(set(JP.dec.values())) == 256


def test_graphics_rows_are_known_and_point_at_tiles():
    table, notes = rows("graphics.tsv"), (ROOT / "docs" / "re" / "graphics.md").read_text(encoding="utf-8")
    ids = {r["id"] for r in table}
    assert len(ids) == len(table) == 17 and {f"round{i}" for i in range(1, 8)} <= ids
    for r in table:
        assert r["id"].startswith("round") or f"| {r['id']} |" in notes
        for span in r["file_ranges"].split():
            lo, hi = (int(x, 16) for x in span.split("-"))
            assert lo < hi <= len(ROM) and (hi - lo) % (int(r["bpp"]) * 8) == 0 and any(ROM[lo:hi])
