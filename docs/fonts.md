# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release. `tools/fonts.py` converts both files.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/dialogue.bdf` | Ark Pixel Font 12px proportional latin, https://github.com/TakWolf/ark-pixel-font/releases/tag/2026.11.10 | OFL 1.1 (`fonts/OFL.txt`) | yes | dialogue (VWF) | ASCII only; W redrawn 7 px wide (was 9; the renderer takes 8) |
| `fonts/bubble.bdf` | font8x8_basic.h, https://github.com/dhepper/font8x8 | public domain | yes | speech bubbles (8x8) | ASCII only, converted to BDF |
