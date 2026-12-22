# Makeruna! Makendo English translation

Unofficial English fan translation of **Makeruna! Makendou** (負けるな！魔剣道, Super Famicom, Datam Polystar, 1993): the
source text and tools that build the patch. The game came out in America as *Kendo Rage* with a rewritten story and
cast; this patch translates the Japanese one.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story, dialogue, endings, boss speeches | Translated |
| Title logo, round titles, "Ippon!", gauges, signs in the levels | Redrawn in English |
| Menus, cast roll | Already in English in the original, unchanged |
| Staff roll | Already in English; three job titles corrected |

Tested in MesenCE (Mesen, build qa-3), not on real hardware.

Known issues: see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `gfx/` | The redrawn lettering, as text files. |
| `asm/text.asm` | The English text engine: proportional font, wider speech bubbles. |
| `glossary.md` | Binding names, terms and style rules. |
| `build.py`, `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite; needs the ROM. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Windows, Python 3.12+ with pytest, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/makeruna-makendou-en
cd makeruna-makendou-en
# copy your dump to: rom/Makeruna! Makendou (Japan).sfc
#   (1048576 bytes, no copier header, CRC32 BB95BC9F, MD5 3622f0addec34c601c18d9e65c422995,
#   SHA-1 ea0d895a6830df5195f489bfda0727c44ffc2c2c; the build refuses any other dump, see rom.sha1)
# put the asar assembler v1.91 (https://github.com/RPGHacker/asar/releases) in: tools/asar/asar.exe
python -X utf8 build.py                                # -> build/makendou_en.sfc
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Datam Polystar's and is included only so
the translation can be checked against it. Makeruna! Makendou is (c) Datam Polystar; this project is not affiliated with
them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
