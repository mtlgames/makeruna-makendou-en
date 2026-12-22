# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started (phases 0 to 7 passed). Last build: all English, text and graphics; every scene of `tools/debug/scenes.tsv` reached from a cold boot (2026-12-23).
- **Done:** recon (`docs/re/`), debug tool (`tools/debug/warp.lua`, 103 scenes), identity build (`tools/romparts.py`), English text engine (`asm/text.asm`, notes in `docs/re/text.md`), marker build and width gate.
- **Phase 6, translation:** all 45 strings (26 dialogue, 19 speeches) in English, read by an independent reviewer in 2 to 3 rounds until `ok`; its notes are ticked in `docs/polish.md`. Brief: `docs/reviewer-brief.md`. After a text edit: `batches.py chapters`, `qa_gate.py init`, review the changed chapter again.
- **Phase 6, graphics:** all 17 rows redrawn (table "English redraws" in `docs/re/graphics.md`): drawn by `tools/draw_gfx.py` into `gfx/*.txt`, put in by the build (`tools/gfx.py`), already seen in the game. Round titles got 28 columns (hooks in `asm/text.asm`).
- **Phase 7:** `tools/check.py` now runs `romdiff.check` over the allowed ranges and the pointer test on the real build as well as the marker build (`tests/test_english.py`). D13 done: staff roll moved to `$00:FC80` with its three headings corrected (`docs/re/text.md`), seen in both its modes (scrolling, page by page) next to the original.
- **Next, phase 8:** QA tour with sheets and verdicts (`qa_gate.py`), stress saves, `inkbox.py`, `textcover.py`; its check in `status.json` still has the template's `$SKILL` path: write it with `tools/skill.py` (cmd.exe). The staff roll's mode follows `$0DD0` (odd = page by page), so a tour shows one mode only.
  Scenes with redraws: `title`, `timetable1` (logo dimmed), `card1`-`card7`, `ippon1`, `bus`, `sign_*`, `boss7_beaten` (BOSS). Shots after a run: `work/states/*.png`, string pages in `work/states/_run/viewer` and `speeches`. The viewers skip the two unused strings, so shots named `C019` and `CC93` there are old.
- **After code moves:** `warp.lua` hooks code addresses (`$1E:DEEB` = `DrawLetter` among them); if one moves, its scene fails in the States run. Bank `$1E` has about 320 bytes left after the round titles.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user** (`docs/decisions.md`, all can change before release): D9, names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob); D11, the round titles are English puns.
