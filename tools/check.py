"""One-command check (pre-commit hook): every test in tests/, then the checks on the English in script/."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
steps = []
if (ROOT / "tests").is_dir():
    steps.append([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "tests"])
steps.append([sys.executable, "-X", "utf8", "tools/batches.py", "lint"])
for cmd in steps:
    if subprocess.run(cmd, cwd=ROOT).returncode:
        sys.exit(f"check failed: {' '.join(cmd[3:])}")
print("check ok")
