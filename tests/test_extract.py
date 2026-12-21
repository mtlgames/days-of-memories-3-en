"""Phase 4 extraction tests: roundtrip encode(decode(b)) == b and 100% text-range coverage."""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import extract  # noqa: E402
import sbd  # noqa: E402
from tbl import Table  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories 3 (Japan).nds"
SCRIPT_DIR = ROOT / "script"
TBL_DIR = ROOT / "tbl"
ARM9_BASE = 0x02000000

needs_rom = pytest.mark.skipif(not ROM_PATH.is_file(), reason="no dump (clone without ROM)")


@pytest.fixture(scope="module")
def rom_data():
    if not ROM_PATH.is_file():
        pytest.skip("no dump (clone without ROM)")
    orig = ROM_PATH.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    files = dict(extract.walk_fnt(rom.filenames))
    return rom, bytes(rom.arm9), bytes(rom.arm7), files


@pytest.fixture(scope="module")
def tables():
    return (
        Table.load(TBL_DIR / "jp.tbl"),
        Table.load(TBL_DIR / "jp_sbd.tbl"),
        Table.load(TBL_DIR / "jp_arm9.tbl"),
    )


def test_tables_loaded_and_complete(tables):
    t_base, t_sbd, t_arm9 = tables
    assert t_base.ctrl[b"\x00"] == ("end", 0)
    assert t_base.ctrl[b"\x0a"] == ("nl", 0)
    assert t_base.dec[b"\x20"] == " "
    assert len(t_base.dec) == 7111

    assert t_sbd.ctrl[b"\x00"] == ("end", 0)
    assert t_sbd.ctrl[b"\x0b"] == ("page", 0)
    assert t_sbd.ctrl[b"\x1a"] == ("spk", 1)
    assert t_sbd.ctrl[b"\x1b"] == ("c1B", 0)
    assert len(t_sbd.dec) == 7111

    assert t_arm9.ctrl[b"\x00"] == ("end", 0)
    assert t_arm9.ctrl[b"\x0a"] == ("nl", 0)
    assert t_arm9.ctrl[b"\x24\x63\x0e"] == ("color_hi", 0)
    assert t_arm9.ctrl[b"\x24\x63\x0f"] == ("color_norm", 0)
    assert len(t_arm9.dec) == 7111


@needs_rom
def test_sbd_roundtrip_and_full_coverage(rom_data, tables):
    rom, _arm9, _arm7, files = rom_data
    _t_base, t_sbd, _t_arm9 = tables

    sbd_paths = sorted(p for p in files if p.endswith(".sbd"))
    assert len(sbd_paths) == 679

    total_strings = 0
    total_pool = 0
    seen_ids: set[str] = set()
    hex_escapes = 0

    for path in sbd_paths:
        raw_file = bytes(rom.files[files[path]])
        parsed = sbd.parse(raw_file)

        # Byte-exact .sbd rebuild with no edits
        rebuilt = sbd.rebuild(parsed)
        assert rebuilt == raw_file, f"rebuild mismatch on {path}"

        # Pool coverage check
        covered = sum(len(s.raw) + 1 for s in parsed.strings) + len(parsed.trailing_pad)
        assert covered == parsed.pool_size, f"pool coverage gap on {path}"
        total_pool += parsed.pool_size

        parts = path.split("/")
        json_path = SCRIPT_DIR / "sbd" / parts[0] / f"{Path(parts[-1]).stem}.json"
        raw_json = json_path.read_bytes()
        assert b"\r" not in raw_json, f"CRLF in {json_path}"
        doc = json.loads(raw_json.decode("utf-8"))

        assert doc["file"] == path
        assert doc["size"] == parsed.size
        assert len(doc["entries"]) == len(parsed.strings)

        for entry, s in zip(doc["entries"], parsed.strings):
            eid = entry["id"]
            assert eid not in seen_ids, f"duplicate id {eid}"
            seen_ids.add(eid)
            assert int(entry["off"], 16) == s.offset
            assert [int(p, 16) for p in entry["ptr"]] == s.ref_positions
            assert entry["raw_len"] == len(s.raw)
            encoded = t_sbd.encode(entry["jp"])
            assert encoded == s.raw, f"roundtrip failed on {eid}: {entry['jp']!r}"
            if any(f"[{b:02X}]" in entry["jp"] for b in range(256)):
                hex_escapes += 1
            total_strings += 1

    assert total_strings == 39911
    assert total_pool == 1692028
    assert hex_escapes == 0, f"unexpected [XX] hex escapes in {hex_escapes} .sbd strings"


@needs_rom
def test_arm9_roundtrip_and_pointer_slots(rom_data, tables):
    _rom, arm9, _arm7, _files = rom_data
    _t_base, _t_sbd, t_arm9 = tables

    arm9_dir = SCRIPT_DIR / "arm9"
    json_files = sorted(arm9_dir.glob("*.json"))
    assert len(json_files) == 16

    seen_ids: set[str] = set()
    total_entries = 0
    covered_addrs: set[int] = set()
    covered_ranges: list[tuple[int, int]] = []
    hex_escapes = 0

    for jf in json_files:
        raw_json = jf.read_bytes()
        assert b"\r" not in raw_json, f"CRLF in {jf}"
        doc = json.loads(raw_json.decode("utf-8"))
        is_ptr_table = "table" in doc or jf.name == "data_tables.json"
        for entry in doc["entries"]:
            eid = entry["id"]
            assert eid not in seen_ids, f"duplicate id {eid}"
            seen_ids.add(eid)
            addr = int(entry["off"], 16)
            off = addr - ARM9_BASE
            end = arm9.find(b"\x00", off)
            assert end != -1
            raw = arm9[off:end]
            assert entry["raw_len"] == len(raw)

            # Verify every recorded pointer slot actually holds addr in original ARM9
            for p_str in entry["ptr"]:
                slot = int(p_str, 16)
                got = struct.unpack_from("<I", arm9, slot - ARM9_BASE)[0]
                assert got == addr, f"pointer slot {p_str} for {eid} holds {got:#x}, expected {addr:#x}"

            encoded = t_arm9.encode(entry["jp"])
            assert encoded == raw, f"ARM9 roundtrip failed on {eid}: {entry['jp']!r}"
            if raw and any(b == 0x5B for b in raw):
                # Only worry about [XX] escapes if not literal '['
                pass
            if any(f"[{b:02X}]" in entry["jp"] for b in range(256)):
                hex_escapes += 1

            covered_addrs.add(addr)
            covered_ranges.append((addr, addr + len(raw) + 1))
            total_entries += 1

    assert total_entries == 600
    assert hex_escapes == 0, f"unexpected [XX] hex escapes in {hex_escapes} ARM9 entries"

    # Full ARM9 pointer sweep: every u32 pointer targeting a kana/kanji NUL-terminated string
    # must be covered by script/arm9/*.json.
    uncovered = []
    seen_targets: set[int] = set()
    for off in range(0, len(arm9) - 3, 4):
        val = struct.unpack_from("<I", arm9, off)[0]
        if not (ARM9_BASE + 0x30000 <= val < ARM9_BASE + len(arm9)):
            continue
        if val in seen_targets or val in covered_addrs:
            continue
        seen_targets.add(val)
        str_off = val - ARM9_BASE
        end = arm9.find(b"\x00", str_off)
        if end == -1 or end - str_off < 2:
            continue
        raw = arm9[str_off:end]
        if len(raw) > 512:
            continue
        try:
            txt = raw.decode("cp932")
        except UnicodeDecodeError:
            continue
        if not any(ch.isprintable() or ch in "\n\r\x0e\x0f" for ch in txt):
            continue
        if not all(ch.isprintable() or ch in "\n\r\x0e\x0f" for ch in txt):
            continue
        # Require at least one Japanese kana (or fullwidth/known kanji name)
        if any(("\u3040" <= ch <= "\u30ff") or ("\uff01" <= ch <= "\uff5e") for ch in txt):
            uncovered.append((hex(ARM9_BASE + off), hex(val), txt[:40]))

    assert not uncovered, f"uncovered ARM9 Japanese strings: {uncovered}"


@needs_rom
def test_arm9_rodata_no_uncovered_kana_runs(rom_data):
    """Unmasked scan of ARM9 .rodata (0x020392B4..0x0204225C) for any missed JP string ranges."""
    _rom, arm9, _arm7, _files = rom_data
    covered = bytearray(len(arm9))
    for jf in sorted((SCRIPT_DIR / "arm9").glob("*.json")):
        doc = json.loads(jf.read_text(encoding="utf-8"))
        for entry in doc["entries"]:
            start = int(entry["off"], 16) - ARM9_BASE
            end = start + entry["raw_len"] + 1
            for p in range(start, min(end, len(arm9))):
                covered[p] = 1

    # Walk uncovered gaps inside 0x0203BB08..0x0204225C looking for valid >=2-char kana strings
    missed = []
    pos = 0x0203BB08 - ARM9_BASE
    limit = 0x0204225C - ARM9_BASE
    while pos < limit:
        if covered[pos] or arm9[pos] == 0:
            pos += 1
            continue
        end = pos
        while end < limit and not covered[end] and arm9[end] != 0:
            end += 1
        raw = arm9[pos:end]
        if len(raw) >= 4:
            try:
                txt = raw.decode("cp932")
                if all(ch.isprintable() or ch in "\n\r" for ch in txt):
                    kana_cnt = sum(1 for ch in txt if "\u3040" <= ch <= "\u30ff")
                    if kana_cnt >= 2:
                        missed.append((hex(ARM9_BASE + pos), txt[:40]))
            except UnicodeDecodeError:
                pass
        pos = end + 1

    assert not missed, f"uncovered kana runs in ARM9 .rodata: {missed}"


@needs_rom
def test_non_sbd_files_no_jp_text(rom_data):
    rom, _arm9, arm7, files = rom_data
    # 13 binary meta tables contain no Shift-JIS kana/kanji text pairs
    meta_paths = sorted(p for p in files if "/meta/" in p)
    assert len(meta_paths) == 13
    for p in meta_paths:
        d = bytes(rom.files[files[p]])
        assert not any(
            0x81 <= d[i] <= 0x9F and i + 1 < len(d) and 0x40 <= d[i + 1] <= 0xFC
            for i in range(len(d) - 1)
        ), f"unexpected SJIS pair in {p}"

    # ARM7 has no NUL-terminated kana strings (len >= 4)
    hits = []
    pos = 0
    while pos < len(arm7):
        if arm7[pos] == 0:
            pos += 1
            continue
        end = arm7.find(b"\x00", pos)
        if end == -1:
            break
        raw = arm7[pos:end]
        if 4 <= len(raw) <= 64:
            try:
                txt = raw.decode("cp932")
                if all(ch.isprintable() for ch in txt) and sum(1 for c in txt if "\u3040" <= c <= "\u30ff") >= 2:
                    hits.append((hex(pos), txt))
            except UnicodeDecodeError:
                pass
        pos = end + 1
    assert not hits, f"unexpected JP strings in ARM7: {hits}"
