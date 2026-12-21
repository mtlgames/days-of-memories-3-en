"""One-command check: every test file under tests/ and batches.py check, side by side. Exit 1 on any failure."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]

steps = [[*PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(p)] for p in sorted((ROOT / "tests").glob("test_*.py"))]
steps.append([*PY, "tools/batches.py", "check"])


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


with ThreadPoolExecutor(4) as pool:
    results = list(zip(steps, pool.map(run, steps)))
failed = [(cmd, out) for cmd, (code, out) in results if code]
for cmd, (code, out) in results:
    print(f"{Path(cmd[-2] if cmd[-1] == 'check' else cmd[-1]).name}: {out if code else out.splitlines()[-1] if cmd[-1] != 'check' else out.splitlines()[0]}")
if failed:
    sys.exit(f"FAILED: {len(failed)} of {len(steps)}")
print("check ok")
