# Engine

LoROM, 1 MiB, SlowROM, no SRAM. Code in `$00`, `$01` (tables), `$1E`, `$1F`. NMI `$00:815C`, reset `$00:8023`. Graphics are raw planar tiles, nothing is compressed.

## Tasks - verified by disassembly

Cooperative scheduler: `$00:8508` starts a task (`$2A` = bank, A = stack, X = address, Y = slot), `$00:84EB` sleeps A frames (0 = end the task). A slot's word (`$0008`, `$000C`, `$0010`, `$0014`, `$0018`) is 0 once its task has ended.

## Game flow (`$1F:80F2`) - verified in the emulator with `tools/debug/survey.lua`

| WRAM | Meaning |
|---|---|
| `$0CD8` | level (0 easy, 1 normal, 2 hard, 3 maniac: order from the menu strings, not each tested) |
| `$0CDC` | start round, copied to `$0CE4` at `$1F:810A` (the config screen has a hidden round select at `$1E:ABE2`, L/R: guess) |
| `$0CE4` | round, 0-6 |
| `$0CE2` / `$0CDA` | HP / full HP |
| `$0CE6` | lives left |
| `$1317` | clock, BCD `HHMM`; start values per round at `$01:81C8`; `$1500` or later = game over |
| `$131D` | attract demo running |
| `$1323` + 2 * round | clear time of each round |
| `$148A` | how the round ended: above 0 = cleared, 0 = died |
| `$1333`, `$1339` | scroll X, Y |
| `$0500` | player object: `+$06`/`+$09`/`+$0C` positions, `+$02` animation |

- The round loop polls slot `$0010` at `$1F:823E`. Clearing the slot with `$148A` set ends the round as a win, a death or a game over: this is how `survey.lua` reaches everything after a round.
- After a round: judge call (`一本！`), bus, ROUND CLEAR, dialogue (`$1F:A355`), time table (`$1F:A3A0`), next round.
- After round 7 (`$1F:A071`): the clock picks the ending. Below 8:45 good (`BDA9`); 8:45 to 9:00 just in time (`BE13` odd / `BE51` even); later, or with `$131B` set (clock ran past midnight, `$1F:8578`), one of four bad ones by `clock & 3`. Then the time table, cast roll, staff roll. On levels above 0 with a clock of 9:00 or less, Doro's extra line (`BFA3`) follows (from code, not yet seen).

Useful for phase 2: `STAGE`, `CLOCK`, `CLEAR`, `OVER` in `survey.lua` already reach every round, all endings, game over and both rolls from a cold boot.
