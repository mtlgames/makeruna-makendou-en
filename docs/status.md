# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: not started (phases 0 to 6 passed). Last build: all English, text and graphics; every scene of `tools/debug/scenes.tsv` reached from a cold boot (2026-12-23).
- **Done:** recon (`docs/re/`), debug tool (`tools/debug/warp.lua`, 103 scenes), identity build (`tools/romparts.py`), English text engine (`asm/text.asm`, notes in `docs/re/text.md`), marker build and width gate.
- **Phase 6, translation:** all 45 strings (26 dialogue, 19 speeches) in English, read by an independent reviewer in 2 to 3 rounds until `ok`; its notes are ticked in `docs/polish.md`. Brief: `docs/reviewer-brief.md`. After a text edit: `batches.py chapters`, `qa_gate.py init`, review the changed chapter again.
- **Phase 6, graphics:** all 17 rows redrawn (table "English redraws" in `docs/re/graphics.md`): drawn by `tools/draw_gfx.py` into `gfx/*.txt`, put in by the build (`tools/gfx.py`), already seen in the game. Round titles got 28 columns (hooks in `asm/text.asm`).
- **Next, phase 7:**
  - `tools/check.py` runs the tests and `batches.py lint`; what is missing for the done-when is a `romdiff.py` step over the allowed ranges (`tests/test_english.py` `test_only_text_font_and_hooks_change` already does this on the marker build: run it on the real build too).
  - D13: correct three headings of the staff roll (ASCII at `$00:AE4A`-`$B134`, `FE` = new line). Each gets one letter longer, so the text moves; its readers must be found first.
- **For phase 8:** scenes with redraws: `title`, `timetable1` (logo dimmed), `card1`-`card7`, `ippon1`, `bus`, `sign_*`, `boss7_beaten` (BOSS). Shots after a run: `work/states/*.png`, string pages in `work/states/_run/viewer` and `speeches`. The viewers skip the two unused strings, so shots named `C019` and `CC93` there are old.
- **After code moves:** `warp.lua` hooks code addresses (`$1E:DEEB` = `DrawLetter` among them); if one moves, its scene fails in the States run. Bank `$1E` has about 320 bytes left after the round titles.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user** (`docs/decisions.md`, all can change before release): D9, names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob); D11, the round titles are English puns.
