"""Extract all Days of Memories 3 text (.sbd scripts + ARM9 tables) into script/.

Never clobbers existing JSON files without --force so completed translations stay safe.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import sbd  # noqa: E402
from tbl import Table  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories 3 (Japan).nds"
SCRIPT_DIR = ROOT / "script"
TBL_SBD = ROOT / "tbl" / "jp_sbd.tbl"
TBL_ARM9 = ROOT / "tbl" / "jp_arm9.tbl"
ARM9_BASE = 0x02000000


def walk_fnt(folder, prefix: str = "") -> list[tuple[str, int]]:
    items: list[tuple[str, int]] = []
    fid = folder.firstID
    for name in folder.files:
        items.append((f"{prefix}{name}", fid))
        fid += 1
    for subname, sub in folder.folders:
        items.extend(walk_fnt(sub, f"{prefix}{subname}/"))
    return items


def _cstr(buf: bytes, addr: int) -> bytes:
    off = addr - ARM9_BASE
    end = buf.find(b"\x00", off)
    if end == -1:
        raise ValueError(f"unterminated ARM9 string at {addr:#x}")
    return buf[off:end]


def _find_u32_refs(buf: bytes, target: int) -> list[str]:
    needle = struct.pack("<I", target)
    refs: list[str] = []
    for off in range(0, len(buf) - 3, 4):
        if buf[off : off + 4] == needle:
            refs.append(f"0x{ARM9_BASE + off:08X}")
    return refs


def _write_json(path: Path, data, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return True


def _decode_arm9(tbl: Table, raw: bytes) -> str:
    if not raw:
        return ""
    text, used = tbl.decode(raw, length=len(raw))
    assert used == len(raw)
    return text


def _extract_ptr_table(
    arm9: bytes,
    tbl: Table,
    id_prefix: str,
    tbl_addr: int,
    count: int,
    group: str,
    status: str = "todo",
    notes: str = "",
) -> list[dict]:
    entries: list[dict] = []
    for i in range(count):
        slot = tbl_addr + i * 4
        target = struct.unpack_from("<I", arm9, slot - ARM9_BASE)[0]
        if target == 0:
            raise ValueError(f"NULL pointer in {id_prefix} at {slot:#x}")
        raw = _cstr(arm9, target)
        entry_status = "data" if not raw else status
        entries.append(
            {
                "id": f"{id_prefix}/{i:03d}",
                "ptr": [f"0x{slot:08X}"],
                "off": f"0x{target:08X}",
                "raw_len": len(raw),
                "group": group,
                "jp": _decode_arm9(tbl, raw),
                "en": "",
                "status": entry_status,
                "notes": notes if not raw else "",
            }
        )
    return entries


# Standalone ARM9 string definitions: (id, addr, group, status, notes)
ARM9_STANDALONE_STRINGS: list[tuple[str, int, str, str, str]] = [
    # Default protagonist names (6 strings; literal pools found by full ARM9 scan)
    ("protag/7/surname", 0x020392E8, "protagonist", "todo", "Game 7 default surname (Sendou); 8-byte RAM buf 0x02246398"),
    ("protag/7/given", 0x020392E4, "protagonist", "todo", "Game 7 default given name (Aoi); 8-byte RAM buf 0x022463A0"),
    ("protag/8/surname", 0x020392BC, "protagonist", "todo", "Game 8 default surname (Suou)"),
    ("protag/8/given", 0x020392B4, "protagonist", "todo", "Game 8 default given name (Junpei)"),
    ("protag/9/surname", 0x02039B20, "protagonist", "todo", "Game 9 default surname (Kousaka)"),
    ("protag/9/given", 0x02039B18, "protagonist", "todo", "Game 9 default given name (Atsushi)"),
]

ARM9_UI_STRINGS: list[tuple[str, int, str, str, str]] = [
    # Complete / Special Scenario unlock popup
    ("ui/complete/000", 0x0203BB08, "ui_popup", "todo", "100% Complete popup line 1"),
    ("ui/complete/001", 0x0203BB18, "ui_popup", "todo", "100% Complete popup line 2"),
    ("ui/complete/002", 0x0203BB30, "ui_popup", "todo", "100% Complete popup line 3"),
    ("ui/complete/003", 0x0203BB48, "ui_popup", "todo", "100% Complete popup line 4"),
    # Save/backup error & init messages (also referenced by ptr table 0x0203BC58)
    ("ui/save_err/000", 0x0203BC68, "ui_system", "todo", "Backup corrupt; ptr slot 0x0203BC64"),
    ("ui/save_err/001", 0x0203BCA4, "ui_system", "todo", "Initializing backup; ptr slot 0x0203BC60"),
    ("ui/save_err/002", 0x0203BCE8, "ui_system", "todo", "Read error; ptr slot 0x0203BC5C"),
    ("ui/save_err/003", 0x0203BD34, "ui_system", "todo", "Write error; ptr slot 0x0203BC58"),
    ("ui/save_init_btn", 0x0203BD90, "ui_button", "todo", "Initialize confirm button on 7/sys/subbg_03"),
    # Ending / Sound album prompts
    ("ui/album/unknown_ending", 0x0203DA5C, "ui_album", "todo", "Locked ending title placeholder"),
    ("ui/album/ending_prompt", 0x0203DA70, "ui_album", "todo", "Ending select bottom prompt"),
    ("ui/album/unknown_sound", 0x0203DA98, "ui_album", "todo", "Locked sound track placeholder"),
    ("ui/album/sound_prompt", 0x0203DAAC, "ui_album", "todo", "Sound select bottom prompt"),
    # Map move prompt & Extra unlock popup
    ("ui/map_move_prompt", 0x0203FBD8, "ui_map", "todo", "Map destination prompt"),
    ("ui/extra_unlock/000", 0x0203FC2C, "ui_popup", "todo", "Extra unlocked popup line 1"),
    ("ui/extra_unlock/001", 0x0203FC48, "ui_popup", "todo", "Extra unlocked popup line 2"),
    # Name entry & start menu
    ("ui/name/label_surname", 0x0203FC68, "ui_name", "todo", "Name entry surname tab/label"),
    ("ui/name/label_given", 0x0203FC70, "ui_name", "todo", "Name entry given-name tab/label"),
    ("ui/name/prompt_a", 0x0203FCC8, "ui_name", "todo", "Name entry prompt prefix A (original says 名字)"),
    ("ui/name/prompt_b", 0x0203FCD0, "ui_name", "todo", "Name entry prompt prefix B (original says 名字)"),
    ("ui/name/prompt_suffix", 0x0203FCD8, "ui_name", "todo", "Name entry prompt suffix"),
    ("ui/name/max_chars", 0x0203FCF0, "ui_name", "todo", "Max length notice (update if widened in Phase 5)"),
    ("ui/start_choices", 0x0203FD04, "ui_menu", "todo", "New game / continue date choice ('#' separator, %d月%d日)"),
    # Credits ending lines (already English; note original typo 'playing you!')
    ("ui/thanks/000", 0x0203FDAC, "ui_credits", "todo", "Credits closing line 1 (EN in original)"),
    ("ui/thanks/001", 0x0203FDBC, "ui_credits", "todo", "Credits closing line 2 (EN in original; typo 'playing you!')"),
    # Control code 0x11 nickname suffixes
    # Game 8 parser 0x0202A63C ({nick:xx} in EV044), then game 7 parser 0x0202AE84 (EV046)
    ("ui/nick8/000", 0x020400AC, "dialogue", "todo", "Game 8 {nick} name: Xiaolong-kun"),
    ("ui/nick8/001", 0x020400BC, "dialogue", "todo", "Game 8 {nick} name: Kamisagi-kun"),
    ("ui/nick8/002", 0x020400C8, "dialogue", "todo", "Game 8 {nick} name: Makina-kun"),
    ("ui/nick8/003", 0x020400D4, "dialogue", "todo", "Game 8 {nick} name: Sakazaki-kun"),
    ("ui/nick8/004", 0x020400E4, "dialogue", "todo", "Game 8 {nick} name: Shiranui-kun"),
    ("ui/nick7/000", 0x02040310, "dialogue", "todo", "Game 7 {nick} name: Asamiya Athena"),
    ("ui/nick7/001", 0x0204031C, "dialogue", "todo", "Game 7 {nick} name: Kula"),
    ("ui/nick7/002", 0x02040324, "dialogue", "todo", "Game 7 {nick} name: Leona"),
    ("ui/nick7/003", 0x0204032C, "dialogue", "todo", "Game 7 {nick} name: Kamisagi Misato"),
    ("ui/nick7/004", 0x02040338, "dialogue", "todo", "Game 7 {nick} name: Angel"),
    ("ui/nick7/005", 0x02040344, "dialogue", "todo", "Game 7 {nick} name: I / me"),
    # Save / load screen strings
    ("ui/saveload/load_title", 0x0204198C, "ui_saveload", "todo", "Load title/label"),
    ("ui/saveload/corrupt", 0x02041994, "ui_saveload", "todo", "Corrupt slot warning"),
    ("ui/saveload/slash", 0x020419B8, "ui_saveload", "todo", "Fullwidth slash separator"),
    ("ui/saveload/sorekara", 0x020419C0, "ui_saveload", "todo", "Slot subtitle: Sorekara (Game 8 / epilogue)"),
    ("ui/saveload/hellgate", 0x020419E4, "ui_saveload", "todo", "Slot subtitle: Hell's Gate (Special Scenario)"),
    ("ui/saveload/arc_suffix", 0x020419EC, "ui_saveload", "todo", "Slot subtitle arc suffix (hen)"),
    ("ui/saveload/load_verb", 0x020419F0, "ui_saveload", "todo", "Save/Load prompt verb: Load"),
    ("ui/saveload/save_verb", 0x020419F8, "ui_saveload", "todo", "Save/Load prompt verb: Save"),
    ("ui/saveload/select_file", 0x02041A00, "ui_saveload", "todo", "Save/Load bottom prompt suffix"),
]

# Standalone built-in debug menu strings (kept JP; marked status='data')
ARM9_DEBUG_STANDALONE: list[tuple[str, int, str]] = [
    ("dbg_ui/000", 0x02042160, "Debug menu footer: A confirm"),
    ("dbg_ui/001", 0x0204216C, "Debug menu footer: SELECT exit"),
    ("dbg_ui/002", 0x020421B8, "Debug menu var footer: arrows/XY"),
    ("dbg_ui/003", 0x020421D8, "Debug menu var footer: SELECT/B"),
    ("dbg_ui/004", 0x02042208, "Debug menu affection format"),
    ("dbg_ui/005", 0x0204221C, "Debug menu flag footer: arrows/LR"),
    ("dbg_ui/006", 0x02042240, "Debug menu flag footer: SELECT/B"),
]

# Table definitions: (filename, id_prefix, tbl_addr, count, group, notes)
ARM9_PTR_TABLES: list[tuple[str, str, int, int, str, str]] = [
    # Games 7 and 8 sit in the reverse order in ARM9 (loaders 0x02016794 / 0x020168B0, Extra and credits vtables).
    ("speakers_7.json", "spk7", 0x0203D1FC, 55, "speaker", "Game 7 speaker names (0..53 + empty slot 54)"),
    ("speakers_8.json", "spk8", 0x0203CEA4, 89, "speaker", "Game 8 speaker names (0..87 + empty slot 88)"),
    ("speakers_9.json", "spk9", 0x0204113C, 78, "speaker", "Game 9 speaker names (0..76 + empty slot 77)"),
    ("profiles_7.json", "prof7", 0x0203D8D0, 8, "profile", "Game 7 heroine profiles (0..6 + empty slot 7)"),
    ("profiles_8.json", "prof8", 0x0203D5A8, 8, "profile", "Game 8 heroine profiles (0..5 + empty slots 6..7)"),
    ("profiles_9.json", "prof9", 0x020408A8, 10, "profile", "Game 9 heroine profiles (0..8 + empty slot 9)"),
    ("titles_7.json", "tit7", 0x0203D8F0, 25, "title_list", "Game 7 ending + sound track titles"),
    ("titles_8.json", "tit8", 0x0203D5C8, 25, "title_list", "Game 8 ending + sound track titles"),
    ("titles_9.json", "tit9", 0x020408D0, 27, "title_list", "Game 9 ending + sound track titles"),
    ("credits_nds.json", "cred_nds", 0x0203DEA0, 7, "credits", "Nintendo DS staff credits"),
    ("credits_7.json", "cred7", 0x0204010C, 9, "credits", "Game 7 original staff credits"),
    ("credits_8.json", "cred8", 0x0203FE10, 9, "credits", "Game 8 original staff credits"),
    ("credits_9.json", "cred9", 0x02040348, 9, "credits", "Game 9 original staff credits"),
]


def _extract_standalone(arm9: bytes, tbl: Table, defs: list[tuple[str, int, str, str, str]]) -> list[dict]:
    entries: list[dict] = []
    for eid, addr, group, status, notes in defs:
        raw = _cstr(arm9, addr)
        entries.append(
            {
                "id": eid,
                "ptr": _find_u32_refs(arm9, addr),
                "off": f"0x{addr:08X}",
                "raw_len": len(raw),
                "group": group,
                "jp": _decode_arm9(tbl, raw),
                "en": "",
                "status": status,
                "notes": notes,
            }
        )
    return entries


def extract_all(force: bool = False) -> dict:
    check_rom.check()
    rom_bytes = ROM_PATH.read_bytes()
    rom_sha1 = hashlib.sha1(rom_bytes).hexdigest()
    rom = ndspy.rom.NintendoDSRom(rom_bytes)
    arm9 = bytes(rom.arm9)

    tbl_sbd = Table.load(TBL_SBD)
    tbl_arm9 = Table.load(TBL_ARM9)

    files = walk_fnt(rom.filenames)
    sbd_files = sorted((p, fid) for p, fid in files if p.endswith(".sbd"))

    written = 0
    skipped = 0
    sbd_entries_total = 0
    sbd_pool_bytes_total = 0

    # 1. Extract all 679 .sbd scenario files
    for path, fid in sbd_files:
        # e.g. "7/snr/EV000.sbd" -> game="7", stem="EV000"
        parts = path.split("/")
        game = parts[0]
        stem = Path(parts[-1]).stem
        raw_sbd = bytes(rom.files[fid])
        parsed = sbd.parse(raw_sbd)
        sbd_pool_bytes_total += parsed.pool_size

        entries = []
        for s in parsed.strings:
            jp, used = tbl_sbd.decode(s.raw, length=len(s.raw))
            assert used == len(s.raw)
            entries.append(
                {
                    "id": f"{game}/{stem}/{s.index:04d}",
                    "off": f"0x{s.offset:04X}",
                    "ptr": [f"0x{p:04X}" for p in s.ref_positions],
                    "raw_len": len(s.raw),
                    "op": s.op,
                    "group": f"{s.op}_{game}",
                    "jp": jp,
                    "en": "",
                    "status": "todo",
                    "notes": "",
                }
            )
        sbd_entries_total += len(entries)
        out_path = SCRIPT_DIR / "sbd" / game / f"{stem}.json"
        payload = {
            "file": path,
            "size": parsed.size,
            "code_end": f"0x{parsed.code_end:04X}",
            "pool_size": parsed.pool_size,
            "entries": entries,
        }
        if _write_json(out_path, payload, force):
            written += 1
        else:
            skipped += 1

    # 2. Extract ARM9 string tables
    arm9_dir = SCRIPT_DIR / "arm9"
    arm9_counts: dict[str, int] = {}

    protags = _extract_standalone(arm9, tbl_arm9, ARM9_STANDALONE_STRINGS)
    arm9_counts["protagonists.json"] = len(protags)
    if _write_json(arm9_dir / "protagonists.json", {"entries": protags}, force):
        written += 1
    else:
        skipped += 1

    ui_entries = _extract_standalone(arm9, tbl_arm9, ARM9_UI_STRINGS)
    # Append fullwidth digits table (0x02041964, 10 ptrs)
    ui_entries.extend(
        _extract_ptr_table(arm9, tbl_arm9, "ui/digit", 0x02041964, 10, "ui_digits", status="todo", notes="Fullwidth digit 0-9")
    )
    arm9_counts["ui.json"] = len(ui_entries)
    if _write_json(arm9_dir / "ui.json", {"entries": ui_entries}, force):
        written += 1
    else:
        skipped += 1

    for fname, id_prefix, tbl_addr, count, group, notes in ARM9_PTR_TABLES:
        entries = _extract_ptr_table(arm9, tbl_arm9, id_prefix, tbl_addr, count, group, notes=notes)
        arm9_counts[fname] = len(entries)
        if _write_json(arm9_dir / fname, {"table": f"0x{tbl_addr:08X}", "entries": entries}, force):
            written += 1
        else:
            skipped += 1

    # Non-translatable / dev-tool ARM9 data tables (explicitly marked status='data')
    data_entries: list[dict] = []
    data_entries.extend(
        _extract_ptr_table(arm9, tbl_arm9, "data/kinsoku", 0x0203DEBC, 18, "data", status="data", notes="Line-break prohibited chars")
    )
    data_entries.extend(
        _extract_ptr_table(arm9, tbl_arm9, "data/name_picker", 0x0203DDD8, 48, "data", status="data", notes="Name-entry kana/kanji picker")
    )
    data_entries.extend(
        _extract_ptr_table(arm9, tbl_arm9, "data/debug_top", 0x02041D0C, 6, "data", status="data", notes="Built-in debug menu top items")
    )
    data_entries.extend(
        _extract_ptr_table(arm9, tbl_arm9, "data/debug_var", 0x02041D28, 101, "data", status="data", notes="Built-in debug menu vars/flags")
    )
    for eid, addr, note in ARM9_DEBUG_STANDALONE:
        raw = _cstr(arm9, addr)
        data_entries.append(
            {
                "id": eid,
                "ptr": _find_u32_refs(arm9, addr),
                "off": f"0x{addr:08X}",
                "raw_len": len(raw),
                "group": "data",
                "jp": _decode_arm9(tbl_arm9, raw),
                "en": "",
                "status": "data",
                "notes": note,
            }
        )
    arm9_counts["data_tables.json"] = len(data_entries)
    if _write_json(arm9_dir / "data_tables.json", {"entries": data_entries}, force):
        written += 1
    else:
        skipped += 1

    manifest = {
        "rom_sha1": rom_sha1,
        "sbd_files": len(sbd_files),
        "sbd_entries": sbd_entries_total,
        "sbd_pool_bytes": sbd_pool_bytes_total,
        "arm9_tables": arm9_counts,
        "arm9_entries": sum(arm9_counts.values()),
    }
    _write_json(SCRIPT_DIR / "manifest.json", manifest, force=True)

    print(
        f"extracted {len(sbd_files)} .sbd files ({sbd_entries_total} entries, {sbd_pool_bytes_total:,} pool B) "
        f"+ {len(arm9_counts)} ARM9 tables ({sum(arm9_counts.values())} entries); "
        f"written={written}, skipped={skipped}"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract DoM3 script and ARM9 strings into script/")
    ap.add_argument("--force", action="store_true", help="Overwrite existing JSON files")
    args = ap.parse_args(argv)
    extract_all(force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
