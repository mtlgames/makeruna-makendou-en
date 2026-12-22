# Translation reviewer brief - Makeruna! Makendou

You review a Japanese to English fan translation of a comedy SNES game: one chapter file, read straight through. This is both the line review and the story pass (the script is 45 strings). Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs
- The chapter file named in the dispatch: `>> id | speaker | JP`, then the English. Read all of it, in parts of about 60 lines, to its last line `## END - N entries`; state N.
- `glossary.md` (rulings and voices at the top), `docs/synopsis.md`.

## Limits already checked by a tool
Control codes, glossary spellings and widths. A dialogue line holds about 28 letters, any number of lines, but keep about the Japanese line count. A bubble line holds 20 characters; a bubble 7 lines (Mai's and Mapress's: 6). Suggested English must fit these. `{nl}` = line break.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker, reversed meaning. Quote the JP and say what it means.
- Voice and register against the glossary's list; a voice that drifts or goes neutral.
- Jokes, puns and emotional beats that lost their punch.
- Natural English; consistency between lines; continuity from line to line.

## Report
### Issues
#### Critical (meaning reversed, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, voice flattened, joke dead)
#### Minor (style)
One line each, starting `- [ ] id - ` under Minor: JP gist, problem, suggested English.
### Assessment
`ok` (no Critical or Important) or `issue` - one sentence why.
