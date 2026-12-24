# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-22 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's harness answer. |
| D2 | 2026-12-22 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. Owner's harness answer. |
| D3 | 2026-12-22 | Credits | stay Japanese, translate | English. Owner's harness answer. |
| D4 | 2026-12-22 | Abbreviations | engine work first (default), abbreviate | Engine work first (skill default; not contradicted by owner). |
| D5 | 2026-12-22 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the Japanese logo only if no official English version exists. Owner's harness answer. |
| D6 | 2026-12-22 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints. Owner's harness answer. |
| D7 | 2026-12-22 | Existing saves / savestates | user's saves, none | None provided; build the debug tool as usual. Owner's harness answer. |
| D8 | 2026-12-22 | Review agent | this agent, other | claude:claude-opus-5-6:high (harness setting, wins over any other entry), run through `scripts/review_agent.py`. |
| D9 | 2026-12-23 | Names and title: Japanese cast or *Kendo Rage* (US) | Mai/Doro and "Makeruna! Makendo"; Jo/Bob and "Kendo Rage" | Agent default, owner may overrule: Japanese cast and title. The US version replaced the story, so its names contradict the script being translated (D2 would otherwise pick them). The logo is redrawn in English letters as "Makeruna! Makendo". |
| D10 | 2026-12-23 | Fonts and boxes for the English text | dialogue: 8 px fixed, VWF; bubbles: more pages, narrow font, wider bubble | Agent default (D4, D6): dialogue in a 12 px proportional font close to the Japanese one, box unchanged; bubbles twice as wide (20 columns) with an 8x8 mixed-case font, one page. No abbreviations needed, and no new pauses in the fights. |
| D11 | 2026-12-23 | Round titles: literal or English puns | literal; puns that carry the same joke | Agent default (glossary: jokes keep their punch): puns, listed in `docs/re/graphics.md`. |
| D12 | 2026-12-23 | Signs too small for the literal English | abbreviate; reword | Agent default (D4): reword. いきどまり is "NO WAY OUT", 山奥 a drawing of mountains, まち "Town". |
| D13 | 2026-12-23 | Odd English in the original staff roll (EXECUTIVE PRODUCE, ASSISTANT PRODUCE, SOUND COMPOSE) | leave; correct | Agent default (D3, credits in English): correct them in phase 7: EXECUTIVE PRODUCER, ASSISTANT PRODUCER, SOUND COMPOSER. MONITER is only in the unreachable test menu: left alone. |
| D14 | 2026-12-24 | Publish v1.0; D9 (names, title) and D11 (round titles) as they stand | publish, change first | Owner, after a human QA session with no reports: "all good", publish. D9 and D11 were listed for them then and stand. |
