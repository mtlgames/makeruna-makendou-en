# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the template's `.gitignore` ignores `tools/emu-config/` although setup says to commit it; add `!tools/emu-config/`.
- pipeline.md: when font codes run in order of first use in the script, that order settles look-alike glyphs (人/入, リ/り): place each unsure cell between its neighbours' first uses.
- platform-snes.md: a game with 8x8-tile map blocks shows all its sign graphics at once if you render the block sheet from one WRAM + VRAM dump per stage (here `tools/stagemap.py`), with no stage playthrough.
- emulator-qa.md: `emu.py` waits silently when all 8 machine-wide emulator slots are taken by other sessions; a `timeout` around it then kills a run that never started. Check the log for "waiting for a free emulator slot".
- pipeline.md: recon called 26 dialogue strings "all the text" while bosses speak in bubbles through a second printer in the 8x8 HUD font. A kana font with "no user found" is a text system not found yet: list every caller of every print routine with the string it loads (here `tools/bosstext.py --calls`), and see every boss before closing recon.
- platform-snes.md: a cooperative scheduler (or `PEA`+`RTS`) that starts code with RTL/RTS runs from address + 1; an exec hook on the address in the source never fires.
- platform-snes.md: enemies listed by map position often wake only at a screen edge, so a warp that starts on top of a boss gets an empty room: start one screen away and hold the direction.
- emulator-qa.md: `emu.setState({["cpu.y"]=..})` in the `done` callback of `L.load_state` works, so one saved state at a print routine's entry pages every string through the real box.
- setup.md: `setup_repo.py`'s `tools/skill.py` only prints the path; `status.json` checks run in cmd.exe (no `$(...)`), so add the "run a skill script" branch by hand.
- pipeline.md: the Write tool strips a full-width space at a line end, so a table line `A0=<U+3000>` arrives empty. `tbl.py` only had `\s` for the ASCII space; this repo's copy adds `\S` for U+3000 (worth taking into the skill's `scripts/tbl.py`).
- pipeline.md: a font with ゛/゜ in their own cell needs no code: two-byte table keys (`A6D9=が`) make `tbl.py` read kana + mark as one character and still roundtrip, so glossary terms match.
- setup.md: a `tools/check.py` that runs `batches.py lint` as soon as `script/` exists blocks every commit from phase 4 until the last string is translated; run `batches.py check` until phase 6 passes.
- pipeline.md: a run of FF bytes that looks free can start with the end of a table: log reads of the candidate range over every scene (`warp.lua` `TRAP`) on the original ROM, with a known-used range in the same run as proof that the hook fires. Here a 512-byte wave table ended in three FFs.
- pipeline.md: a string viewer that takes addresses from the ROM's own pointers instead of the extraction list works on every build, moved text included.
- emulator-qa.md: a speech box the game closes at once is gone in the state's final shot; take a shot at the "text complete" hook too.
- graphics.md: keep redraws as text, one hex digit a pixel per file: the build needs no PNG reader, diffs are readable, and a test can compare the ROM's picture with the file. The drawing script (Pillow, fonts) runs only when the art changes.
- graphics.md: sprite art lies in 16x16 blocks, so a picture's tiles are not next to each other in the ROM: match each 8x8 cell of a shot against the whole sprite bank (colour 0 = don't care) before writing down a range; the recon range missed 2 of 8 tiles.
- graphics.md: vertical signs 16 px wide: three short words stacked ("NO / WAY / OUT") in 3 px capitals read better than one word turned or stacked letter by letter.
- setup.md: on a script of 45 strings a translator batch is overhead; one session translates, and one review brief that covers both the line review and the story pass is enough.
- graphics.md: outlined letters need more space between them than inside them: with 1 px of outline between letters and 2 px of counter, reviewers read "RUNA!" as "PUNA!". Leave one background pixel between the outlines.
- platform-snes.md: an 8x8 font with 7-row capitals on 8-pixel lines makes tails touch the next line; cut the capitals to 6 rows (drop the first of two equal rows, a dozen letters by hand).
- emulator-qa.md: a warp hook that forces a win keeps winning after its scene is reached (`HOLD`): switch it off there, or the next round's title and win call overlap and reviewers report it.
- emulator-qa.md: `inkbox.py --ink` also counts scenery in the text's exact colour (a bus-stop sign); keep the rect clear of it.
- pipeline.md: `boxes.py` counts a header line in TEXT.tsv as a string: start it with `#`.
- pipeline.md: `assets/release.py` runs its gates one after another; tests, smoke, jp_left, textcover and qa_gate don't depend on each other, so running them at once cut 2m26s to 1m04s (59 s of it waiting for an emulator slot). Keep steps that write the same file apart.
- emulator-qa.md: a playtest cheat that pins "HP" can pin the wrong value (here a knockdown count): watch the gauge in the first playtest shots.
- emulator-qa.md: parallel playtesters share the session's scratchpad: tell each to keep its probe scripts in its own session dir (one overwrote another's `probe.lua`).
- emulator-qa.md: playtesters report short text holds as bugs; log the frames of last glyph and scroll in both ROMs before ruling (exec hooks on the box code, one run each).
