"""Phase 8 (QA in the emulator) done-when, one command (docs/status.json):

1. `qa_gate.py check`: every sheet in work/qa/manifest.tsv has a current ok/fixed verdict on the current build/dom3_en.nds.
2. `emu.py --smoke`: built ROM boots cleanly.
3. `inkbox.py`: centred prompt boxes (map_prompt, popup) pass alignment.
4. `build/strings.tsv`: text-coverage table present for all active strings.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

STEPS = [
    ("qa_gate", [sys.executable, "-X", "utf8", f"{SKILL}/scripts/qa_gate.py", "check",
                 "work/qa/manifest.tsv", "work/qa/verdicts"]),
    ("smoke", [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", "build/dom3_en.nds",
               "--out", "work/qa/p8_smoke", "--route", "tools/routes/boot.txt", "--smoke"]),
    ("inkbox_map", [sys.executable, "-X", "utf8", f"{SKILL}/scripts/inkbox.py",
                    "work/qa/tour/map_prompt.png", "12,144,232,40", "--vert", "--bg", "206,239,255"]),
    ("inkbox_popup", [sys.executable, "-X", "utf8", f"{SKILL}/scripts/inkbox.py",
                      "work/qa/tour/popup.png", "40,272,176,32", "--vert", "--bg", "255,255,255"]),
]


def main() -> int:
    for name, cmd in STEPS:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = " | ".join((r.stdout + r.stderr).strip().splitlines()[-3:])
        print(f"{name}: {out}")
        if r.returncode:
            print(f"FAIL at {name} (exit {r.returncode})")
            return r.returncode
    strings_tsv = ROOT / "build" / "strings.tsv"
    if not strings_tsv.is_file():
        print("FAIL: missing build/strings.tsv")
        return 1
    n = sum(1 for ln in strings_tsv.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#"))
    print(f"strings_tsv: {n} active entries")
    print("phase 8 OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
