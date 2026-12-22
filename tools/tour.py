"""QA tour: every scene of tools/debug/scenes.tsv, every string page and the long sequences, as sheets for the reviewers.

    python -X utf8 tools/tour.py          English build: work/states, work/qa/flow -> work/qa/tour, work/qa/strings.tsv
    python -X utf8 tools/tour.py --jp     the original ROM: work/states_jp, work/qa/flow_jp -> work/qa/tour_jp (once)
    boss1 cast ..                         only these sequences (names in FLOWS) again
    --sheets                              only make the sheets again from the last runs
    --check                               only the machine checks on the last runs: centred round titles, text coverage
Then `qa_gate.py init` and `todo` (docs/status.md). Exit 1 if a scene or a sequence fails."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from romparts import ROOT

# Sequences played at the game's own pace: name -> scene that ends it, frames to stay after it, frames between shots, extra
FLOWS = {
    "attract": ("demo", 600, 60, []),
    "opening": ("open10", 1500, 40, []),  # black for a while before round 1, as in the original
    "round_end": ("timetable1", 900, 20, []),
    "round_end5": ("timetable5", 900, 20, []),
    "ending": ("cast", 0, 30, []),
    "cast": ("cast_end", 0, 60, []),
    "staff_scroll": ("staff_end", 600, 60, ["ROLL=0"]),
    "staff_pages": ("staff_end", 600, 60, ["ROLL=1"]),
    "boss1": ("boss1", 600, 20, []),
    "boss7": ("boss7_beaten", 600, 20, []),
}
SKILL = [sys.executable, "-X", "utf8", str(ROOT / "tools" / "skill.py")]


def run(cmd, log):
    with open(log, "w", encoding="utf-8") as f:
        return subprocess.run([str(c) for c in cmd], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode


def flow(name, rom, out):
    scene, hold, every, extra = FLOWS[name]
    where = out / name
    shutil.rmtree(where, ignore_errors=True)
    args = [a for v in [f"SCENE='{scene}'", f"HOLD={hold}", *extra] for a in ("--var", v)]
    return run([*SKILL, "emu.py", rom, "--out", where, "--script", "tools/debug/warp.lua", *args, "--frames", 40000,
                "--shot-every", every, "--smoke"], out / f"{name}.log")


def string_addresses(rom):
    """id -> address the game reads the string from, by the pointers in the ROM; the two unused strings have none."""
    found = {}
    for table in ("strings", "speeches"):
        head, *rows = [r.split("\t") for r in (ROOT / f"docs/re/{table}.tsv").read_text(encoding="utf-8").splitlines()]
        for row in (dict(zip(head, r)) for r in rows):
            if ":" in row["pointer_sites"]:
                bank, at = row["pointer_sites"].split()[0].split(":")
                off = int(bank, 16) * 0x8000 + int(at, 16) - 0x8000
                found[row["id"]] = int.from_bytes(rom[off:off + 2], "little")
    assert len(found) == len(set(found.values())) == 43
    return found


def sheets(states, flows, out):
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for shot in states.glob("*.png"):
        if shot.stem not in ("viewer", "speeches"):
            shutil.copy(shot, out)
    for shot in (states / "_run").glob("*/speech.png"):  # a bubble in place: some are closed again in the final shot
        shutil.copy(shot, out / f"{shot.parent.name}_speech.png")
    for scene in ("viewer", "speeches"):
        for shot in (states / "_run" / scene).glob("*_*.png"):
            shutil.copy(shot, out)
    if "_jp" in out.name:  # a pair of flow sheets is too wide to read: compare raw frames instead
        return

    def sheet(name):  # shots of one scene that differ, 2x, so each letter can be read
        subprocess.run([*SKILL, "sheet.py", str(flows / name), "--zoom", "2", "--cols", "3", "--max", "9", "--changed", "0.01",
                        "--out", str(out / f"flow_{name}.png")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(sheet, FLOWS))


def problems(states):
    """The machine checks on the last tour: round titles centred, every string with a pointer shown in a scene of its own."""
    # from y 123: above it, round 3's bus-stop sign has the text's yellow
    cards = [run([*SKILL, "inkbox.py", states / f"card{i}.png", "0,123,256,13","--ink", "255,239,0", "--diff", "0", "--tol", "2"],
                 ROOT / f"work/qa/flow/centred{i}.log") for i in range(1, 8)]
    found = [f"card{i} off centre" for i, bad in enumerate(cards, 1) if bad]
    if subprocess.run([*SKILL, "textcover.py", str(states / "_run"), str(ROOT / "work/qa/strings.tsv")], cwd=ROOT).returncode:
        found.append("text coverage")
    return found


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(", ".join(problems(ROOT / "work/states")) or 0)
    jp = "_jp" if "--jp" in sys.argv else ""
    rom = ROOT / ("rom/Makeruna! Makendou (Japan).sfc" if jp else "build/makendou_en.sfc")
    states, flows, out = ROOT / f"work/states{jp}", ROOT / f"work/qa/flow{jp}", ROOT / f"work/qa/tour{jp}"
    flows.mkdir(parents=True, exist_ok=True)
    failed, named = [], [a for a in sys.argv[1:] if not a.startswith("--")]
    if not named and "--sheets" not in sys.argv:
        for scene in ("viewer", "speeches"):  # pages of older builds
            shutil.rmtree(states / "_run" / scene, ignore_errors=True)
        if run([*SKILL, "scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", rom, "--warp", "tools/debug/warp.lua",
                "--out", states, "--jobs", 8, "--var", "FAST=1"], flows / "states.log"):
            failed.append("scenes")
    if "--sheets" not in sys.argv:
        names = named or list(FLOWS)
        with ThreadPoolExecutor(6) as pool:
            failed += [n for n, code in zip(names, pool.map(lambda n: flow(n, rom, flows), names)) if code]
    if not jp:
        lines = [f"{i}\t{a:06X}\n" for i, a in string_addresses(rom.read_bytes()).items()]
        (ROOT / "work/qa/strings.tsv").write_text("".join(lines), encoding="utf-8", newline="\n")
    sheets(states, flows, out)
    failed += [] if jp else problems(states)
    print(f"{len(list(out.glob('*.png')))} sheets in {out.relative_to(ROOT)}; logs in {flows.relative_to(ROOT)}")
    sys.exit(f"failed: {', '.join(failed)}" if failed else 0)
