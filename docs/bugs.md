# Bugs from playtests

One checklist line per report: ticked with the fix, or with the ruling when it stays.

## Release candidate v1.0 (ROM sha1 72c2d5fe), 2026-12-23

Seven agent playtesters, one a round, real input from the round's start to the next title card (`docs/playtester-brief.md`; `tools/debug/god.lua` keeps lives and health up). Sessions: `work/playtest/r1` to `r7`.

- [x] r3 step 0002 - wording - Mai's bubble closes 20 frames after its last letter ("No time to think!"): the game's own. The original has the same wait (`$1E:B713`); its last line is up for 90 frames, the English one for 105 (measured in both ROMs).
- [x] r4 step 0060 - wording - round 5's title is the only one with a full stop ("I've Been Warring on the Railroad."): stays, the Japanese card (戦路は続くよ。) is the only one with one too.
- [x] r1 step 0023 - wording - opening, "No, wait... yokai intent!?" scrolls away soon after it is typed: the game's own pace, same pause code. From first letter to scroll 52 frames, 40 in the original (measured in both ROMs).
- [x] r1, r4 - cosmetic - gap after apostrophes in the bubbles ("wasn' t"): stays, the bubble font has fixed 8-pixel cells; it reads clearly.
- [x] r2 to r7 - note - no times for the earlier rounds in the time table: only because those sessions start in a later round. With all times filled in, every row draws.
