"""Width gate: every text group has a measured box (docs/boxes.tsv) and every line fits it in pixels.

  python -X utf8 tools/fit.py            check the English in script/, then the marker text, then run the skill's boxes.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import font_en
import insert
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
BOXES = ROOT / "docs" / "boxes.tsv"
ROWS = {"dialogue": insert.DIALOGUE_ROWS, "save_err": 5}  # others keep the original's row count
BY_ID = [  # first match wins; anything else is its script group
    ("ui/complete/", "popup"),
    ("ui/extra_unlock/", "popup"),
    ("ui/save_err/", "save_err"),
    ("ui/save_init_btn", "confirm_word"),
    ("ui/saveload/load_title", "confirm_word"),
    ("ui/saveload/corrupt", "save_corrupt"),
    ("ui/album/unknown_", "title_list"),
    ("ui/album/", "album_prompt"),
    ("ui/map_move_prompt", "map_prompt"),
    ("ui/start_choices", "choice"),
    ("ui/thanks/", "thanks"),
    ("ui/saveload/load_verb", "file_prompt"),
    ("ui/saveload/save_verb", "file_prompt"),
    ("ui/saveload/select_file", "file_prompt"),
    ("ui/saveload/", "save_slot"),
    ("ui/name/", "name_prompt"),
    ("ui/nick", "nickname"),
]


def group_of(entry: dict) -> str:
    if entry.get("op") in ("dialogue", "choice"):
        return entry["op"]
    return next((g for pre, g in BY_ID if entry["id"].startswith(pre)), entry["group"])


def limits() -> dict[str, int]:
    rows = [r.split("\t") for r in BOXES.read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    return {r[0]: int(r[2]) for r in rows}


def rows_of(entry: dict, en: str, widths: dict[str, int], limit: int) -> list[str]:
    text = insert.as_drawn(en)
    if entry.get("op") == "dialogue":
        return font_en.wrap(text, widths, limit)
    return re.split(r"[\n#]", text.replace("%d/%d", "12/31"))


def problems(entries, text_of, widths, limit) -> list[str]:
    """One message per line that is too wide or has too many rows."""
    out = []
    for e in entries:
        en, group = text_of(e), group_of(e)
        if not en or e.get("status") == "data" or group == "ui_digits":
            continue
        rows = rows_of(e, en, widths, limit[group])
        most = ROWS.get(group, insert.as_drawn(e["jp"]).count("\n") + e["jp"].count("#") + 1)
        if len(rows) > most:
            out.append(f"{e['id']}: {len(rows)} rows, {group} takes {most}")
        for r in rows:
            if font_en.width(r, widths) > limit[group] + 1:  # the last glyph's blank column may stick out
                out.append(f"{e['id']}: {font_en.width(r, widths)} px, {group} takes {limit[group]}: {r!r}")
    return out


ARC_W = 116  # save slot, second row: from x=20 (moved left from 44 in arm_patch.py) to date x=140 minus 4 px gap
ARC_NAMES = {7: (2, 3, 4, 5, 6, 7, 13), 8: (31, 19, 20, 21, 22, 12), 9: (2, 3, 4, 5, 6, 7, 8, 9, 67)}  # ROM 0x0203A534/4BC/5C0


def arc_problems(arm9: dict[str, dict], widths: dict[str, int]) -> list[str]:
    """Heroine name + "arc" suffix, joined at runtime."""
    suffix = arm9["ui/saveload/arc_suffix"]["en"]
    names = [f"spk{g}/{i:03}" for g, ids in ARC_NAMES.items() for i in ids] + ["ui/saveload/hellgate"]
    joined = {n: arm9[n]["en"] + suffix for n in names if arm9[n]["en"]}
    return [f"{n}: arc label {t!r} is {font_en.width(t, widths)} px, the save slot takes {ARC_W}"
            for n, t in joined.items() if font_en.width(t, widths) > ARC_W]


def main() -> int:
    import marker  # it takes its widths from here

    docs, arm9 = insert.load_entries()
    entries = [e for d in docs.values() for e in d["entries"]] + list(arm9.values())
    widths, limit = font_en.load_widths(), limits()

    one_line = str.maketrans({"\n": "\\n", "\t": " "})
    text = ROOT / "work" / "text.tsv"
    text.parent.mkdir(exist_ok=True)
    text.write_text("".join(
        f"{e['id']}\t{group_of(e)}\t{insert.as_drawn(e['jp']).translate(one_line)}\t{insert.as_drawn(e['en']).translate(one_line)}\n"
        for e in entries if e.get("status") != "data" and group_of(e) != "ui_digits"), encoding="utf-8", newline="\n")
    if subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/boxes.py", str(text), str(BOXES), "--root", str(ROOT)]).returncode:
        return 1

    bad = problems(entries, lambda e: e["en"], widths, limit)
    bad += arc_problems(arm9, widths)
    bad += [f"marker {p}" for p in problems(entries, lambda e: marker.marker(e, widths), widths, limit)]
    print("\n".join(bad[:40]) or f"fit ok: {len(entries)} lines, {len(limit)} boxes")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
