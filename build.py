"""Build build/dom3_en.nds from the checked dump.

Modes:
  python -X utf8 build.py              -> Identity unpack/repack (until insertion is wired in later phases)
  python -X utf8 build.py --identity   -> Byte-identical unpack/repack of original ROM (Phase 3 check)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import ndsrom  # noqa: E402

ROM = ROOT / "rom" / "Days of Memories 3 (Japan).nds"
OUT = ROOT / "build" / "dom3_en.nds"


def build_bytes(orig: bytes, identity: bool = True) -> bytes:
    """Rebuild the NDS ROM bytes from the clean original dump.

    DoM3 has 0 overlays and 0 LZ10-compressed NitroFS files (all 2,537 files are
    standard uncompressed NitroSDK assets, .sbd scripts, or binary meta tables).
    Unpacking every file through ndspy and repacking with ndsrom.save() produces
    a byte-identical image when no edits are applied.
    """
    rom = ndspy.rom.NintendoDSRom(orig)
    rom.files = [bytes(f) for f in rom.files]
    return ndsrom.save(rom, orig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build build/dom3_en.nds")
    ap.add_argument("--out", type=Path, default=OUT, help="Output NDS path")
    ap.add_argument("--identity", action="store_true", help="Byte-identical unpack/repack of original ROM")
    args = ap.parse_args(argv)

    check_rom.check()
    orig = ROM.read_bytes()
    built = build_bytes(orig, identity=True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(built)
    rel = args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out
    print(f"built {rel} ({len(built):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
