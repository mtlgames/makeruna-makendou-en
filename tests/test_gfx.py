"""Phase 6: every graphics row has an English picture, and the built ROM shows exactly those pictures."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import gfx  # noqa: E402
from romparts import rows, unpack  # noqa: E402

ROM = (ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes()
CARDS = 7 * 56 * 16  # bytes of the round titles


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    from build import build
    from extract import texts
    out = tmp_path_factory.mktemp("rom") / "en.sfc"
    build(texts(), out)
    return out.read_bytes()


def test_every_row_is_redrawn_in_the_shape_of_the_original():
    parts = unpack(ROM)
    for row in (r["id"] for r in rows("graphics.tsv")):
        new = gfx.english(row)
        if row in gfx.ROUNDS:
            assert len(new) == 16 and {len(line) for line in new} == {224}
            assert max(map(max, new)) == 3
        else:
            old = gfx.original(row, parts)
            assert new != old and [len(line) for line in new] == [len(line) for line in old]
            assert max(map(max, new)) <= max(map(max, old))


def test_the_rom_shows_the_pictures(built):
    parts = unpack(built)
    for row in ["logo", *gfx.LAYOUT]:
        assert gfx.original(row, parts) == gfx.english(row)
    assert gfx.cards() in built and len(gfx.cards()) == CARDS


def test_two_pictures_of_one_tile_are_refused(monkeypatch):
    real = gfx.english

    def spoilt(row):
        pic = real(row)
        if row == "station":
            pic[17][12] ^= 1  # tile 13, on the sign twice
        return pic
    monkeypatch.setattr(gfx, "english", spoilt)
    with pytest.raises(ValueError, match="twice"):
        gfx.redraw(unpack(ROM))
