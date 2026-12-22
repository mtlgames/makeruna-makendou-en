# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool (phases 0 and 1 passed). Last build: copy of the dump (2026-12-22).
- **Done:** Phase 1 recon, all in `docs/re/` and checked by `tests/test_recon.py`: 26 dialogue strings (3.9 KB, the whole Japanese script), font, control codes, 27 pointer sites, renderer, boxes, free-space candidates, game flow and WRAM map, 17 rows of Japanese graphics (logo, 7 round titles, 一本！, HUD labels, signs). Menus, staff roll and cast roll are already English/romaji. No earlier fan patch found.
- **Next:** Phase 2: turn `tools/debug/survey.lua` (already starts any round and forces round clear, game over and each ending from a cold boot) into `tools/debug/warp.lua` + `scenes.tsv` for `scene_states.py regen`, and add a string viewer: hook the task start at `$1E:8D8B` or write `$0D9E`, so any string id shows in the 5-line or 3-line box. Scenes still unseen: the rest of the opening, boss fights, Doro's extra line after round 7 (`BFA3`), staff roll, config sub-screens.
- **Ideas for phase 5:** the script is tiny, so a VWF or an 8 px font on the `$1E:8F50` renderer with 1-byte codes fits in bank `$00` (`$00:E4B8` free-space candidate, 6.9 KB) without growing the ROM.
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** D9 in `docs/decisions.md`, can be changed any time before release: names and title follow the Japanese game (Mai, Doro, "Makeruna! Makendo"), not the rewritten US version *Kendo Rage* (Jo, Bob).
