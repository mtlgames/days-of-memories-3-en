"""Proportional English font for Days of Memories 3: patches /com/1212.NFTR in place (same size).

ASCII keeps the ROM's own glyphs (ink starts at column 0), trimmed to ink + 1 px instead of 6 px each; M W m w are
redrawn wider. Of the 63 half-width katakana codes A1..DF the script only uses A5 (a middle dot, in 21 lines that get
translated); they are one byte to the engine, so typographic punctuation and accents live there.

    python -X utf8 tools/font_en.py      regenerates tbl/en_sbd.tbl, tbl/en_arm9.tbl, tbl/vwf_widths.tsv
"""
from __future__ import annotations

import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NFTR = "com/1212.NFTR"
CELL_W = CELL_H = 11
CELL_BYTES = 16
PLGC_DATA = 0x3C
HDWC = 0x1BCAC
CMAP0 = 0x2101C  # first CMAP body (FNIF's pointer), block header 8 bytes earlier
SPACE_W = 3
DBCS_W = 12

# char -> (advance, rows top to bottom; missing rows are blank)
REDRAWN = {
    "M": (8, "#.....#/##...##/##...##/#.#.#.#/#.#.#.#/#.#.#.#/#..#..#/#..#..#/#.....#/#.....#"),
    "W": (8, "#..#..#/#..#..#/#..#..#/#..#..#/#.#.#.#/#.#.#.#/#.#.#.#/.#...#/.#...#/.#...#"),
    "m": (8, "///####.##/#..#..#/#..#..#/#..#..#/#..#..#/#..#..#/#..#..#"),
    "w": (8, "///#..#..#/#..#..#/#..#..#/#.#.#.#/#.#.#.#/.#...#/.#...#"),
}
EXTRA = [  # A1 upwards; order is part of the encoding, append only
    ("…", 8, "////////#..#..#/#..#..#"),
    ("—", 9, "/////########"),
    ("–", 6, "/////#####"),
    ("‘", 3, ".#/#/#"),
    ("’", 3, ".#/.#/#"),
    ("“", 6, ".#..#/#..#/#..#"),
    ("”", 6, ".#..#/.#..#/#..#"),
    ("♪", 8, "...##/...#.#/...#..#/...#..#/...#/...#/.###/####/.##"),
    ("♥", 8, "/.##.##/#######/#######/#######/.#####/..###/...#"),
    ("×", 6, "//#...#/.#.#/..#/.#.#/#...#"),
    ("°", 5, ".##/#..#/#..#/.##"),
    ("é", 6, "...#/..#//.###/#...#/#...#/#####/#/#...#/.###"),
    ("è", 6, ".#/..#//.###/#...#/#...#/#####/#/#...#/.###"),
    ("ê", 6, "..#/.#.#//.###/#...#/#...#/#####/#/#...#/.###"),
    ("á", 6, "...#/..#//.###/#...#/....#/.####/#...#/#...#/.####"),
    ("à", 6, ".#/..#//.###/#...#/....#/.####/#...#/#...#/.####"),
    ("í", 3, ".#/#//#/#/#/#/#/#/#"),
    ("ó", 6, "...#/..#//.###/#...#/#...#/#...#/#...#/#...#/.###"),
    ("ú", 6, "...#/..#//#...#/#...#/#...#/#...#/#...#/#...#/.####"),
    ("ü", 6, ".#.#///#...#/#...#/#...#/#...#/#...#/#...#/.####"),
    ("ñ", 6, ".##.#/#..#//####/#...#/#...#/#...#/#...#/#...#/#...#"),
    ("É", 6, "...#/..#/#####/#/#/####/#/#/#/#####"),
]
EXTRA_BASE = 0xA1


def _bits(rows: str, adv: int) -> list[str]:
    out = [r.ljust(CELL_W, ".") for r in rows.split("/")]
    assert len(out) <= CELL_H and all(len(r) == CELL_W and "#" not in r[adv - 1 :] for r in out), rows
    return out + ["." * CELL_W] * (CELL_H - len(out))


def _pack(rows: list[str]) -> bytes:
    bits = "".join(rows).replace(".", "0").replace("#", "1").ljust(CELL_BYTES * 8, "0")
    return int(bits, 2).to_bytes(CELL_BYTES, "big")


def _unpack(font: bytes, glyph: int) -> list[str]:
    raw = font[PLGC_DATA + glyph * CELL_BYTES :][:CELL_BYTES]
    bits = f"{int.from_bytes(raw, 'big'):0128b}".replace("0", ".").replace("1", "#")
    return [bits[y * CELL_W : (y + 1) * CELL_W] for y in range(CELL_H)]


def glyph_index(font: bytes, code: int) -> int:
    """Glyph number of a character code, through the font's CMAP chain."""
    pos = CMAP0
    while pos:
        first, last, kind, _, nxt = struct.unpack_from("<HHHHI", font, pos)
        body = pos + 12
        if first <= code <= last:
            if kind == 0:
                return struct.unpack_from("<H", font, body)[0] + code - first
            if kind == 1:
                g = struct.unpack_from("<H", font, body + 2 * (code - first))[0]
                if g != 0xFFFF:
                    return g
            if kind == 2:
                n = struct.unpack_from("<H", font, body)[0]
                for i in range(n):
                    c, g = struct.unpack_from("<HH", font, body + 2 + 4 * i)
                    if c == code:
                        return g
        pos = nxt
    raise KeyError(f"{code:#x} not in font")


def patch_font(orig: bytes) -> tuple[bytes, bytes]:
    """Return (patched NFTR, 256-byte advance table indexed by the single-byte character code)."""
    font = bytearray(orig)
    adv = bytearray(256)

    def put(code: int, rows: list[str], width: int) -> None:
        g = glyph_index(orig, code)
        off = PLGC_DATA + g * CELL_BYTES
        font[off : off + CELL_BYTES] = _pack(rows)
        ink = max((r.rfind("#") + 1 for r in rows), default=0)
        struct.pack_into("<bBb", font, HDWC + 16 + g * 3, 0, max(ink, 1), width)
        adv[code] = width

    for code in range(0x20, 0x7F):
        ch = chr(code)
        if ch in REDRAWN:
            w, art = REDRAWN[ch]
            put(code, _bits(art, w), w)
            continue
        rows = _unpack(orig, glyph_index(orig, code))
        cols = [x for r in rows for x, p in enumerate(r) if p == "#"]
        if not cols:
            put(code, rows, SPACE_W)
            continue
        left = min(cols)
        rows = [r[left:].ljust(CELL_W, ".") for r in rows]
        put(code, rows, max(cols) - left + 2)
    for i, (_, w, art) in enumerate(EXTRA):
        put(EXTRA_BASE + i, _bits(art, w), w)
    # A1..DF codes without a new glyph keep the original 6 px halfwidth katakana.
    for code in range(EXTRA_BASE + len(EXTRA), 0xE0):
        adv[code] = 6
    assert len(font) == len(orig)
    return bytes(font), bytes(adv)


def char_widths(adv: bytes) -> dict[str, int]:
    out = {chr(c): adv[c] for c in range(0x20, 0x7F)}
    out.update({ch: adv[EXTRA_BASE + i] for i, (ch, _, _) in enumerate(EXTRA)})
    return out


def load_widths() -> dict[str, int]:
    rows = (ROOT / "tbl" / "vwf_widths.tsv").read_text(encoding="utf-8").splitlines()
    return {k: int(v) for k, v in (r.rsplit("\t", 1) for r in rows if r)}


def width(text: str, widths: dict[str, int]) -> int:
    return sum(widths.get(c, DBCS_W) for c in text)


def wrap(text: str, widths: dict[str, int], limit: int) -> list[str]:
    """Rows as the engine hook draws them: greedy break at spaces, explicit newlines kept."""
    rows = []
    for para in text.split("\n"):
        words = para.split(" ")
        row = words[0]
        px, space = width(row, widths), width(" ", widths)
        for w in words[1:]:
            wpx = width(w, widths)
            if px + space + wpx > limit + 1:  # the last glyph's blank column may stick out
                rows.append(row)
                row, px = w, wpx
            else:
                row += " " + w
                px += space + wpx
        rows.append(row)
    return rows


def main() -> None:
    import ndspy.rom

    import check_rom

    check_rom.check()
    rom = ndspy.rom.NintendoDSRom((ROOT / "rom" / "Days of Memories 3 (Japan).nds").read_bytes())
    _, adv = patch_font(rom.getFileByName(NFTR))
    extra = [f"{EXTRA_BASE + i:02X}={ch}" for i, (ch, _, _) in enumerate(EXTRA)]
    for kind in ("sbd", "arm9"):
        jp = (ROOT / "tbl" / f"jp_{kind}.tbl").read_text(encoding="utf-8").splitlines()
        # The katakana codes the new glyphs replaced are gone; everything else still encodes for kept Japanese.
        keep = [r for r in jp if not (len(r) >= 3 and r[2] == "=" and EXTRA_BASE <= int(r[:2], 16) < EXTRA_BASE + len(EXTRA))]
        head = ["# English table: tools/font_en.py extra glyphs first, then the game's own codes. Generated, do not edit."]
        (ROOT / "tbl" / f"en_{kind}.tbl").write_text("\n".join(head + extra + keep) + "\n", encoding="utf-8", newline="\n")
    rows = [f"{c}\t{w}" for c, w in char_widths(adv).items()]
    (ROOT / "tbl" / "vwf_widths.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote en_sbd.tbl, en_arm9.tbl, vwf_widths.tsv ({len(rows)} glyphs)")


if __name__ == "__main__":
    main()
