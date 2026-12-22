# Graphics text

## Formats - verified

- **Page lists:** `LDX #list / JSL $00:8C63` with `$0EC0` = VRAM word address. A list is `[00, page, bank]..`, ended by a next page below `$80` or `FF`; each pair is `$0800` bytes. `tools/gfxlists.py` prints every call and its file offsets.
- **Round maps:** 64 block ids per row (DP `$CF`/`$D1`), block = 8x8 tilemap words at `$7E:8000 + id * 128`, 4bpp tiles at VRAM word `$3000`. `tools/debug/stage_dump.lua` dumps a round, `tools/stagemap.py` draws its map or its whole block sheet.
- **Round tilesets** (file): 1 `0A8000`, 2 `0B0000`, 3 `0B3D00`, 4 `0B8400`, 5 `0C4000`, 6 `0CC100`, 7 `0D8800`.
- **BG3 page** (HUD, menu fonts): 2bpp at file `040000`, VRAM word `$2000`, tile n = `040000 + n * 16`.
- **Rectangles:** `$00:8B32` copies a tilemap rectangle (`$2C` source, `$30` width - 1, `$32` height - 1, X = map offset).

## Rows: Japanese drawn as graphics

`graphics.tsv` has the exact tile ranges. All are uncompressed, so each is edited in place (but the round titles: "English redraws" below).

| Row | Shows | Meaning | Where |
|---|---|---|---|
| logo | 負けるな！魔剣道 | the title | title screen, dimmed behind the time table |
| round1-7 | see below | round titles under ROUND n | 2 s at the start of each round |
| ippon | 一本！ | judge's call, "Ippon!" (full point) | after every boss |
| hud_ki | きあい | fighting spirit (attack charge) | HUD |
| hud_hp | げんき | health | HUD |
| hud_boss | ボス | "Boss" label | boss health bar, drawn by `$1E:B773` once a boss fight starts (tile string `$00:C972`; scene `boss7_beaten`) |
| bus | ヘロリン + small print | ad on the bus (made-up brand) | after rounds that end at a bus stop |
| ikidomari | いきどまり | "Dead End" | round 3, underwater sign |
| station | やまおく / 山奥 / まち | station Yamaoku ("deep in the mountains"), next stop Machi ("town") | round 5 platform |
| pillar | うつくしがははら | station name plate, Utsukushigahahara (Mai's school) | round 6 platform |
| soba | そば うどん | "Soba Udon" shop windows | round 7 |

Round titles (`tools/roundtitles.py` draws them; tiles `$06:F000` + word at `$01:81D6`, layout rows from `$00:C135`):

1. 勝てば私が魔剣道！ (pun on 勝てば官軍, "winners are always right")
2. ド演歌ここは日本かい!? (enka; 日本かい = "is this Japan?" / 日本海, Sea of Japan)
3. 海底さんざん舞まいる！ (舞 = Mai, "Mai's in for it on the sea floor" / 舞い参る)
4. 超合鉄キンコン館！
5. 戦路は続くよ。 (線路は続くよ, "the railway goes on", with 戦 "battle")
6. ああ美しき愛と根性と青春
7. 最終決戦！　校門が見えた!!

Rounds 1 and 4 share one layout row (`$00:C163`).

## English redraws (phase 6)

`tools/draw_gfx.py` draws every row into `gfx/<row>.txt` (one hex digit a pixel); `tools/gfx.py` says which tile sits where and `build.py` puts them in. Test: `tests/test_gfx.py`.

| Row | English | Note |
|---|---|---|
| logo | MAKERUNA! MAKENDO | the original's sword, burning orb and eyes kept; new tilemap in place, at most 256 different tiles (244 used); MAKE / RUNA! upright with background between the letters (leaning and closer together, RUNA! read as "PUNA!"); palette by cell: `gfx.logo_palette` |
| round1 | Might Makes Makendo! | 勝てば官軍 is "might makes right" |
| round2 | Hardcore Enka! Do I Sea Japan!? | keeps the 日本かい / 日本海 pun |
| round3 | Mai-day! Mai-day on the Seabed! | the pun on 舞 |
| round4 | Super-Alloy Ding-Dong Hall! | キンコン = school chimes |
| round5 | I've Been Warring on the Railroad. | 線路は続くよ is the Japanese words to "I've Been Working on the Railroad" |
| round6 | Ah, Beautiful Love, Guts and Youth | |
| round7 | Final Battle! The School Gate, at Last!! | |
| ippon | Ippon! | |
| hud_ki, hud_hp, hud_boss | SPIRIT, HEALTH, BOSS | |
| bus | HERORIN | made-up brand |
| ikidomari | NO WAY OUT | "DEAD" is too wide for the sign |
| station | YAMAOKU, mountains, Town | 山奥 has 16 pixels: a drawing of mountains |
| pillar | UTSUKUSHI GAHAHARA | reads downwards, two lines |
| soba | SOBA UDON | |

Round titles are 28 x 2 tiles now (were 20): tiles from `Cards` in bank `$1E`, sent through `$7E:7000`-`$7E:737F` to BG3 tiles `$80`-`$B7`; the game reloads that page after the title (`$00:882D`). The part of the buffer the original never used (`$7E:7280` on) is written by nothing else - verified by a write hook on the original ROM in 5 scenes (boss4, boss7, after2, rematch3, end_good). All 7 share one layout (`CardRows`, `$00:C143`). Their old tiles are blanked.

## Looked at, nothing to redraw

- Illegible squiggles, not real text: bus-stop signs (rounds 1-4), utility-pole ads and plates, posters, ticket machines and route boards (6, 7), school gate plate (7), window plate on the bus.
- Already Latin: menus, HUD numbers, TIME, IN (round 4), DP-5963 (round 6), DATAM POLYSTAR, all endings.
- Kana cells of the BG3 page (tiles 70-DF): the font of the boss speeches (`text.md`), so text, not graphics.

## How it was surveyed

Static sweep of every graphics bank (`tiles.py sweep`, all 32 banks) read by the main thread and, for the 13 sprite banks, by a separate reviewer; block sheets of all 7 rounds; cold-boot shots of title, attract story, opening start, config, all three ending pictures, round clear, time table, game over, half of the cast roll (`tools/debug/survey_jobs.sh`). Boss fights, the whole opening, the cast roll and the staff roll were seen in phase 2 (`tools/debug/warp.lua`).
