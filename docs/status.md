# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started (phases 0 to 5 passed). Last build: boots, Japanese text on the English engine (2026-12-23).
- **Done:** recon (`docs/re/`), debug tool (`tools/debug/warp.lua`, 103 scenes), identity build (`tools/romparts.py`), text in `script/dialogue.json` (26) and `script/speeches.json` (19).
- **Phase 5, English engine** (`asm/text.asm`, notes in `docs/re/text.md` "English engine"): dialogue in a proportional font, 192 px a line (about 28 letters), any number of lines (the box scrolls). Speech bubbles are 20 characters wide, 7 lines (`bubble7`) or 6 (`bubble6`), one page. Measured boxes: `docs/boxes.tsv`; gate: `tools/widthgate.py`. Fonts: `docs/fonts.md`.
- **Marker build** (`tools/marker.py`): all 103 scenes reached with every line at full width; every box showed its ids, all printable ASCII but `{}[]` draws in both fonts.
- **Next, phase 6:** translate both files (`tools/batches.py split`, `check`, `merge`), then redraw the 17 graphics rows of `docs/re/graphics.tsv`. What the build and `batches.py check` need:
  - Speeches: all 19 in one go. Their letters take the kana's tiles, so the build refuses a mix of languages. No empty lines (`{nl}{nl}` ends a speech).
  - Dialogue: keep every code and the run of `{nl}` at the end (it scrolls the box empty). Lines break only at `{nl}`; `batches.py fit "text" --id ID` measures one.
  - Room: the marker's full-width lines fit, so English with as many lines as the Japanese does too; past that the build stops with "past the spare room".
  - The two unused strings (`C019`, `CC93`) have no pointer; translate them so no Japanese is left in the ROM.
- **Not taken apart yet:** the layout tables behind the graphics (round-title rows `$00:C135` and tile offsets `$01:81D6`, logo map `$07:E1CD`) and the ASCII menus and rolls (already English, not in `script/`). Add them to `romparts.py` when a redraw or a spelling fix needs them.
- **After phase 6:** `tools/check.py` runs `batches.py check`, which accepts untranslated strings; change it to `lint` once all are translated.
- **After code moves (phase 7):** `warp.lua` hooks code addresses (`$1E:DEEB` = `DrawLetter` among them); if one moves, its scene fails in the States run. The viewers read each string's address from the ROM's pointers and skip the two unused strings.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** D9 in `docs/decisions.md`, can be changed any time before release: names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob).
