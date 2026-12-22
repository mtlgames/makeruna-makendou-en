"""Marker build: build/marker.sfc with every string replaced by its id and filler, each line exactly as wide as its box.

    python -X utf8 tools/marker.py      then warp.lua's scenes on it, `viewer` and `speeches` first

Codes and line breaks stay the Japanese ones. The last string of the opening and one speech hold all of ASCII."""
import re
import sys

from extract import load
from fonts import width
from romparts import BLOCKS, LETTERS, ROOT

sys.path.append(str(ROOT))
from build import build  # noqa: E402

FILLER = "The quick brown fox jumps over the lazy dog, Waltz! "
TORTURE = {"BA29": 192, "CDA1": 20}  # id: line width
PART = re.compile(r"(\{[^}]*\})")


def filled(start, limit, measure):
    """start + filler, cut to the box and topped up with dots so that the last pixel column or cell is used."""
    text = start
    while measure(text + FILLER[(len(text) - len(start)) % len(FILLER)]) <= limit:
        text += FILLER[(len(text) - len(start)) % len(FILLER)]
    letters = [chr(c) for c in LETTERS if c > 0x20]
    for end in letters + [a + b for a in letters for b in letters]:  # other last letters make it exact
        if measure(text[:-1] + end) == limit:
            return text[:-1] + end
    raise ValueError(f"no exact fit for {start!r}")


def wrapped(text, limit, measure):
    lines = [""]
    for c in text:
        if measure(lines[-1] + c) > limit:
            lines.append("")
        lines[-1] += c
    return lines


def marker(entry, block):
    limit, measure = entry["max"], width if block == "dialogue" else len
    if entry["id"] in TORTURE:
        lines = wrapped("".join(chr(c) for c in LETTERS if c > 0x20) + " a  b", limit, measure)
        head, tail = re.match(r"((?:\{[^n}][^}]*\})*).*?((?:\{[^}]*\})*)$", entry["jp"], re.S).groups()
        return head + "{nl}".join(lines) + tail
    out, line = [], 0
    for line_jp in entry["jp"].split("{nl}"):
        done = False
        for part in PART.split(line_jp):
            if part.startswith("{"):
                out.append(part)
            elif part.strip("　") and not done:
                line += 1
                out.append(filled(f"({entry['id']}.{line}) ", limit, measure))
                done = True
        out.append("{nl}")
    return "".join(out[:-1])


def markers():
    return {name: {e["id"]: marker(e, name) for e in load(name)} for name in BLOCKS}


if __name__ == "__main__":
    build(markers(), ROOT / "build" / "marker.sfc")
    print("built build/marker.sfc")
