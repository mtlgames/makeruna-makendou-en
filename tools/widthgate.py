"""Width gate: export script/ as the skill's boxes.py wants it and run that over docs/boxes.tsv.

    python -X utf8 tools/widthgate.py      exit 1: a box without a measured shot, or English past its box (batches.py)"""
import subprocess
import sys

from batches import docs, lines, width_problems
from extract import load
from romparts import BLOCKS, ROOT

if __name__ == "__main__":
    out, bad = ["# id\tgroup\tjp\ten"], []
    for _, _, entries in docs():
        for e in entries:
            text = ["\\n".join(lines(e[k])) if e[k] else "" for k in ("jp", "en")]
            out.append("\t".join([e["id"], e["box"], *text]))
            bad += [f"{e['id']}: {p}" for p in width_problems(e, e["en"])] if e["en"] else []
    assert len(out) - 1 == sum(len(load(name)) for name in BLOCKS)
    path = ROOT / "build" / "boxes_text.tsv"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(bad))
    gate = subprocess.run([sys.executable, "-X", "utf8", ROOT / "tools" / "skill.py", "boxes.py", path,
                           ROOT / "docs" / "boxes.tsv", "--root", ROOT])
    sys.exit(gate.returncode or bool(bad))
