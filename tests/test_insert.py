"""Phase 7: insert, fit, ROM-level diff, graphics re-import, and leftover-JP checks."""
from __future__ import annotations

import struct
import subprocess
import sys
from pathlib import Path

import ndspy.rom
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import arm_patch  # noqa: E402
import build  # noqa: E402
import font_en  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import ndsrom  # noqa: E402
import sbd  # noqa: E402
from skill import SKILL  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump (clone without ROM)")
BASE = 0x02000000
BLOCK = arm_patch.BLOCK


def _header_info(data: bytes) -> dict[str, int]:
    return {
        "arm9_off": struct.unpack_from("<I", data, 0x20)[0],
        "arm9_sz": struct.unpack_from("<I", data, 0x2C)[0],
        "arm7_off": struct.unpack_from("<I", data, 0x30)[0],
        "arm7_sz": struct.unpack_from("<I", data, 0x3C)[0],
        "fnt_off": struct.unpack_from("<I", data, 0x40)[0],
        "fnt_sz": struct.unpack_from("<I", data, 0x44)[0],
        "fat_off": struct.unpack_from("<I", data, 0x48)[0],
        "fat_sz": struct.unpack_from("<I", data, 0x4C)[0],
        "ban_off": struct.unpack_from("<I", data, 0x68)[0],
        "used": struct.unpack_from("<I", data, 0x80)[0],
    }


@pytest.fixture(scope="module")
def built():
    """Build a fresh English ROM image in memory (never reads a stale build/ artifact)."""
    orig_bytes = build.ROM.read_bytes()
    orig = ndspy.rom.NintendoDSRom(orig_bytes)
    rom = ndspy.rom.NintendoDSRom(orig_bytes)
    rom.files = [bytes(f) for f in rom.files]
    docs, arm9 = insert.load_entries()
    patcher = insert.insert_all(rom, docs, arm9, lambda e: e["en"])
    gfx.import_all(rom)
    built_bytes = ndsrom.save(rom, orig_bytes)
    return orig_bytes, built_bytes, orig, ndspy.rom.NintendoDSRom(built_bytes), docs, arm9, patcher


def test_nitrofs_only_intended_files_changed(built):
    orig_bytes, built_bytes, orig, rom, docs, _, _ = built
    assert len(orig.files) == len(rom.files)
    allowed_gfx = set()
    for asset, (kind, ncgr, _, layout) in gfx.assets().items():
        done = (gfx.OUT / f"{asset}.png").exists() if kind == "bg" else bool(gfx.out_cells(asset))
        if done:
            allowed_gfx.add(ncgr)
            allowed_gfx.add(layout)
    allowed = set(docs) | {font_en.NFTR} | allowed_gfx
    changed = []
    for fid in range(len(orig.files)):
        name = orig.filenames.filenameOf(fid)
        assert rom.filenames.filenameOf(fid) == name
        if bytes(orig.files[fid]) != bytes(rom.files[fid]):
            changed.append(name)
    unexpected = sorted(set(changed) - allowed)
    assert unexpected == [], f"unexpected NitroFS files changed: {unexpected}"
    assert set(docs) <= set(changed), "some .sbd files untouched"
    assert font_en.NFTR in changed

    io, ib = _header_info(orig_bytes), _header_info(built_bytes)
    assert orig_bytes[io["arm7_off"] : io["arm7_off"] + io["arm7_sz"]] == built_bytes[ib["arm7_off"] : ib["arm7_off"] + ib["arm7_sz"]]
    assert orig_bytes[io["ban_off"] : io["ban_off"] + 0x840] == built_bytes[ib["ban_off"] : ib["ban_off"] + 0x840]
    assert set(built_bytes[ib["used"] :]) <= {0xFF}
    assert len(rom.loadArm9Overlays()) == 0
    assert len(rom.loadArm7Overlays()) == 0


def test_arm9_romdiff_writes(built, tmp_path: Path):
    _, _, orig, rom, _, _, patcher = built
    assert arm_patch.swallowed_targets(bytes(orig.arm9)) == []
    o_path = tmp_path / "orig.arm9"
    n_path = tmp_path / "built.arm9"
    w_path = tmp_path / "writes.txt"
    o_path.write_bytes(bytes(orig.arm9))
    n_path.write_bytes(bytes(rom.arm9))
    w_path.write_text(patcher.write_log(), encoding="utf-8", newline="\n")
    r = subprocess.run(
        [sys.executable, "-X", "utf8", f"{SKILL}/scripts/romdiff.py", str(o_path), str(n_path), "--writes", str(w_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_all_sbd_valid_and_under_64kb(built):
    _, _, _, rom, docs, _, _ = built
    rom_sbds = {rom.filenames.filenameOf(i) for i in range(len(rom.files)) if rom.filenames.filenameOf(i).endswith(".sbd")}
    assert rom_sbds == set(docs)
    for path in sorted(docs):
        raw = bytes(rom.getFileByName(path))
        assert len(raw) <= 0xFFFF, f"{path}: {len(raw)} bytes > 65535"
        sbd.parse(raw)


def test_all_arm9_strings_written_and_no_stale_refs(built):
    _, _, orig, rom, _, arm9, _ = built
    orig_a9 = bytes(orig.arm9)
    new_a9 = bytes(rom.arm9)
    old_bytes: dict[int, str] = {}
    for eid, e in arm9.items():
        if e["status"] == "data" or e["group"] == "ui_digits":
            continue
        assert e["en"], f"missing English for {eid}"
        old_va = int(e["off"], 16)
        for p in e["ptr"]:
            new_va = struct.unpack_from("<I", new_a9, int(p, 16) - BASE)[0]
            assert new_va != old_va, f"{eid}: slot {p} still points to old VA {old_va:#x}"
            assert new_va >= BLOCK, f"{eid}: slot {p} points to {new_va:#x} outside resident block"
        size = orig_a9.index(b"\0", old_va - BASE) + BASE - old_va
        old_bytes.update({a: eid for a in range(old_va, old_va + max(size, 1))})
    words = struct.unpack(f"<{len(new_a9) // 4}I", new_a9[: len(new_a9) // 4 * 4])
    stale = [(hex(BASE + i * 4), old_bytes[w]) for i, w in enumerate(words) if w in old_bytes]
    assert stale == [], f"stale ARM9 refs to vacated strings: {stale[:20]}"


def test_all_redrawn_graphics_in_built_rom(built):
    _, _, _, rom, _, _, _ = built
    keep_file = ROOT / "gfx/keep_jp.txt"
    keep = {ln.split("\t")[0] for ln in keep_file.read_text(encoding="utf-8").splitlines() if ln.strip()} if keep_file.exists() else set()
    get = lambda path: bytes(rom.getFileByName(path))  # noqa: E731
    for asset, (kind, ncgr, nclr, layout) in gfx.assets().items():
        if asset in keep:
            continue
        char, pal = gfx.Char(get(ncgr)), gfx.palette(get(nclr))
        if kind == "bg":
            png = gfx.OUT / f"{asset}.png"
            assert png.exists(), f"missing redrawn BG {png}"
            assert gfx.render_bg(char, pal, get(layout)).tobytes() == gfx.snapped(Image.open(png)).tobytes(), asset
        else:
            out = gfx.out_cells(asset)
            assert out, f"missing redrawn OBJ {asset}"
            cells = gfx.Cells(get(layout))
            for n, path in out.items():
                got = gfx.render_cell(cells.cells[n], cells, char, pal)
                want = gfx.snapped(Image.open(path))
                assert gfx.trim(got) == gfx.trim(want), f"{asset}/cell_{n:02}"


def test_jp_left_clean(built, tmp_path: Path):
    _, _, orig, rom, docs, arm9, _ = built
    lst, _ = struct.unpack_from("<2I", bytes(orig.arm9), arm_patch.MODULE_PARAMS - BASE)
    a9_bytes = bytes(rom.arm9)
    a9_path = tmp_path / "arm9.bin"
    a9_slots = tmp_path / "arm9_slots.txt"
    a9_path.write_bytes(a9_bytes)
    lines = []
    for e in arm9.values():
        if e["status"] == "data" or e["group"] == "ui_digits":
            continue
        for p in e["ptr"]:
            slot_off = int(p, 16) - BASE
            va = struct.unpack_from("<I", a9_bytes, slot_off)[0]
            if BASE <= va < lst:
                tgt_off = va - BASE
            else:
                tgt_off = (lst - BASE) + (va - BLOCK)
            lines.append(f"{slot_off:x} {tgt_off:x}\n")
    a9_slots.write_text("".join(lines), encoding="utf-8", newline="\n")
    r = subprocess.run(
        [sys.executable, "-X", "utf8", f"{SKILL}/scripts/jp_left.py", str(a9_path),
         "--sjis", "--dbcs", "--slots", str(a9_slots), "--kanji-runs", "--min", "2"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r.returncode == 0, r.stdout + r.stderr

    sbd_buf = bytearray()
    sbd_slots = []
    for path in sorted(docs):
        sf = sbd.parse(bytes(rom.getFileByName(path)))
        for s in sf.strings:
            off = len(sbd_buf)
            sbd_slots.append(f"{off:x} {off:x}\n")
            sbd_buf += s.raw + b"\0"
    sbd_path = tmp_path / "sbd_pools.bin"
    sbd_slots_path = tmp_path / "sbd_slots.txt"
    sbd_path.write_bytes(bytes(sbd_buf))
    sbd_slots_path.write_text("".join(sbd_slots), encoding="utf-8", newline="\n")
    r = subprocess.run(
        [sys.executable, "-X", "utf8", f"{SKILL}/scripts/jp_left.py", str(sbd_path),
         "--sjis", "--dbcs", "--slots", str(sbd_slots_path), "--kanji-runs", "--min", "2"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r.returncode == 0, r.stdout + r.stderr
