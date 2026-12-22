# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started (phases 0 to 4 passed). Last build: byte-identical to the dump (2026-12-23).
- **Done:** Phase 1 recon (`docs/re/`): 26 dialogue strings, font, control codes, pointers, renderer, free space, 17 rows of Japanese graphics. Phase 2 debug tool: `tools/debug/warp.lua` + `scenes.tsv` reach 103 scenes from a cold boot, and scenes `viewer` and `speeches` page every string through the game's own box. Full regen 2026-12-23: 103/103 OK, shots looked over. Command: States line in `AGENTS.md` (about 13 minutes when other projects share the emulator slots).
- **Two text systems:** besides the dialogue, bosses and Mai speak in 8x8 kana speech bubbles: 19 strings, 1,250 bytes at `$00:C986`-`CE67` (`docs/re/text.md` "Boss speeches"). They go through phases 5 to 8 like the dialogue: marker build, a row in the width gate, translation, coverage.
- **Phase 3:** `tools/romparts.py`: `unpack` takes out both text blocks and the 17 graphics rows, `repack` writes them back with recomputed pointers and header checksum; text past its block is refused.
- **Phase 4:** `script/dialogue.json` (26) and `script/speeches.json` (19) hold `jp` beside an empty `en`; `build.py` inserts `en`, or `jp` where it is empty. `tests/test_script.py`: byte-exact roundtrip, both blocks covered without gaps, no text outside them. `tools/batches.py` reads this format (`{code}` tokens, `{nl}` free).
- **Not taken apart yet:** the layout tables behind the graphics (round-title rows `$00:C135` and tile offsets `$01:81D6`, logo map `$07:E1CD`) and the ASCII menus and rolls (already English, not in `script/`). Add them to `romparts.py` when a redraw or a spelling fix needs them.
- **Next:** Phase 5: decide font and boxes for both systems, add the English tables, marker build, measure each box and set `max` in `script/`, `boxes.py` as the width gate. `repack` encodes with the Japanese tables: dialogue has no Latin letters yet, speeches already have the capitals.
- **Ideas for phase 5:** the dialogue is tiny, so a VWF or an 8 px font on the `$1E:8F50` renderer with 1-byte codes fits in bank `$00` (`$00:E4B8` free-space candidate, 6.9 KB) without growing the ROM. Speech bubbles hold 7 lines of 10 characters (8x8 cells, capitals already in the font): English needs a wider bubble, more pages or a narrow font. The `{nl}` run that ends a dialogue string scrolls the box empty: English must keep it, and `batches.py` doesn't check that yet.
- **After phase 6:** `tools/check.py` runs `batches.py check`, which accepts untranslated strings; change it to `lint` once all are translated.
- **After code moves (phases 5 and 7):** `warp.lua` hooks code addresses; if one moves, its scene fails in the States run. Give the viewers the new text addresses with `STRINGS` / `SPEECHES`.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** D9 in `docs/decisions.md`, can be changed any time before release: names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob).
