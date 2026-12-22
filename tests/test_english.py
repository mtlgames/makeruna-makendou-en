"""The English engine. A marker build fills every box exactly; in it and in the real build every pointer reaches its string and nothing else changes."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import fonts  # noqa: E402
import romdiff  # noqa: E402
from batches import lines, width_problems  # noqa: E402
from extract import load, texts  # noqa: E402
from marker import TORTURE, build, markers  # noqa: E402
from romparts import BLOCKS, KANA_TILES, LETTERS, SPARE, owned, repack, rows, sites, table, unpack  # noqa: E402

ROM = (ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()
HOOKS = {0xF106D: "AD9C0D", 0xF367B: "A9E630", 0xF36C0: "A90000", 0xF370A: "2027B7", 0xF3735: "A90600",
         0xF1EDB: "A28C03", 0xF1EDE: "A00A00", 0xF1F02: "A03F01", 0xF1F05: "BF00F0", 0xF1F06: "00F006", 0xF1F1D: "A08002",
         0xF1F34: "A28C03", 0xF1F40: "A2CC03", 0xF18B9: "BD53AE", 0xF1987: "B953AE", 0xF19BC: "B953AE"}  # file offset: original
TITLES = [(0x81D6, 0x81E4), (0x4135, 0x417D)]  # tile offsets; layout pointers and the one layout
CODE = (0xF5EEB, 0xF8000)  # free space of asm/text.asm
STAFF = (SPARE[1], 0x7FC0)  # the staff roll of asm/text.asm


@pytest.fixture(scope="module", params=[markers, texts], ids=["marker", "english"])
def made(request, tmp_path_factory):
    """(texts, the ROM built with them)"""
    text, out = request.param(), tmp_path_factory.mktemp("rom") / "out.sfc"
    build(text, out)
    return text, out.read_bytes()


def test_every_pointer_reaches_its_string(made):
    text, built = made
    for name in BLOCKS:
        codes = table(name, english=True)
        for r in rows(BLOCKS[name][3]):
            for site in sites(r):
                at = int.from_bytes(built[site:site + 2], "little") - 0x8000
                assert codes.decode(built, at)[0] == text[name][r["id"]]


def test_only_text_font_and_hooks_change(made):
    built = made[1]
    for at, old in HOOKS.items():
        assert ROM[at:at + 3] == bytes.fromhex(old) != built[at:at + 3]
    for lo, hi in (SPARE, STAFF, CODE):
        assert set(ROM[lo:hi]) == {0xFF}
    allowed = [*owned(), *TITLES, SPARE, STAFF, CODE, (KANA_TILES, KANA_TILES + 95 * 16), *((at, at + 3) for at in HOOKS)]
    assert len(built) == len(ROM) and not romdiff.check(ROM, built, [range(lo, hi) for lo, hi in allowed], [])[0]
    assert built[CODE[0]:CODE[0] + 1] == b"\xbf"  # DrawLetter, where tools/debug/warp.lua expects it


def test_staff_roll_moved_with_its_headings_completed(made):
    built = made[1]
    at = {int.from_bytes(built[site + 1:site + 3], "little") - 0x8000 for site in (0xF18B9, 0xF1987, 0xF19BC)}
    assert at == {STAFF[0]}
    new, old = (r[lo:r.index(b"\xff", lo)].split(b"\xfe") for r, lo in ((built, STAFF[0]), (ROM, 0x2E53)))
    assert [b for a, b in zip(old, new, strict=True) if a != b] == [b"EXECUTIVE PRODUCER", b"ASSISTANT PRODUCER", b"SOUND COMPOSER"]


def test_marker_lines_fill_their_boxes():
    for name, texts in markers().items():
        for e in load(name):
            assert not width_problems(e, texts[e["id"]])
            measure = fonts.width if name == "dialogue" else len
            for line in lines(texts[e["id"]]):
                assert not line.strip() or e["id"] in TORTURE or measure(line) == e["max"], line


def test_all_letters_have_a_code_and_a_glyph():
    text = "".join(map(chr, LETTERS))
    assert table("dialogue").encode(text) == b"".join(bytes([c, 1]) for c in LETTERS)
    assert table("speeches", english=True).encode(text) == bytes(c + 0x50 for c in LETTERS)
    assert all(any(cell) for c, (_, cell) in zip(fonts.ASCII, fonts.dialogue()) if c > 0x20)


def test_width_gate_catches_what_the_box_cannot_show():
    bubble = {"box": "bubble6", "max": 20, "jp": "あ{end}"}
    assert not width_problems(bubble, "x" * 20 + "{nl}y{end}")
    assert width_problems(bubble, "x" * 21 + "{end}")
    assert width_problems(bubble, "x" + "{nl}x" * 6 + "{end}")
    assert width_problems(bubble, "x{nl}{nl}y{end}")
    box = {"box": "5line", "max": 192, "jp": "あ{nl}{nl}{end}"}
    assert not width_problems(box, "x{nl}{nl}{end}")
    assert width_problems(box, "x{nl}{end}") and width_problems(box, "W" * 25 + "{nl}{nl}{end}")


def test_speeches_in_two_languages_are_refused():
    parts = unpack(ROM)
    first = next(iter(parts["speeches"]))
    parts["speeches"][first] = "Halt!{end}"
    with pytest.raises(ValueError, match="one language"):
        repack(ROM, parts)


def test_gate_passes():
    run = subprocess.run([sys.executable, "-X", "utf8", ROOT / "tools" / "widthgate.py"], capture_output=True, encoding="utf-8")
    assert run.returncode == 0, run.stdout
    assert re.search(r"boxes: 0 problems", run.stdout)
