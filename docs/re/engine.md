# Engine

LoROM, 1 MiB, SlowROM, no SRAM. Code in `$00`, `$01` (tables), `$1E`, `$1F`. NMI `$00:815C`, reset `$00:8023`. Graphics are raw planar tiles, nothing is compressed.

## Tasks - verified by disassembly

Cooperative scheduler: `$00:8508` starts a task (`$2A` = bank, A = stack, X = address, Y = slot), `$00:84EB` sleeps A frames (0 = end the task). A slot's word (`$0008`, `$000C`, `$0010`, `$0014`, `$0018`) is 0 once its task has ended.

## Game flow (`$1F:80F2`) - verified in the emulator with `tools/debug/warp.lua`

| WRAM | Meaning |
|---|---|
| `$0CD8` | level (0 easy, 1 normal, 2 hard, 3 maniac: order from the menu strings, not each tested) |
| `$0CDC` | start round, copied to `$0CE4` at `$1F:810A`. The game's hidden options screen SPECIAL PRESENTS (`$1E:AAC5`: stock, round, credit) sets it: on the main menu press X Y A B X Y A B Start (`$01:81E4`, read by `$1E:AA8B`); scene `secret` |
| `$0CE4` | round, 0-6 |
| `$0CE2` / `$0CDA` | knockdowns left / full (guess; read 2 / 2 while the HEALTH gauge moved, so not the gauge). Pinned, no life is lost |
| `$0CE6` | lives left |
| `$1317` | clock, BCD `HHMM`; start values per round at `$01:81C8`; `$1500` or later = game over |
| `$131D` | attract demo running |
| `$1323` + 2 * round | clear time of each round |
| `$148A` | how the round ended: above 0 = cleared, 0 = died |
| `$1333`, `$1339` | scroll X, Y |
| `$0500` | player object: `+$06`/`+$09`/`+$0C` positions, `+$02` animation |

- The round loop polls slot `$0010` at `$1F:823E`. Clearing the slot with `$148A` set ends the round as a win, a death or a game over: this is how `warp.lua` reaches everything after a round.
- After a round: judge call (`一本！`), bus, ROUND CLEAR, dialogue (`$1F:A355`), time table (`$1F:A3A0`), next round.
- After round 7 (`$1F:A071`): the clock picks the ending. Below 8:45 good (`BDA9`); 8:45 to 9:00 just in time (`BE13` odd / `BE51` even); later, or with `$131B` set (clock ran past midnight, `$1F:8578`), one of four bad ones by `clock & 3`. Then the time table, cast roll, staff roll. On levels above 0 with a clock of 9:00 or less, Doro's extra line (`BFA3`) follows (scene `after7`).

## Maps, spawns and bosses - verified with `tools/debug/warp.lua`

- An object's words: `+$06` Y (negative = down), `+$09` X, `+$0C` depth (8), `+$2A` type (handlers `$07:8FA7`), `+$2C` a boss's health, `+$3A` its state bits. The player is `$0500`, the boss slot `$0580`.- Camera: target `$1335`/`$133B`, limits `$1345`-`$133F` (X) and `$1347`-`$1341` (Y), moved by each round's own code as the player advances.
- Spawn list at `$13EC` (bank `$07`), one per round, 16-byte rows; `tools/spawns.py` prints them. A row wakes when it comes in from a screen edge (within `$20` pixels), so a warp must start away from a boss and walk to it.
- Each boss starts with `$1F:E3D6`, then a speech (`text.md`). Round 5's boss is on the train after a cutscene (`$1271` = `$FFFF`, set at `$1E:C297` when the player passes X `$DD0`-`$DFD` on the station platform). Round 7 fights the six earlier bosses again, then the last one, whose second form starts from `+$3A` bit 0.
- A task and a `PEA`/`RTS` return start one byte after the address in the code: hook `address + 1`.

## Debug tool

- `tools/debug/warp.lua` + `scenes.tsv`: 103 scenes from a cold boot (title, attract mode, every menu, every opening box, round, sign, boss and speech, after-round screen, ending, roll). Everything hangs on code addresses, so longer text doesn't break it; when phase 5 or 7 moves code, update the addresses at the top of each block.
- Scenes `viewer` (26 dialogue strings, one shot per page) and `speeches` (19 boss speeches, one shot each) show any string id in the game's own box: `--var "VIEW='B34D C019'"` picks some. After the text moves, `STRINGS` / `SPEECHES` name TSVs with an `addr` column.
- The cartridge has no SRAM, so there are no saves to edit or test (`--sav-cases` does not apply).
