"""Phase 4: script/ holds every Japanese string byte-exactly, covers both text blocks, and is what the build inserts."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from bosstext import SAY, calls  # noqa: E402
from extract import dump, load, texts  # noqa: E402
from romparts import BLOCKS, repack, unpack  # noqa: E402
from tbl import Table  # noqa: E402

ROM = (ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()


@pytest.mark.parametrize("name", BLOCKS)
def test_japanese_roundtrips_and_covers_the_block(name):
    pos, hi, tbl, _ = BLOCKS[name]
    table = Table.load(ROOT / "tbl" / tbl)
    for e in load(name):
        assert int(e["id"], 16) == pos | 0x8000
        text, used = table.decode(ROM, pos)
        assert text == e["jp"] and "[" not in text and not re.search("[゛゜]", text)
        assert table.encode(text) == ROM[pos:pos + used]
        pos += used
    assert pos == hi


def test_untranslated_script_builds_the_original():
    jp = {name: {e["id"]: e["jp"] for e in load(name)} for name in BLOCKS}
    assert repack(ROM, unpack(ROM) | jp) == ROM


def test_no_text_outside_the_script():
    # Every dialogue string opens with {color:xx00}{speed:xx00}: look for that at every byte of the ROM.
    openers = {f"{m.start() | 0x8000:04X}" for m in re.finditer(rb"(?=\xfb\xff.\x00\xfd\xff.\x00)", ROM, re.S)}
    assert openers == {e["id"] for e in load("dialogue")}
    # Every call of the speech printer loads a string of the script; the one string no call loads is unused.
    said = {f"{text:04X}" for _, routine, text, _ in calls() if routine == SAY}
    assert said == {e["id"] for e in load("speeches") if e["ptr"] != "-"}


def test_dump_keeps_english_and_the_build_text_prefers_it(tmp_path):
    assert len(dump(ROM, tmp_path)) == len(BLOCKS)
    entries = load("speeches", tmp_path)
    entries[0]["en"] = "Halt!{end}"
    (tmp_path / "speeches.json").write_text(json.dumps(entries), encoding="utf-8")
    assert dump(ROM, tmp_path) == []
    built = texts(tmp_path)["speeches"]
    assert built[entries[0]["id"]] == "Halt!{end}" and built[entries[1]["id"]] == entries[1]["jp"]
    for e in entries:  # the speeches build in one language only
        e["en"] = "Halt!{end}"
    (tmp_path / "speeches.json").write_text(json.dumps(entries), encoding="utf-8")
    lo = BLOCKS["speeches"][0]
    assert repack(ROM, unpack(ROM) | texts(tmp_path))[lo:lo + 7] == bytes(ord(c) + 0x50 for c in "Halt!") + b"\xff\xff"
