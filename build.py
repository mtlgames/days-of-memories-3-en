"""Build build/dom3_en.nds from the checked dump.

Modes:
  python -X utf8 build.py                     -> English build (lines without `en` stay Japanese)
  python -X utf8 build.py --marker            -> build/dom3_marker.nds: every line replaced by its id
  python -X utf8 build.py --qa ID=text ...    -> override single lines (QA only; use with --out)
  python -X utf8 build.py --identity          -> Byte-identical unpack/repack of original ROM (Phase 3 check)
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
MARKER_OUT = ROOT / "build" / "dom3_marker.nds"


def build_bytes(orig: bytes, identity: bool = False, marker: bool = False, qa: dict[str, str] | None = None) -> bytes:
    """Rebuild the NDS ROM bytes from the clean original dump.

    DoM3 has 0 overlays and 0 LZ10-compressed NitroFS files (all 2,537 files are
    standard uncompressed NitroSDK assets, .sbd scripts, or binary meta tables).
    Unpacking every file through ndspy and repacking with ndsrom.save() produces
    a byte-identical image when no edits are applied.
    """
    rom = ndspy.rom.NintendoDSRom(orig)
    rom.files = [bytes(f) for f in rom.files]
    if not identity:
        import font_en
        import gfx
        import insert
        import marker as marker_mod

        docs, arm9 = insert.load_entries()
        widths = font_en.load_widths()
        qa = qa or {}
        ids = set(arm9) | {e["id"] for d in docs.values() for e in d["entries"]}
        if set(qa) - ids:
            raise SystemExit(f"--qa: no such id {sorted(set(qa) - ids)}")

        def text_of(entry: dict) -> str:
            if entry["id"] in qa:
                return qa[entry["id"]]
            return marker_mod.marker(entry, widths) if marker else entry["en"]

        insert.insert_all(rom, docs, arm9, text_of)
        gfx.import_all(rom)
    return ndsrom.save(rom, orig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build build/dom3_en.nds")
    ap.add_argument("--out", type=Path, help="Output NDS path")
    ap.add_argument("--identity", action="store_true", help="Byte-identical unpack/repack of original ROM")
    ap.add_argument("--marker", action="store_true", help="Replace every line by its id and filler")
    ap.add_argument("--qa", action="append", default=[], metavar="ID=TEXT", help="Override one line")
    args = ap.parse_args(argv)
    out = args.out or (MARKER_OUT if args.marker else OUT)

    check_rom.check()
    orig = ROM.read_bytes()
    built = build_bytes(orig, args.identity, args.marker, dict(q.split("=", 1) for q in args.qa))

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(built)
    rel = out.resolve().relative_to(ROOT) if out.resolve().is_relative_to(ROOT) else out
    print(f"built {rel} ({len(built):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
