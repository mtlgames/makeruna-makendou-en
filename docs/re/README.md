# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| `text.md`, `strings.tsv`, `speeches.tsv` | encoding, control codes, renderers, boxes, all 26 dialogue strings and 19 boss speeches with pointers, ASCII text, the English engine's hooks, free space | verified; two free ranges are candidates |
| `engine.md` | tasks, game flow, WRAM map, endings | verified, guesses marked |
| `graphics.md`, `graphics.tsv` | graphics formats, all 17 rows of Japanese drawn as graphics | verified |

`tests/test_recon.py` checks the TSVs against the ROM. Tools: `tools/romparts.py` (text and graphics out of the ROM and back in, driven by the TSVs), `tools/xref.py` (who touches an address), `tools/da65.py` (compact disassembly), `tools/gfxlists.py`, `tools/stagemap.py`, `tools/roundtitles.py`, `tools/bosstext.py` (boss speeches, every printer call), `tools/spawns.py` (enemy and boss positions), `tools/debug/warp.lua` (any scene; `survey.lua` is only for the map dumps of `stage_dump.lua`).
