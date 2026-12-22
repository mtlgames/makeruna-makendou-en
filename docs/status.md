# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: not started (phases 0 to 8 passed). Last build: all English, text and graphics; every scene of `tools/debug/scenes.tsv` reached from a cold boot (2026-12-23).
- **Done:** recon (`docs/re/`), debug tool (`tools/debug/warp.lua`, 103 scenes), identity build (`tools/romparts.py`), English text engine (`asm/text.asm`, notes in `docs/re/text.md`), marker build and width gate.
- **Phase 6, translation:** all 45 strings (26 dialogue, 19 speeches) in English, read by an independent reviewer in 2 to 3 rounds until `ok`; its notes are ticked in `docs/polish.md`. Brief: `docs/reviewer-brief.md`. After a text edit: `batches.py chapters`, `qa_gate.py init`, review the changed chapter again.
- **Phase 6, graphics:** all 17 rows redrawn (table "English redraws" in `docs/re/graphics.md`): drawn by `tools/draw_gfx.py` into `gfx/*.txt`, put in by the build (`tools/gfx.py`), already seen in the game. Round titles got 28 columns (hooks in `asm/text.asm`).
- **Phase 7:** `tools/check.py` now runs `romdiff.check` over the allowed ranges and the pointer test on the real build as well as the marker build (`tests/test_english.py`). D13 done: staff roll moved to `$00:FC80` with its three headings corrected (`docs/re/text.md`), seen in both its modes (scrolling, page by page) next to the original.
- **Phase 8, QA tour:** `tools/tour.py` runs all 103 scenes, every string page and 10 long sequences (attract, opening, round ends, ending, cast, both staff roll modes, two boss fights) into 253 sheets; the original ROM's are in `work/qa/tour_jp`. Reviewed by the review agent beside the original (`docs/visual-qa-brief.md`; changed sheets by two passes each). Found and fixed: "RUNA!" in the logo read as "PUNA!" (letters upright, wider apart); tails touching the next line in the bubbles (capitals cut to 6 rows); attract story lines off centre; two one-word lines; wording of BE51, CA4E, CDDA.
  - Machine checks (`tour.py --check`): the 7 round titles centred within 2 px; all 43 strings that have a pointer shown by a scene of their own, the string viewers not counted.
  - Freeze check (`freeze.py work/states --route-str "8 right;30 -;8 a;90 -"`, run on the build before the last three bubble texts): 97 of 110 states react; the other 13 are test screens and fades. 12 of them do the same on the original; the 13th, `open10`, goes on to round 1 with a longer hold.
  - Stress saves don't apply: no saves, names, items or lists; the game's only numbers (clock, lives, points) use the original's font and code.
  - Not covered: rounds played from start to end with real input (phase 9's playtest), real hardware.
- **Next, phase 9:** `tools/release.py` is still the skill's template to fill in (`status.json` too: write its check with a real version); playtest brief and agent playtests of every round; README with the base ROM's hashes; screenshots for the project page. After any change to text, code or graphics: `tour.py`, `qa_gate.py init .. --build`, `todo`, `vqa.py`; sheets with unchanged pixels keep their verdict.
  Shots after a run: `work/states/*.png`, string pages in `work/states/_run/viewer` and `speeches`.
- **After code moves:** `warp.lua` hooks code addresses (`$1E:DEEB` = `DrawLetter` among them); if one moves, its scene fails in the States run. Bank `$1E` has about 320 bytes left after the round titles.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user** (`docs/decisions.md`, all can change before release): D9, names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob); D11, the round titles are English puns.
