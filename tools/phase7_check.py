"""Phase 7 (Insert, fit, check) done-when, one command (docs/status.json):

1. `build.py`: builds build/dom3_en.nds (checks rom.sha1, inserts text/font/hooks/graphics).
2. `batches.py lint`: every JP line (incl. variable-only) has checked English, control codes, glossary, widths.
3. `tools/fit.py`: boxes.py + pixel widths, row counts, arc labels, marker text.
4. `pytest tests/test_insert.py`: NitroFS allowed-files diff, ARM9 romdiff.py --writes, SBD validity/<64KB,
   ARM9 write count + no stale refs, all 45 redrawn graphics verified in built ROM, jp_left.py clean.
5. `emu.py --smoke`: built ROM boots cleanly.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

STEPS = [
    ("build", [sys.executable, "-X", "utf8", "build.py"]),
    ("lint", [sys.executable, "-X", "utf8", "tools/batches.py", "lint"]),
    ("fit", [sys.executable, "-X", "utf8", "tools/fit.py"]),
    ("test_insert", [sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_insert.py"]),
    ("smoke", [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", "build/dom3_en.nds",
               "--out", "work/qa/p7_smoke", "--route", "tools/routes/boot.txt", "--smoke"]),
]


def main() -> int:
    for name, cmd in STEPS:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = " | ".join((r.stdout + r.stderr).strip().splitlines()[-3:])
        print(f"{name}: {out}")
        if r.returncode:
            print(f"FAIL at {name} (exit {r.returncode})")
            return r.returncode
    print("phase 7 OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
