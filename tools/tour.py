"""Phase 8 QA tour: run cold-boot emulator routes across all games, menus, graphics, credits, and stress saves.

Usage:
    python -X utf8 tools/tour.py build/dom3_en.nds work/qa/tour [--jobs 4] [--resume] [name ...]
    python -X utf8 tools/tour.py "rom/Days of Memories 3 (Japan).nds" work/qa/tour_jp [--jobs 4] [--resume] [name ...]

Produces:
    <OUT>/<name>.png          final 256x384 screenshot for every scene (plus <name>_box.png 2x crops for dialogue)
    <OUT>/<name>/             emu.py run directory (log.txt, route.txt, final.png, ...)
"""
from __future__ import annotations

import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "debug"))
import save as save_mod  # noqa: E402
from skill import SKILL  # noqa: E402

EMU = f"{SKILL}/scripts/emu.py"
TAP_TEXT = "6 a;40 -;"
SAVE_LIST = "700 -;6 t128,75;100 -;6 t128,75;100 -"
WIDE = "--surname WWWWWWW --given WWWWWWW"

# name -> (scene or None for cold boot, route_str or frame_count, save_name or None, extra emu.py args)
SCENES: dict[str, tuple[str | None, str | int, str | None, tuple[str, ...]]] = {
    # Titles, attract & scenario select
    "attract_logo": ("attract", 380, None, ()),
    "game_select": ("game_select", 700, None, ()),
    "g7_title": ("g7_title", 700, None, ()),
    "g8_title": ("g8_title", 700, None, ()),
    "g9_title": ("g9_title", 700, None, ()),

    # Name entry (all 3 games + typed 7-letter demo)
    "g7_name_entry": ("g7_name_entry", 700, None, ()),
    "g8_name_entry": ("g8_name_entry", 700, None, ()),
    "g9_name_entry": ("g9_name_entry", 700, None, ()),
    "name_entry": ("g7_name_entry", "700 -;6 t125,180;30 -;" + "6 t160,56;20 -;" * 9 + "100 -", None, ()),

    # Dialogue, choices, backlog, map prompt, HUD (all 3 games)
    "dialogue": ("g7_ev000", "1150 -;" + TAP_TEXT * 12 + "250 -", None, ()),
    "dialogue8": ("g8_ev000", "1150 -;" + TAP_TEXT * 8 + "250 -", None, ()),
    "dialogue9": ("g9_ev000", "1150 -;" + TAP_TEXT * 8 + "250 -", None, ()),
    "g7_ev001": ("g7_ev", "1250 -;" + TAP_TEXT * 5 + "250 -", None, ("--debugger", "--var", "EV=1")),
    "g8_ev001": ("g8_ev", "1250 -;" + TAP_TEXT * 5 + "250 -", None, ("--debugger", "--var", "EV=1")),
    "g9_ev001": ("g9_ev", "1250 -;" + TAP_TEXT * 5 + "250 -", None, ("--debugger", "--var", "EV=1")),
    "choice": ("g7_ev", "1250 -;" + TAP_TEXT * 7 + "250 -", None, ("--debugger", "--var", "EV=199")),
    "restart": ("g7_ev000", "1600 -", None, ("--var", "UNLOCK=true")),
    "backlog": ("g7_ev000", "1150 -;" + TAP_TEXT * 12 + "250 -;6 t172,183;120 -", None, ()),
    "map_prompt": ("omake_special", "1100 -", None, ()),

    # Save / Load / Config / Confirm dialogs / Boot error
    "save_slot": ("g7_saveload", SAVE_LIST, "slot_wide", ()),
    "save_corrupt": ("g7_saveload", SAVE_LIST, "slot_corrupt", ()),
    "confirm_word": ("g7_saveload", SAVE_LIST + ";6 t128,45;60 -;6 t128,45;60 -", "slot_wide", ()),
    "saveload_menu": ("g7_saveload", 700, "slot_wide", ()),
    "config": ("g7_saveload", "700 -;6 t128,125;100 -;6 t128,125;100 -", "slot_wide", ()),
    "erase_all": (None, "400 l+r;200 -", None, ()),
    "save_err": (None, "600 -", "sys_corrupt", ()),

    # Extra mode (Album/Profile, Endings, Sound across all 3 games)
    "g7_extra": ("g7_extra", 700, None, ()),
    "profile": ("g7_extra", "700 -;6 t128,46;150 -", None, ()),
    "profile8": ("g8_extra", "700 -;6 t128,46;150 -", None, ()),
    "profile9": ("g9_extra", "700 -;6 t128,46;150 -", None, ()),
    "ending_list": ("g7_extra", "700 -;6 t128,80;60 -;6 t128,80;150 -", None, ()),
    "ending_list8": ("g8_extra", "700 -;6 t128,80;60 -;6 t128,80;150 -", None, ()),
    "ending_list9": ("g9_extra", "700 -;6 t128,80;60 -;6 t128,80;150 -", None, ()),
    "sound_list": ("g7_extra", "700 -;6 t128,118;60 -;6 t128,118;150 -", None, ()),
    "sound_list8": ("g8_extra", "700 -;6 t128,118;60 -;6 t128,118;150 -", None, ()),
    "sound_list9": ("g9_extra", "700 -;6 t128,118;60 -;6 t128,118;150 -", None, ()),

    # Credits, Thanks, Extra Unlock & 100% Popup
    "popup": ("game_select", "700 -", "unlocked_complete", ()),
    "credits": ("g8_credits", 3600, None, ()),
    "credits9": ("g9_credits", 3600, None, ()),
    "thanks": ("g7_credits", 4200, None, ()),
    "extra_unlock": ("g7_credits", 4800, None, ()),

    # Stress saves (max names, 1-letter names, widest arc labels per game, full unlock)
    "stress_short_slot": ("g7_saveload", SAVE_LIST, "stress_short", ()),
    "stress_wide8_slot": ("g8_saveload", SAVE_LIST, "stress_wide8", ()),
    "stress_wide9_slot": ("g9_saveload", SAVE_LIST, "stress_wide9", ()),
    "stress_wide_dlg": (None, "900 -;6 t128,150;240 -;6 t66,56;60 -;6 t66,56;120 -;6 t128,125;60 -;6 t128,125;90 -;6 t128,50;60 -;6 t128,50;120 -;6 t76,116;60 -;6 t76,116;300 -", "slot_wide", ()),
    "stress_full_album": ("g7_extra", "700 -;6 t128,46;150 -", "unlocked_complete", ()),
    "stress_full_ending": ("g7_extra", "700 -;6 t128,80;60 -;6 t128,80;150 -", "unlocked_complete", ()),
    "stress_full_sound": ("g7_extra", "700 -;6 t128,118;60 -;6 t128,118;150 -", "unlocked_complete", ()),
}

# Bottom-screen dialogue box crop (x, y, w, h) on 256x384 stacked frame, zoomed 2x for readability
DIALOGUE_CROPS = {"dialogue", "dialogue8", "dialogue9", "g7_ev001", "g8_ev001", "g9_ev001", "stress_wide_dlg"}
DIALOGUE_BOX = (0, 296, 256, 88)  # full width bottom half where the dialogue box + speaker plate live


def make_stress_saves() -> None:
    saves = ROOT / "work" / "saves"
    base = saves / "load_base.dsv"
    assert base.is_file(), f"missing {base}"

    def run_edit(args: list[str]) -> None:
        subprocess.run([sys.executable, "-X", "utf8", "tools/debug/save.py", "edit", *args],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

    # Game 7 wide (Kula arc EV226 -> logical id 0x13C) & corrupt
    run_edit([str(base), str(saves / "slot_wide.dsv"), "--slot", "1", *WIDE.split(),
              "--set", "14=3C010000", "--set", "1C=01", "--set", "46=0000"])
    run_edit([str(base), str(saves / "slot_corrupt.dsv"), "--slot", "1", "--corrupt"])

    # Game 7 short (1-letter names)
    run_edit([str(base), str(saves / "stress_short.dsv"), "--slot", "1",
              "--surname", "A", "--given", "B", "--set", "14=3C010000", "--set", "1C=01", "--set", "46=0000"])

    # Game 8 & Game 9 wide (clone Game 7 slot 1 into Game 8/9 slot 1 with widest arc IDs)
    for name, game_id, ev_le_hex in (
        ("stress_wide8", 8, "14010000"),  # Haruka Kamisagi arc: EV 0xB9 + 0x5B = 0x114
        ("stress_wide9", 9, "FD000000"),  # Athena Hatsushiro arc: EV 0xB6 + 0x47 = 0xFD
    ):
        raw, footer = save_mod.split(str(base))
        src_start, slot_sz = save_mod.record(7, 1)
        dst_start, _ = save_mod.record(game_id, 1)
        slot_bytes = bytearray(raw[src_start : src_start + slot_sz])
        slot_bytes[save_mod.SURNAME_OFF : save_mod.SURNAME_OFF + save_mod.SURNAME_LEN] = save_mod.encode_name("WWWWWWW")
        slot_bytes[save_mod.GIVEN_OFF : save_mod.GIVEN_OFF + save_mod.GIVEN_LEN] = save_mod.encode_name("WWWWWWW")
        slot_bytes[0x14:0x18] = bytes.fromhex(ev_le_hex)
        slot_bytes[0x1C] = 0x01
        slot_bytes[0x46:0x48] = b"\x00\x00"
        raw[dst_start : dst_start + slot_sz] = slot_bytes
        save_mod.fix(raw, dst_start, slot_sz)
        # Mark system block save presence flags safely for all games
        (saves / f"{name}.dsv").write_bytes(bytes(raw) + footer)

    # Corrupted system block CRC
    broken = bytearray((saves / "unlocked_complete.dsv").read_bytes())
    broken[0x44] ^= 0x5A
    (saves / "sys_corrupt.dsv").write_bytes(broken)


def run_one(rom: str, out: Path, name: str, resume: bool) -> str:
    rom_p = Path(rom)
    png = out / f"{name}.png"
    if resume and png.is_file() and png.stat().st_mtime >= rom_p.stat().st_mtime:
        return f"{name}: cached"

    scene, route, save_name, more = SCENES[name]
    d = out / name
    cmd = [sys.executable, "-X", "utf8", EMU, rom, "--out", str(d), "--shot-every", "0", "--stall", "300", *more]
    if scene:
        cmd += ["--script", "tools/debug/warp.lua", "--var", f"SCENE='{scene}'"]
    if save_name:
        cmd += ["--sav", f"work/saves/{save_name}.dsv"]
    cmd += ["--frames", str(route)] if isinstance(route, int) else ["--route-str", route]

    for attempt in (1, 2):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
        with (d / "run.txt").open("w", encoding="utf-8") as log:
            try:
                code = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=240).returncode
            except subprocess.TimeoutExpired:
                code = 124
        if code == 0 and (d / "final.png").is_file():
            shutil.copy2(d / "final.png", png)
            if name in DIALOGUE_CROPS:
                img = Image.open(png)
                x, y, w, h = DIALOGUE_BOX
                crop = img.crop((x, y, x + w, y + h)).resize((w * 2, h * 2), Image.Resampling.NEAREST)
                crop.save(out / f"{name}_box.png")
            return f"{name}: ok" + (f" (retry)" if attempt == 2 else "")
    return f"{name}: FAILED {code}"


def main(argv: list[str]) -> int:
    jobs = 4
    resume = False
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--jobs":
            jobs = int(argv[i + 1]); i += 2
        elif argv[i] == "--resume":
            resume = True; i += 1
        else:
            args.append(argv[i]); i += 1
    if len(args) < 2:
        print(__doc__)
        return 2
    rom, out_dir, *want = args
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    make_stress_saves()
    names = [n for n in SCENES if not want or any(n == w or n.startswith(w) for w in want)]
    print(f"tour: {len(names)} scenes -> {out} (rom={rom}, jobs={jobs})", flush=True)
    with ThreadPoolExecutor(jobs) as ex:
        results = list(ex.map(lambda n: run_one(rom, out, n, resume), names))
    for r in results:
        print(r, flush=True)
    fails = [r for r in results if "FAILED" in r]
    if fails:
        print(f"{len(fails)} failed")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
