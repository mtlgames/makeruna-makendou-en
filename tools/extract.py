"""script/<block>.json: the Japanese beside its English, one file per text block of tools/romparts.py.

    python -X utf8 tools/extract.py     write the missing files from the ROM; a file that exists is never touched

Entry: id (address in bank $00), ptr (operand addresses, `-` = unused), box and max (docs/boxes.tsv), scene, jp,
en ("" = not translated)."""
import json
from pathlib import Path

from romparts import BLOCKS, ROOT, rows, unpack

SCRIPT = ROOT / "script"
MAX = {"dialogue": 192, "speeches": 20}  # English line width: pixels in the dialogue boxes, characters in the bubbles


def dump(rom, folder=SCRIPT):
    """Paths written."""
    parts, new = unpack(rom), []
    folder.mkdir(exist_ok=True)
    for name, (_, _, _, tsv) in BLOCKS.items():
        entries = []
        for r in rows(tsv):
            # the three bubbles that bank $1E opens (Mai's two, round 4's mid-boss) are a row lower than the others
            box = r.get("box") or ("bubble6" if r["pointer_sites"].startswith("1E") else "bubble7")
            entries.append({"id": r["id"], "ptr": r["pointer_sites"], "box": box, "max": MAX[name], "scene": r["scene"],
                            "jp": parts[name][r["id"]], "en": ""})
        path = folder / f"{name}.json"
        if not path.exists():
            path.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            new.append(path)
    return new


def load(name, folder=SCRIPT):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def texts(folder=SCRIPT):
    """{block: {id: English, or the Japanese where there is none}}: the text half of what repack takes."""
    return {name: {e["id"]: e["en"] or e["jp"] for e in load(name, folder)} for name in BLOCKS}


if __name__ == "__main__":
    from check_rom import check
    check()
    written = dump((ROOT / "rom" / "Makeruna! Makendou (Japan).sfc").read_bytes())
    print("wrote " + ", ".join(p.name for p in written) if written else "nothing to do: script/ is complete")
