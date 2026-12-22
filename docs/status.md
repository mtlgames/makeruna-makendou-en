# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon (phase 0 setup passed). Last build: copy of the dump (2026-12-22).
- **Done:** Phase 0: template wired, hooks (`tools/hooks`), rom.sha1, MesenCE qa-3 + asar + flips in `tools/`, selfcheck ok (boots, scripted input, Lua), `build.py` (copy only), `tools/check.py`, boot route, guard canary blocked.
- **Next:** Phase 1 recon: earlier patches/docs (the US release is *Kendo Rage*, 1993: check it for official names), text encoding, pointer tables, control codes, free space, graphics-text survey -> `docs/re/`. First dialogue is ~30 s into `tools/routes/boot.txt`: 16x16 kanji under a picture, `？？「剣野　舞、１６才か。`
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select.
- **Waiting on the user:** nothing.
