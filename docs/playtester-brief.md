# Playtester brief - Makeruna! Makendou (SNES)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (build under test), a session dir of your own, and a goal ("play until the first battle ends"). Optional:
  `--sav` (a stage save; preferred, it survives rebuilds) or `--state` to start near the scene. A savestate from an
  older build can show stale or garbled text: when the first screens of a `--state` start look wrong, say so
  instead of filing them.
- Turn budget (default 80 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes from this file's last section, and `glossary.md` for names.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom ROM --script tools/debug/god.lua --wait 900   # once: cold boot, step 0000 (or + --state FILE)
python -X utf8 tools/skill.py play.py SESSION a                             # press A, wait 60 frames
python -X utf8 tools/skill.py play.py SESSION "right*45"                    # hold right 45 frames (walk)
python -X utf8 tools/skill.py play.py SESSION a a a --gap 200 --every 60    # cutscene: several pages, sheets
python -X utf8 tools/skill.py play.py SESSION --back 2                      # undo 2 steps (wrong choice, stuck)
```
Each call prints one PNG path. Read that PNG, then decide the next press. Never read a PNG in the same batch of tool
calls as the command that makes it. Run from the repo root. Own probe scripts go in SESSION, never in a shared scratch folder.
- One to four presses per call in menus and dialogue; in the action parts, long chains (see Genre notes). Batch presses only on a screen you understand (the 3rd item in a known menu); on a
  new screen, press once and look.
- Typed text: if a box is still filling, call again with `--wait 60`. A press while text types often completes
  the page instead of advancing; check the next shot before pressing again.
- Long dialogue and cutscenes: batch A presses with a `--gap` long enough for a page to type out, plus `--every`
  so no page goes unread (sheets of 12 frames each; read all of them). Size the batch to end inside the scene:
  extra presses run on into the next menu and pick its default. Every page must be read in some shot; when one
  fell between shots, `--back 1` and replay with a smaller `--every`.
- Some games mix pages that advance on their own with pages that wait for A; there a batch of A presses skips the
  auto pages. Press once and wait first to learn which kind a scene uses; when batching, keep `--every` at most
  a quarter of `--gap`.
- Walking: hold a direction with `*FRAMES` and measure the speed on the first walk (pixels moved per frame), then
  size later walks from it.
- `--back` then a replay reuses the step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try B, start, then `--back` and take another path.
  Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from the glossary, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes
- Once per new menu, open each entry and back out; read every dialogue page. In action games, check menus,
  cutscenes and pause screens rather than spending the budget on hard sections.
- Side-scrolling action, 7 rounds. Controls: Y attack (sword), B jump, A dash, Start pause; Start also confirms in menus.
  Round = walk right (sometimes up or down), a boss at the end who speaks in a bubble, judge's "Ippon!", bus or
  "ROUND CLEAR", a dialogue between Mai and Doro, a time table, then the next round's title card.
- With `god.lua` hits still drain the gauge and knock Mai down, but she gets up and no life is lost, so just push on: chains like `"right*60" "right+b*20" "right+y*6"` repeated 4 to
  6 times with `--gap 2 --every 60`. In a boss fight stand close, face the boss and repeat `y*4` with `--gap 6`;
  jump-attack (`b*12` then `y*6`) those that fly.
- Dialogue advances on its own; no key is needed. Shoot it with `--wait 600 --every 60` and read every page. The font
  types letter by letter and pauses.
- The game's own, not bugs: menus, HUD numbers, staff roll and cast roll were English in the original (odd spellings of
  enemy names too); a dialogue box scrolls line by line; the clock (4:00 on) counts towards 9:00, the ending depends on
  it; the staff roll changes style on each showing.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.<state>`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned (which button confirms, how to end a turn), for the next playtester.
