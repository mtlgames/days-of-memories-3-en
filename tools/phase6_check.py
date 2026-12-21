"""Phase 6 (Translate) done-when, one command (docs/status.json); the parts run side by side:

1. `batches.py lint`: every JP line has checked English (or a script/keep_jp.txt reason).
2. Every batch work/tl/bNNN.tsv has a reviewer verdict in docs/review.tsv (ok|fixed).
3. Story pass: `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` (every chapter ok/fixed).
4. Graphics: every gfx/assets.tsv image is redrawn (or in gfx/keep_jp.txt with a reason) and `gfx.py check` imports it.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
from skill import SKILL  # noqa: E402

GFX_JOBS = 4


def run(cmd):
    r = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, " | ".join((r.stdout + r.stderr).strip().splitlines()[-3:])


def gfx_groups():
    """Assets that share a character file must be imported by one run."""
    files = {}
    for name, (_, ncgr, _, _) in gfx.assets().items():
        files.setdefault(ncgr, []).append(name)
    return [[n for names in list(files.values())[i::GFX_JOBS] for n in names] for i in range(GFX_JOBS)]


def drawn(name, kind):
    return (gfx.OUT / f"{name}.png").exists() if kind == "bg" else bool(gfx.out_cells(name))


def main():
    jobs = {"lint": ["tools/batches.py", "lint"],
            "story": [f"{SKILL}/scripts/qa_gate.py", "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"]}
    jobs |= {f"gfx {i}": ["tools/gfx.py", "check", *names] for i, names in enumerate(gfx_groups(), 1)}
    with ThreadPoolExecutor(len(jobs)) as ex:
        results = dict(zip(jobs, ex.map(run, jobs.values())))
    fails = []
    for name, (code, out) in results.items():
        print(f"{name}: {out}")
        if code:
            fails.append(name)

    batches = sorted(p.stem for p in (ROOT / "work/tl").glob("b[0-9][0-9][0-9].tsv"))
    rows = [ln.split("\t") for ln in (ROOT / "docs/review.tsv").read_text(encoding="utf-8").splitlines()]
    done = {r[0] for r in rows if len(r) > 1 and r[1] in ("ok", "fixed")}
    missing = [b for b in batches if b not in done]
    print(f"review: {len(batches) - len(missing)}/{len(batches)} batches ok/fixed")
    if missing or not batches:
        fails.append(f"review missing for {missing[:10]}")

    keep_file = ROOT / "gfx/keep_jp.txt"
    keep = {ln.split("\t")[0] for ln in keep_file.read_text(encoding="utf-8").splitlines()} if keep_file.exists() else set()
    left = [n for n, row in gfx.assets().items() if n not in keep and not drawn(n, row[0])]
    print(f"graphics: {len(gfx.assets()) - len(left)}/{len(gfx.assets())} images redrawn or kept")
    if left:
        fails.append(f"graphics not redrawn: {left[:10]}")

    print("FAIL: " + "; ".join(fails) if fails else "phase 6 OK")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
