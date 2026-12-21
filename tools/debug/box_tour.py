"""Tour every text box of a build and shoot it: python -X utf8 tools/debug/box_tour.py ROM OUT [--save] [name-prefix ...]

One emulator run per screen, four at a time. --save copies each screen's last frame to docs/boxes/ (the shots
docs/boxes.tsv points at; marker build only). Saves come from work/saves/, made on demand from base saves.
"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

TAP_TEXT = "6 a;40 -;"
SAVE_LIST = "700 -;6 t128,75;100 -;6 t128,75;100 -"
WIDE = "--surname WWWWWWW --given WWWWWWW"
# name -> (scene or None for a cold boot, route or a frame count, save, more emu.py arguments)
TOUR = {
    "dialogue": ("g7_ev000", "1150 -;" + TAP_TEXT * 12 + "250 -", None, ()),
    "dialogue8": ("g8_ev000", "1150 -;" + TAP_TEXT * 8 + "250 -", None, ()),
    "dialogue9": ("g9_ev000", "1150 -;" + TAP_TEXT * 8 + "250 -", None, ()),
    "backlog": ("g7_ev000", "1150 -;" + TAP_TEXT * 12 + "250 -;6 t172,183;120 -", None, ()),
    "choice": ("g7_ev", "1250 -;" + TAP_TEXT * 7 + "250 -", None, ("--debugger", "--var", "EV=199")),
    "restart": ("g7_ev000", "1600 -", None, ("--var", "UNLOCK=true")),
    "name_entry": ("g7_name_entry", "700 -;6 t125,180;30 -;" + "6 t160,56;20 -;" * 9 + "100 -", None, ()),
    "profile": ("g7_extra", "700 -;6 t128,46;150 -", None, ()),
    "ending_list": ("g7_extra", "700 -;6 t128,80;60 -;6 t128,80;150 -", None, ()),
    "sound_list": ("g7_extra", "700 -;6 t128,118;60 -;6 t128,118;150 -", None, ()),
    "save_slot": ("g7_saveload", SAVE_LIST, "slot_wide", ()),
    "save_corrupt": ("g7_saveload", SAVE_LIST, "slot_corrupt", ()),
    "confirm_word": ("g7_saveload", SAVE_LIST + ";6 t128,45;60 -;6 t128,45;60 -", "slot_wide", ()),
    "erase_all": (None, "400 l+r;200 -", None, ()),
    "save_err": (None, "600 -", "sys_corrupt", ()),
    "popup": ("game_select", "700 -", "unlocked_complete", ()),
    "map_prompt": ("omake_special", "1100 -", None, ()),
    "credits": ("g8_credits", 3600, None, ()),
    "thanks": ("g7_credits", 4200, None, ()),
    "extra_unlock": ("g7_credits", 4800, None, ()),
}
SAVES = {  # name -> save.py edit arguments, run in this order
    # EV226 = Kula's arc, day 0 = "afterwards"; slot 0 is not listed on the file screen
    "slot_wide": [("load_base", f"--slot 1 {WIDE} --set 14=3C010000 --set 1C=01 --set 46=0000")],
    "slot_corrupt": [("load_base", "--slot 1 --corrupt")],
}


def make_saves() -> None:
    saves = ROOT / "work" / "saves"
    for name, steps in SAVES.items():
        for src, args in steps:
            subprocess.run([sys.executable, "-X", "utf8", "tools/debug/save.py", "edit", f"{saves}/{src}.dsv",
                            f"{saves}/{name}.dsv", *args.split()], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    broken = bytearray((saves / "unlocked_complete.dsv").read_bytes())
    broken[0x44] ^= 0x5A  # system block CRC
    (saves / "sys_corrupt.dsv").write_bytes(broken)


def run(rom: str, out: Path, name: str) -> str:
    scene, route, save, more = TOUR[name]
    d = out / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    cmd = [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", rom, "--out", str(d), "--shot-every", "50", *more]
    if scene:
        cmd += ["--script", "tools/debug/warp.lua", "--var", f"SCENE='{scene}'"]
    if save:
        cmd += ["--sav", f"work/saves/{save}.dsv"]
    cmd += ["--frames", str(route)] if isinstance(route, int) else ["--route-str", route]
    with (d / "run.txt").open("w") as log:
        code = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    return f"{name}: {f'FAILED {code}' if code or not (d / 'final.png').is_file() else 'ok'}"


if __name__ == "__main__":
    rom_, out_, *want = sys.argv[1:]
    keep = "--save" in want
    want = [w for w in want if w != "--save"]
    names = [n for n in TOUR if not want or any(n.startswith(w) for w in want)]
    make_saves()
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda n: run(rom_, Path(out_), n), names))
    print("\n".join(res))
    if any("FAILED" in r for r in res):
        sys.exit(1)
    if keep:
        (ROOT / "docs" / "boxes").mkdir(exist_ok=True)
        for n in names:
            shutil.copy(Path(out_) / n / "final.png", ROOT / "docs" / "boxes" / f"{n}.png")
