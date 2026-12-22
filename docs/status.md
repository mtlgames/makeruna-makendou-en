# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build (phases 0 to 2 passed). Last build: copy of the dump (2026-12-22).
- **Done:** Phase 1 recon (`docs/re/`): 26 dialogue strings, font, control codes, pointers, renderer, free space, 17 rows of Japanese graphics. Phase 2 debug tool: `tools/debug/warp.lua` + `scenes.tsv` reach 103 scenes from a cold boot, and scenes `viewer` and `speeches` page every string through the game's own box. Full regen 2026-12-23: 103/103 OK, shots looked over. Command: States line in `AGENTS.md` (about 13 minutes when other projects share the emulator slots).
- **Correction to phase 1:** the script is bigger than recon said. Bosses and Mai also speak in 8x8 kana speech bubbles: 19 strings, 1,250 bytes at `$00:C986`-`CE67` (`docs/re/speeches.tsv`, `docs/re/text.md` "Boss speeches", `tests/test_speeches.py`). They must go through phases 4 to 8 like the dialogue: extraction, marker build, a row in the width gate, translation, coverage.
- **Next:** Phase 3: identity build as a test (`build.py` rebuilds the ROM from its parts byte for byte). Then phase 4 for both text systems.
- **Ideas for phase 5:** the dialogue is tiny, so a VWF or an 8 px font on the `$1E:8F50` renderer with 1-byte codes fits in bank `$00` (`$00:E4B8` free-space candidate, 6.9 KB) without growing the ROM. Speech bubbles hold 7 lines of 10 characters (8x8 cells, capitals already in the font): English needs a wider bubble, more pages or a narrow font.
- **After code moves (phases 5 and 7):** `warp.lua` hooks code addresses; if one moves, its scene fails in the States run. Give the viewers the new text addresses with `STRINGS` / `SPEECHES`.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** D9 in `docs/decisions.md`, can be changed any time before release: names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob).
