"""Generate build/strings.tsv mapping every active English string ID to a unique hex key.

Key encoding:
  - .sbd strings (39,911): (game_id << 28) | (logical_ev_id << 16) | sbd_byte_offset
    where game_id is 0=G7, 1=G8, 2=G9, logical_ev_id matches [*(0x022461BC) + 0x1C],
    and sbd_byte_offset matches r1 at the text-preparation hook (0x0202A65C/AEA4/B6FC).
  - ARM9 active strings (403): repointed resident RAM VA from the built ARM9 (>= 0x02251020).
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import insert  # noqa: E402
import sbd  # noqa: E402

BASE = 0x02000000
ROM_PATH = ROOT / "build" / "dom3_en.nds"
OUT_PATH = ROOT / "build" / "strings.tsv"


def ev_to_id(game: int, ev: int) -> int:
    if game == 0:
        lid = ev + 0x5B
        for gap in (0xC5, 0xEA, 0xF7, 0xFA):
            if ev >= gap:
                lid -= 1
        return lid
    if game == 1:
        lid = ev + 0x5B
        if ev >= 0xCB:
            lid -= 1
        return lid
    return ev + 0x47


def main() -> int:
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROM_PATH))
    docs, arm9 = insert.load_entries()
    a9 = bytes(rom.arm9)
    lines = ["# id\thex_key"]

    for path in sorted(docs):
        # e.g. "7/snr/EV000.sbd"
        parts = path.split("/")
        game = int(parts[0]) - 7
        ev = int(parts[2][2:5])
        lid = ev_to_id(game, ev)
        parsed = sbd.parse(bytes(rom.getFileByName(path)))
        doc = docs[path]
        assert len(parsed.strings) == len(doc["entries"]), f"{path}: count mismatch"
        for e, st in zip(doc["entries"], parsed.strings):
            if e.get("status") == "data":
                continue
            key = (game << 28) | (lid << 16) | st.offset
            lines.append(f"{e['id']}\t{key:08X}")

    for eid, e in sorted(arm9.items()):
        if e.get("status") == "data" or e.get("group") == "ui_digits":
            continue
        slot = int(e["ptr"][0], 16)
        va = struct.unpack_from("<I", a9, slot - BASE)[0]
        lines.append(f"{eid}\t{va:08X}")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT_PATH} ({len(lines) - 1} entries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
