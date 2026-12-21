"""Lettering for redrawn graphics text, in the game's own font as patched by tools/font_en.py (docs/fonts.md).

    python -X utf8 tools/letter.py measure "Text" [--bold] [--scale N] [--track N]
    python -X utf8 tools/letter.py --selftest

In a group script:  from letter import draw, measure
    draw(img, x, y, "Text", ink=(r,g,b), outline=(r,g,b) or None, shadow=(r,g,b) or None, bold=True, scale=1, track=0)
x, y is the top left of the ink: capitals are 10*scale px tall, descenders end 11*scale px down (small letters start 3 px
down). bold widens every stroke 1 px to the right (+1 px per glyph); outline is a 1*scale px ring (8-neighbour);
shadow is the ink shape offset (+1,+1)*scale under the outline. Only exact palette colours: no antialiasing.
small=True uses a 5x5 capitals-and-digits face (6 px per letter), for labels no taller than 7 px.
"""
import functools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import font_en  # noqa: E402

SMALL = {  # 5 rows; drawn for this project
    "A": ".##./#..#/####/#..#/#..#", "B": "###./#..#/###./#..#/###.", "C": ".###/#.../#.../#.../.###",
    "D": "###./#..#/#..#/#..#/###.", "E": "####/#.../###./#.../####", "F": "####/#.../###./#.../#...",
    "G": ".###/#.../#.##/#..#/.###", "H": "#..#/#..#/####/#..#/#..#", "I": "#/#/#/#/#",
    "J": "..##/...#/...#/#..#/.##.", "K": "#..#/#.#./##../#.#./#..#", "L": "#.../#.../#.../#.../####",
    "M": "#...#/##.##/#.#.#/#...#/#...#", "N": "#..#/##.#/#.##/#..#/#..#", "O": ".##./#..#/#..#/#..#/.##.",
    "P": "###./#..#/###./#.../#...", "Q": ".##./#..#/#..#/#.#./.#.#", "R": "###./#..#/###./#.#./#..#",
    "S": ".###/#.../.##./...#/###.", "T": "###/.#./.#./.#./.#.", "U": "#..#/#..#/#..#/#..#/.##.",
    "V": "#.#/#.#/#.#/#.#/.#.", "W": "#...#/#...#/#.#.#/##.##/#...#", "X": "#.#/#.#/.#./#.#/#.#",
    "Y": "#.#/#.#/.#./.#./.#.", "Z": "####/...#/.##./#.../####",
    "0": ".##./#..#/#..#/#..#/.##.", "1": ".#/##/.#/.#/.#", "2": "###./...#/.##./#.../####",
    "3": "###./...#/.##./...#/###.", "4": "#..#/#..#/####/...#/...#", "5": "####/#.../###./...#/###.",
    "6": ".##./#.../###./#..#/.##.", "7": "####/...#/..#./.#../.#..", "8": ".##./#..#/.##./#..#/.##.",
    "9": ".##./#..#/.###/...#/.##.", "'": "#/#/././.", ".": "././././#", "-": "../../##/../..",
    "!": "#/#/#/./#", "?": "##./..#/.#./.../.#.", "/": "..#/..#/.#./#../#..", "&": ".#../#.#./.#../#.#./.#.#", " ": "../../../../..",
}


@functools.cache
def glyphs():
    import ndspy.rom

    root = Path(__file__).resolve().parents[1]
    rom = ndspy.rom.NintendoDSRom((root / "rom" / "Days of Memories 3 (Japan).nds").read_bytes())
    font, adv = font_en.patch_font(rom.getFileByName(font_en.NFTR))
    out = {chr(c): (adv[c], font_en._unpack(font, font_en.glyph_index(font, c))) for c in range(0x20, 0x7F)}
    for i, (ch, _, _) in enumerate(font_en.EXTRA):
        code = font_en.EXTRA_BASE + i
        out[ch] = (adv[code], font_en._unpack(font, font_en.glyph_index(font, code)))
    return out


def mask(text, bold=False, scale=1, track=0, small=False):
    """(set of (x, y) ink pixels, width, height)."""
    pts, x = set(), 0
    for ch in text:
        if small:
            rows = SMALL[ch.upper()].split("/")
            adv = max(map(len, rows)) + 1
        else:
            adv, rows = glyphs()[ch]
        for y, row in enumerate(rows):
            for cx, c in enumerate(row):
                if c == "#":
                    pts.add((x + cx, y))
                    if bold:
                        pts.add((x + cx + 1, y))
        x += adv + bool(bold) + track
    width = x - 1 - track if text else 0  # drop the last glyph's side bearing
    if scale > 1:
        pts = {(px * scale + i, py * scale + j) for px, py in pts for i in range(scale) for j in range(scale)}
    return pts, width * scale, (5 if small else 11) * scale


def measure(text, bold=False, scale=1, track=0, small=False):
    return mask(text, bold, scale, track, small)[1]


def draw(img, x, y, text, ink, outline=None, shadow=None, bold=True, scale=1, track=0, small=False):
    pts, w, _ = mask(text, bold, scale, track, small)
    W, H = img.size
    ring = set()
    if outline is not None:
        r = range(-scale, scale + 1)
        ring = {(px + dx, py + dy) for px, py in pts for dx in r for dy in r} - pts
    under = {(px + scale, py + scale) for px, py in pts | ring} - pts - ring if shadow is not None else set()
    for group, colour in ((under, shadow), (ring, outline), (pts, ink)):
        for px, py in group:
            if not (0 <= x + px < W and 0 <= y + py < H):
                if group is pts:
                    raise ValueError(f"{text!r} leaves the {W}x{H} image at {x + px},{y + py}")
                continue
            img.putpixel((x + px, y + py), tuple(colour) + (255,) * (img.mode == "RGBA" and len(colour) == 3))
    return w


def selftest():
    from PIL import Image

    assert measure("AA", bold=True) == 2 * measure("A", bold=True) + 1
    assert measure("Hi", scale=2) == 2 * measure("Hi")
    assert all(len(r.split("/")) == 5 and len({len(x) for x in r.split("/")}) == 1 for r in SMALL.values()), [
        k for k, r in SMALL.items() if len(r.split("/")) != 5 or len({len(x) for x in r.split("/")}) != 1]
    img = Image.new("RGBA", (40, 20))
    draw(img, 2, 2, "Hi", (255, 255, 255), outline=(0, 0, 255))
    assert {c for _, c in img.getcolors()} == {(0, 0, 0, 0), (255, 255, 255, 255), (0, 0, 255, 255)}
    print("letter selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        selftest()
    elif a[:1] == ["measure"]:
        num = lambda f, d: int(a[a.index(f) + 1]) if f in a else d  # noqa: E731
        print(measure(a[1], "--bold" in a, num("--scale", 1), num("--track", 0), "--small" in a))
    else:
        print(__doc__)
