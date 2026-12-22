# Text

Two Japanese text systems: 26 dialogue strings (big font, black box) and 19 boss speeches (8x8 kana, speech bubble; missed in phase 1, found in phase 2).

Both are in `script/` (`tools/extract.py`, test `tests/test_script.py`). There, a speech kana and its ゛/゜ cell are one character (two-byte keys in `jp_speech.tbl`); `speeches.tsv` keeps them apart, one character per cell.

**No other Japanese text - verified 2026-12-23** by a scan of the whole ROM (nothing is compressed): dialogue openers and word runs, runs of 8x8 kana as bytes and as tilemap words, and code operands that point into either block. Left over: graphics noise and the unused test string `$00:AD65`. No operand points into the middle of a string.

## Boss speeches (19 strings, 1,250 bytes) - verified

- **Where:** file `004986`-`004E67` = `$00:C986`-`$00:CE67`, back to back. List with scene and pointers: `speeches.tsv`; codes: `tbl/jp_speech.tbl`; test: `tests/test_speeches.py`.
- **Codes:** one byte = tile of the BG3 page (`$2000` VRAM words, 2bpp, file `040000`): `70`-`9F` katakana, `A0`-`CF` hiragana, `D0`-`DF` small kana, ゛ ゜ as their own cell after the kana, punctuation; `30`-`5A` are the game's ASCII capitals and digits, so English capitals already print. `FF` next line, a second `FF` ends the string. Attribute `$3000` is added to each tile.
- **Printer** `$1E:B709`: Y = string (bank `$00`), X = offset in the tilemap copy `$7F:4000`; 6 frames a character, `$14` a line, 1 while A, B or Start is held (`$1E:B750`).
- **Bubble** `$1E:B67B` (`$2C` = columns - 1, `$2E` = rows - 1, X = offset), cleared by `$1E:B6BF`: 10 columns inside. Speeches run to 7 lines of 10 characters; the two of Mai and the round 4 mid-boss have 6-line bubbles.
- **Pointers:** 18 `LDY #` immediates before each `JSL $1E:B709`. `CC93` has none and is unused.
- **English:** the bubble is 20 columns wide ("English engine" below).
- `python -X utf8 tools/bosstext.py --calls` lists all 134 printer calls; every other string they load is ASCII or HUD tiles.

## Dialogue (26 strings) - verified

- **Where:** file `003151`-`004092` = `$00:B151`-`$00:C092`, 26 strings back to back, no gaps. List with box, scene and pointers: `strings.tsv`. Table: `tbl/jp.tbl`. Test: `tests/test_recon.py` (coverage, byte-exact roundtrip, pointer sites).
- **Codes:** 16-bit little-endian. High byte not `FF`: font cell number (`0000`-`00FF`), numbered in order of first use in the script. High byte `FF`: control code.
- **Font:** `$08:A000` (file `042000`), 256 cells, 1bpp, 16x16 in the sheet but 12 px wide. Cell address: `((code * 16 << 1) & $FF00) | (code * 16 & $7F)`: 8 cells per `$100` bytes, 8 bytes per 8x8 tile, lower half at `+$80`.
- Glyph quirks: 07D is り (looks like リ), 031 is 入 and 067 人, 07E is 豪, 0C8 an anger mark drawn after ！. Cell FF is `９` in `９時` but also stands where ゲ belongs in `C019` (「つづきは９ームを買っての」= ゲーム).

| Code | Name in `jp.tbl` | Argument | Effect (`$1E:9054`) |
|---|---|---|---|
| `FFFF` | `{end}` | - | task ends |
| `FFFE` | `{nl}` | - | next line; past the last row it scrolls the box up |
| `FFFD n` | `{speed:2}` | word | frames per glyph (`$0DA4`; 4 = angry/fast, 8 = normal) |
| `FFFC n` | `{wait:2}` | word | pause n ticks (`$0DC6`); Start skips |
| `FFFB n` | `{color:2}` | word | bit plane: 0 = plane 0, 1 = plane 1, 2 = both (`$0D96`; every used string sets 2) |
| `FFFA` | `{clear}` | - | clears the box; only in the unused test string |

- **Pointers:** 16-bit, bank `$00` (the reader does `LDA $0000,y` with DB = `$00`). 27 pointers: 19 are `LDA #`/`LDY #` immediates in `$1E`/`$1F`, 8 sit in the table at `$01:8606` (after-round dialogue, by round `$0CE4`). `strings.tsv` names the operand address of each.
- `C019` has no pointer (trial-version sign-off). Test string `$00:AD65` belongs to the task `$1E:8D58`, reached from no caller found.

## Renderer (`$1E:8F50`) - verified by disassembly and ROM-read log

- One glyph per `$0DA4` frames, drawn in two halves (`$8FD1` left cell; `$9299`/`$9332` right cell with a 4 px shift), 12 px advance, into the 2bpp buffer `$7E:4000`; `$8F31` queues the DMA to VRAM (`$0CC8` slot).
- State: `$0D9E` text pointer, `$0D98` glyph offset, `$0D9A` buffer position, `$0D9C` column, `$0DA0` row, `$0DA2` pending wait/newline.
- Box setup before starting task `$1E:8D8B`: `$0DAA` left tile (4), `$0DAC` width in tiles (`$18` = 192 px = 16 glyphs), `$0DAE` top tile, `$0DB0` height in tiles, `$0DBE` tilemap (`$5800`), `$0DC4` tiles (`$4000`).

| Box | Setup | Top, height | Room |
|---|---|---|---|
| `5line` (cutscenes, after rounds) | `$1F:AA94` | `$0F`, `$0A` | 5 lines x 192 px |
| `3line` (endings) | `$1F:AAD7` | `$13`, `$06` | 3 lines x 192 px |
| `crawl` (attract story) | `$1E:A282` | `$0F`, `$0A` | 5 lines x 192 px, scrolls |

Room was measured in the game with the marker build: `docs/boxes.tsv`, shots in `docs/boxes/`.

## English engine (`asm/text.asm`, phase 5) - verified in the emulator

- **Dialogue:** a code `$0120`-`$017E` is an ASCII letter (`4101` = A in the file), drawn proportionally by the hook; `$0000`-`$00FF` still draw the Japanese glyphs, so both languages build side by side. Two letters a step, so English takes as long as Japanese. In an English line `$0D9C` holds the pen in pixels instead of the column. A letter past 192 px starts a new line (mid-word: `batches.py` refuses such lines). Always colour 3, whatever `{color}` says.
- **Speeches:** one byte = ASCII + `$50`, in tiles `$70`-`$CE`, where the kana were. So all speeches are English or none; the build refuses a mix. The bubble grows from 10 to 20 columns to the left (round 2's Mai: both ways) and the tail stays; 4 frames a character instead of 6.
- **Text room:** each block first, then `$00:E4C0`-`$00:FC7F` (`SPARE` in `tools/romparts.py`). Every pointer is rewritten; the two unused strings have none.

| Hook | Replaces | Does |
|---|---|---|
| `$1E:906D` | `LDA $0D9C` | `Latin`: English letters; a Japanese code goes back to `$9070` |
| `$1E:B67B` | `LDA #$30E6` | `BubbleBox`: wider bubble, start moved left |
| `$1E:B6C0` | `LDA #$0000` | `BubbleClear`: clears the wider area |
| `$1E:B70A` | `JSR $B727` | `BubbleLine`: text start moved left |
| `$1E:B735` | `LDA #$0006` | frames a character |
| `$1E:98B9`, `$9987`, `$99BC` | `LDA $AE53,x/y` | read the moved staff roll |

New code, widths and glyphs: `$1E:DEEB` on, 1.9 KB. No game code jumps between the bytes of a hook (each is one instruction).

## ASCII text (already English) - verified on screen

`$1E:8000` queues X = string, Y = VRAM word address, `$009C` = attribute; `$FF` ends, `@` prints as a blank. `$1E:8A41`-style calls draw the tall font.

- Menus, HUD, GAME OVER, TIME UP, ROUND n: `$00:C093`-`C33B`. Staff roll: `$00:AE4A`-`B134` (`FE` newline). Cast roll with romanised enemy names: `$00:C46E`-`C620`. TRY NORMAL MODE: `$00:C45E`.
- PAD TEST screen (`$1E:8275`, from CONFIGURATION): strings at `$00:A9C5`-`AB50`, verified on screen (scene `cfg_pad`). The rest of the leftover Affect test menu (`$00:A886`-`A9C4`) has no caller found (guess).
- Staff roll, verified in the emulator: read only by `$1E:98B9` (`LDA abs,x`), `$1E:9987` and `$1E:99BC` (`LDA abs,y`). `$0DD0` flips on each showing: even = the roll scrolls, odd = page by page. The build moves it to `$00:FC80` (`Staff` in `asm/text.asm`, text from `staff_roll` in `build.py`) with `EXECUTIVE PRODUCER`, `ASSISTANT PRODUCER`, `SOUND COMPOSER` (originally without the R; D13). The old copy stays; `$00:B131` on is other data (`$1E:97CD`).
- `MONITER` is only in the unreachable test menu: left alone.

## Free space

| Range | Bytes | State |
|---|---|---|
| `$00:E4C0`-`$00:FFBF` (file `0064C0`) | 6,912 | verified, holds text, and from `$00:FC80` the staff roll. The FFs at `$E4B8`-`$E4BA` are not free: they end the wave table `$1E:D7A7` copies in rounds 3 and 7, the cast and staff rolls |
| `$1E:DEEB`-`$1E:FFFF` (file `0F5EEB`) | 8,469 | verified, holds `asm/text.asm` with the round-title tiles; about 320 bytes left |
| `$17:C800`-`$17:FFFF` (file `0BC800`) | 14,336 | FF, candidate |
| `$06:90D4`-`$06:9FFF` (file `0310D4`) | 3,884 | FF, candidate |

Verified = no read by the original game in any of the 103 scenes (`warp.lua` with `TRAP='00E4B8-00FFBF ..'`; the same run logged the reads of both fonts). Do that before using a candidate: a table can end in FF bytes. No SRAM. The ROM can also grow to 2 MiB (LoROM, header size byte `$0B`).
