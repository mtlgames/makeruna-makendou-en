"""Phase 3: unpack -> repack with no edits gives the original ROM; an edited string moves the ones after it and their pointers."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from romparts import BLOCKS, owned, repack, rows, sites, unpack  # noqa: E402

ROM = (ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()


def test_identity():
    # The owned bytes are inverted first, so a byte repack forgets to write can't match by accident.
    wiped = bytearray(ROM)
    todo = {at for lo, hi in owned() for at in range(lo, hi)}
    for at in todo:
        wiped[at] ^= 0xFF
    assert len(todo) > 20_000
    assert repack(bytes(wiped), unpack(ROM)) == ROM


@pytest.mark.parametrize("name", BLOCKS)
def test_edited_string_moves_the_rest_and_their_pointers(name):
    lo, hi, _, tsv = BLOCKS[name]
    parts, (first, *rest) = unpack(ROM), rows(tsv)
    parts[name][first["id"]] = "{end}"
    new, pos = repack(ROM, parts), lo + 2
    assert new[lo:pos] == b"\xff\xff"
    for r in rest:
        old, size = int(r["file"], 16), int(r["bytes"])
        assert new[pos:pos + size] == ROM[old:old + size]
        assert all(int.from_bytes(new[at:at + 2], "little") == pos | 0x8000 for at in sites(r))
        pos += size
    assert new[pos:hi] == b"\xff" * (hi - pos)


@pytest.mark.parametrize("name", BLOCKS)
def test_text_past_the_block_is_refused(name):
    parts = unpack(ROM)
    parts[name][rows(BLOCKS[name][3])[0]["id"]] += "{nl}"
    with pytest.raises(ValueError, match="past the block"):
        repack(ROM, parts)
