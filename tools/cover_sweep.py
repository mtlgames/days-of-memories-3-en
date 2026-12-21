"""Text-coverage sweep: warp to every EV with the debug tool, advance dialogue (A presses, choice taps), log TEXT hits.

    python -X utf8 tools/cover_sweep.py VARIANT [--jobs 4] [--only 7/12,8/3] [--rom build/dom3_en.nds]

VARIANT picks which choice row gets tapped (top / mid / low), so three sweeps reach all branches of a 2-3 way choice.
Each EV writes work/qa/cover/<variant>/g<game>_ev<NNN>/log.txt (read by textcover.py). Resumable: finished runs are skipped.
"""
import argparse, collections, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

ROWS = {"top": 36, "mid": 71, "low": 106}  # touch y inside the bottom screen where choice rows draw
BUDGET = 28  # frames per string (two A cycles); a 1250-frame warp first


def counts():
    c = collections.Counter()
    for line in (ROOT / "build/strings.tsv").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"(\d)/EV(\d+)/", line):
            c[(int(m[1]), int(m[2]))] += 1
    return c


def route(n, y, budget=BUDGET, warm=1250):
    steps, used = [f"{warm} -"], 0
    for i in range(int(n * budget / 14) + 20):  # 14 frames per cycle
        steps += ["4 a", "10 -"]
        if i % 6 == 5:
            steps += [f"4 t128,{y}", "10 -"]
        used += 1
    return ";".join(steps)


def run(job):
    (g, ev), n, variant, rom, budget, warm, tag = job
    out = ROOT / f"work/qa/cover/{tag or variant}/g{g}_ev{ev:03d}"
    if (out / "log.txt").exists() and "final frame" in (out / "log.txt").read_text(encoding="utf-8", errors="replace"):
        return g, ev, "skip"
    cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", str(ROOT / rom), "--out", str(out), "--debugger",
           "--script", str(ROOT / "tools/debug/warp.lua"), "--script", str(ROOT / "tools/debug/textcover.lua"),
           "--var", f"SCENE='g{g}_ev'", "--var", f"EV={ev}", "--route", str(out / "route.txt")]  # a file: a big EV's route string overflows the Windows command line
    out.mkdir(parents=True, exist_ok=True)
    (out / "route.txt").write_text(route(n, ROWS[variant], budget, warm).replace(";", "\n"), encoding="utf-8")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True)
    return g, ev, r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("variant", choices=ROWS)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default="", help="comma list of game/ev, e.g. 7/12")
    ap.add_argument("--rom", default="build/dom3_en.nds")
    ap.add_argument("--budget", type=int, default=BUDGET, help="frames per string")
    ap.add_argument("--warm", type=int, default=1250, help="frames before the first press (EV000 needs name entry: 1900)")
    ap.add_argument("--tag", default="", help="output folder under work/qa/cover (default: the variant)")
    a = ap.parse_args()
    c = counts()
    only = {tuple(map(int, x.split("/"))) for x in a.only.split(",") if x}
    jobs = [(k, v, a.variant, a.rom, a.budget, a.warm, a.tag) for k, v in sorted(c.items(), key=lambda kv: -kv[1]) if not only or k in only]
    bad = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for g, ev, rc in ex.map(run, jobs):
            bad += rc not in (0, "skip")
            print(f"g{g} EV{ev:03d} {rc}", flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
