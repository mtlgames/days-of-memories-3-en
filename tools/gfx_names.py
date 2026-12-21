"""Group `names` (gfx/groups.md): attract nameplates (com_a_obj_02..04) and album tabs (com_a_obj_06..08).
Reads work/gfx/orig/, writes gfx/out/ (same names). Run: python -X utf8 tools/gfx_names.py"""
import math
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from letter import draw, mask, measure  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out"

PLATES = {
    "com_a_obj_02": ["Athena Asamiya", "Angel", "Kula Diamond", "Whip", "Misato Kamisagi", "Leona", "Rimururu"],
    "com_a_obj_03": ["Xiao Lon", "Nakoruru", "Haruka Kamisagi", "Mina Majikina", "Mai Shiranui", "Yuri Sakazaki"],
    "com_a_obj_04": ["Akari Ichijo", "Athena Asamiya", "Nakoruru", "Hibiki Takane", "Hotaru Futaba", "Mai Shiranui",
                     "Rena Takita", "Rose", "Athena Hatsushiro"],
}
# tabs: two cells per name (normal, selected)
TABS = {
    "com_a_obj_06": ["Athena", "Angel", "Kula", "Whip", "Misato", "Leona", "Rimururu", "Others"],
    "com_a_obj_07": ["Xiao Lon", "Haruka", "Mai", "Mina", "Yuri", "Nakoruru", "Others", "Others"],
    "com_a_obj_08": ["Akari", "Athena", "Nakoruru", "Hibiki", "Hotaru", "Mai", "Rena", "Rose", "Others", "Hatsushiro"],
}
TX0, TX1 = 28, 70  # plate interior (x), flat colour
TY0, TY1 = 4, 26


def load(name, n):
    return Image.open(ORIG / name / f"cell_{n:02d}.png").convert("RGBA")


def save(img, rel):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)


def halo(img, x, y, text, r, col, **kw):
    pts, _, _ = mask(text, kw.get("bold", True), 1, kw.get("track", 0))
    off = [(dx, dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if dx * dx + dy * dy <= r * r + 1]
    for px, py in {(a + dx, b + dy) for a, b in pts for dx, dy in off}:
        if 0 <= x + px < img.width and 0 <= y + py < img.height:
            img.putpixel((x + px, y + py), tuple(col) + (255,))


def plate(name, n, text):
    src = load(name, n)
    lo, hi = _colours(src, [(x, y) for x in range(TX0, TX1 + 1) for y in range(TY0 + 1, TY1)])
    return src, lo, hi


def _colours(im, pts):
    c = Counter(im.getpixel(p)[:3] for p in pts)
    bg = c.most_common(1)[0][0]
    rest = c.most_common(3)[1:]
    outline, ink = rest[0][0], rest[1][0]  # outline is the thick one, ink the thin core
    return bg, (ink, outline)


def squeeze(text, bold, k):
    """Ink points of text with k of its gaps (evenly spread) 1 px tighter, and the width."""
    import itertools
    glyphs = [mask(ch, bold)[:2] for ch in text]

    def build(cut):
        parts, x = [], 0
        for i, (p, w) in enumerate(glyphs):
            parts.append({(x + a, b) for a, b in p})
            x += w + 1 - (i + 1 in cut)
        return parts, x - 1

    def touching(parts):  # ink of neighbouring letters that meets: unreadable
        return sum(1 for a, b in zip(parts, parts[1:]) for px, py in a
                   if any((px + dx, py + dy) in b for dx in (0, 1) for dy in (-1, 0, 1)))

    cut = min(itertools.combinations(range(1, len(text)), k), key=lambda c: touching(build(set(c))[0]))
    parts, w = build(set(cut))
    return set().union(*parts), w


def draw_pts(im, x, y, pts, ink, outline):
    ring = {(a + dx, b + dy) for a, b in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - pts
    for group, col in ((ring, outline), (pts, ink)):
        for a, b in group:
            im.putpixel((x + a, y + b), col + (255,))


def tab(name, n, text):
    im = load(name, n)
    bg, (ink, outline) = plate(name, n, text)[1:]
    for y in range(TY0, TY1 + 1):
        for x in range(TX0, TX1 + 1):
            im.putpixel((x, y), bg + (255,))
    cx = (TX0 + TX1) // 2 + 1
    cy = 15
    if text == "Hatsushiro":  # too long on one line even tight: two lines of small capitals
        for i, line in enumerate(("HATSU-", "SHIRO")):
            w = measure(line, small=True)
            draw(im, cx - w // 2, cy - 6 + i * 6, line, ink=ink, outline=outline, shadow=None, small=True)
        return im
    room = TX1 - TX0  # outline included, plate interior is 43 px
    for bold, kmax in ((True, 0), (True, 2), (False, 0), (False, 6)):
        for k in range(kmax + 1):
            pts, w = squeeze(text, bold, k)
            if w + 2 <= room:
                break
        else:
            continue
        break
    else:
        raise SystemExit(f"{text} too wide")
    draw_pts(im, cx - w // 2, cy - 5, pts, ink, outline)
    return im


def nameplate(name, n, text):
    src = load(name, n)
    c = Counter(p[:3] for p in src.getdata() if p[3])
    outline = c.most_common(1)[0][0]
    ink = (222, 0, 123)
    bold = True
    w = measure(text, bold)
    cw = math.ceil((w + 8) / 8) * 8
    im = Image.new("RGBA", (cw, 16), (0, 0, 0, 0))  # tight, placed 6 px down in the old 24 px cell; never the original's size
    x = (cw - w) // 2
    y = 2
    halo(im, x, y, text, 2, outline, bold=bold)
    draw(im, x, y, text, ink=ink, outline=None, shadow=None, bold=bold)
    return im, 60 - cw // 2


def main():
    for name, texts in PLATES.items():
        rows = ["# cell\tx\ty"]
        for n, t in enumerate(texts):
            im, x = nameplate(name, n, t)
            save(im, f"{name}/cell_{n:02d}.png")
            rows.append(f"{n}\t{x}\t-66")
        (OUT / name / "cells.tsv").write_text("\n".join(rows) + "\n")
    for name, texts in TABS.items():
        for i, t in enumerate(texts):
            for k in (0, 1):
                n = i * 2 + k
                save(tab(name, n, t), f"{name}/cell_{n:02d}.png")


if __name__ == "__main__":
    main()
