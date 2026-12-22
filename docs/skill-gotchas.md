# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the template's `.gitignore` ignores `tools/emu-config/` although setup says to commit it; add `!tools/emu-config/`.
- pipeline.md: when font codes run in order of first use in the script, that order settles look-alike glyphs (人/入, リ/り): place each unsure cell between its neighbours' first uses.
- platform-snes.md: a game with 8x8-tile map blocks shows all its sign graphics at once if you render the block sheet from one WRAM + VRAM dump per stage (here `tools/stagemap.py`), with no stage playthrough.
- emulator-qa.md: `emu.py` waits silently when all 8 machine-wide emulator slots are taken by other sessions; a `timeout` around it then kills a run that never started. Check the log for "waiting for a free emulator slot".
- setup.md: `setup_repo.py`'s `tools/skill.py` only prints the path; `status.json` checks run in cmd.exe (no `$(...)`), so add the "run a skill script" branch by hand.
