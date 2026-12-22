"""docs/re/speeches.tsv against the original ROM: range covered without gaps, text decodes, pointer sites hold the address."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from bosstext import ROM, SPEECH, decode  # noqa: E402


def rows():
    head, *lines = (ROOT / "docs" / "re" / "speeches.tsv").read_text(encoding="utf-8").splitlines()
    return [dict(zip(head.split("\t"), ln.split("\t"), strict=True)) for ln in lines]


def test_speeches_cover_their_range_and_decode():
    pos = SPEECH[0]
    for r in rows():
        assert int(r["id"], 16) == pos and int(r["file"], 16) == pos - 0x8000
        raw = ROM[pos - 0x8000:pos - 0x8000 + int(r["bytes"])]
        assert decode(raw) == r["jp"] and r["jp"].endswith("//") and "<" not in r["jp"]
        pos += len(raw)
    assert pos == SPEECH[1]


def test_speech_pointer_sites():
    sites = [(s, r["id"]) for r in rows() for s in r["pointer_sites"].split() if s != "-"]
    for site, text in sites:
        bank, addr = (int(x, 16) for x in site.split(":"))
        at = bank * 0x8000 + (addr & 0x7FFF)
        assert int.from_bytes(ROM[at:at + 2], "little") == int(text, 16), site
    assert len(sites) == 18
