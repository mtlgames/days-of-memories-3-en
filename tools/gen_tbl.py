"""Generate tbl/jp.tbl, tbl/jp_sbd.tbl, and tbl/jp_arm9.tbl from /com/1212.NFTR.

All 7,111 codepoints mapped in /com/1212.NFTR decode cleanly as CP932 with
zero undecodable entries and zero Unicode collisions.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories 3 (Japan).nds"
TBL_DIR = ROOT / "tbl"

SBD_CONTROLS = [
    ("0B", "{page}"),
    ("0C", "{c0C}"),
    ("0D", "{cr}"),
    ("0E", "{c0E:1}"),
    ("0F", "{surname}"),
    ("10", "{given}"),
    ("11", "{nick:1}"),
    ("12", "{c12}"),
    ("13", "{c13}"),
    ("14", "{c14}"),
    ("15", "{c15}"),
    ("16", "{c16}"),
    ("17", "{c17:3}"),
    ("18", "{c18}"),
    ("19", "{c19:1}"),
    ("1A", "{spk:1}"),
    ("1B", "{c1B}"),
]

ARM9_CONTROLS = [
    ("24630E", "{color_hi}"),
    ("24630F", "{color_norm}"),
]


def parse_nftr_codepoints(nftr: bytes) -> list[int]:
    """Return sorted Shift-JIS integer codepoints mapped in NFTR PAMC/CMAP blocks."""
    assert nftr[:4] == b"RTFN", f"unexpected NFTR magic: {nftr[:4]!r}"
    num_blocks = struct.unpack_from("<H", nftr, 0x0E)[0]
    codes: list[int] = []
    pos = 0x10
    for _ in range(num_blocks):
        sig = nftr[pos : pos + 4]
        size = struct.unpack_from("<I", nftr, pos + 4)[0]
        if sig == b"PAMC":
            first, last, typ, _nxt = struct.unpack_from("<HHII", nftr, pos + 8)
            body = pos + 20
            if typ == 0:
                base = struct.unpack_from("<H", nftr, body)[0]
                for c in range(first, last + 1):
                    _ = base
                    codes.append(c)
            elif typ == 1:
                for c in range(first, last + 1):
                    g = struct.unpack_from("<H", nftr, body + (c - first) * 2)[0]
                    if g != 0xFFFF:
                        codes.append(c)
            elif typ == 2:
                cnt = struct.unpack_from("<H", nftr, body)[0]
                for j in range(cnt):
                    c, _g = struct.unpack_from("<HH", nftr, body + 2 + j * 4)
                    codes.append(c)
            else:
                raise ValueError(f"unknown PAMC type {typ}")
        pos += size
    assert pos == len(nftr), f"NFTR length mismatch: {pos} != {len(nftr)}"
    return sorted(codes)


def build_base_entries(nftr: bytes) -> list[str]:
    codes = parse_nftr_codepoints(nftr)
    seen_unicode: dict[str, int] = {}
    lines = [
        "# Days of Memories 3 (NDS) base Shift-JIS table from /com/1212.NFTR",
        f"# {len(codes)} mapped glyphs, CP932 encoding, LF line endings.",
        "00={end}",
        "0A={nl}",
    ]
    for c in codes:
        raw = bytes([c]) if c < 0x100 else bytes([c >> 8, c & 0xFF])
        ch = raw.decode("cp932")
        if ch in seen_unicode:
            raise ValueError(f"duplicate Unicode {ch!r} for {seen_unicode[ch]:#x} and {c:#x}")
        seen_unicode[ch] = c
        val = r"\s" if ch == " " else ch
        lines.append(f"{raw.hex().upper()}={val}")
    return lines


def load_nftr_from_rom(rom_bytes: bytes | None = None) -> bytes:
    if rom_bytes is None:
        check_rom.check()
        rom_bytes = ROM_PATH.read_bytes()
    rom = ndspy.rom.NintendoDSRom(rom_bytes)
    return bytes(rom.getFileByName("com/1212.NFTR"))


def write_tables(rom_bytes: bytes | None = None) -> None:
    nftr = load_nftr_from_rom(rom_bytes)
    base_lines = build_base_entries(nftr)
    TBL_DIR.mkdir(parents=True, exist_ok=True)

    (TBL_DIR / "jp.tbl").write_text("\n".join(base_lines) + "\n", encoding="utf-8", newline="\n")

    sbd_lines = [
        "# Days of Memories 3 .sbd scenario table (base NFTR Shift-JIS + .sbd VM text controls)",
        "# Note: 0x1B precedes quotes/lines; keeping it as {c1B} leaves '「'/'『' visible in jp.",
    ] + [f"{k}={v}" for k, v in SBD_CONTROLS] + base_lines[2:]
    (TBL_DIR / "jp_sbd.tbl").write_text("\n".join(sbd_lines) + "\n", encoding="utf-8", newline="\n")

    arm9_lines = [
        "# Days of Memories 3 ARM9 string table (base NFTR Shift-JIS + credits color codes)",
    ] + [f"{k}={v}" for k, v in ARM9_CONTROLS] + base_lines[2:]
    (TBL_DIR / "jp_arm9.tbl").write_text("\n".join(arm9_lines) + "\n", encoding="utf-8", newline="\n")

    print(
        f"wrote tbl/jp.tbl ({len(base_lines) - 2} entries), "
        f"tbl/jp_sbd.tbl ({len(sbd_lines) - 2} entries), "
        f"tbl/jp_arm9.tbl ({len(arm9_lines) - 1} entries)"
    )


def main() -> int:
    write_tables()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
