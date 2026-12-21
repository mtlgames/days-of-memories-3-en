"""Group `titles` (gfx/groups.md): logo subtitles, scenario cards, Endings/Sound headers.
Reads work/gfx/orig/, writes gfx/out/ (same names). Run: python -X utf8 tools/gfx_titles.py [NAME ..]"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from letter import draw, measure  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out"
WHITE = (255, 255, 255)
SUB = {7: "Me, Her & Love in Old Kyoto", 8: "Catch Me in Windswept Kyoto!", 9: "The World's Hottest Winter"}


PAL = {}  # asset -> colours 1..255 of its palette


def load(rel):
    im = Image.open(ORIG / rel).convert("RGBA")
    p = Image.open(ORIG / (rel[:-4] + ".pal.png")).convert("RGB")
    PAL[id(im)] = sorted({p.getpixel((i % 16 * 8 + 4, i // 16 * 8 + 4)) for i in range(1, 256)})
    return im


def snap(img, col):
    """Nearest palette colour (RGB distance) of this asset."""
    return min(PAL[id(img)], key=lambda c: sum((a - b) ** 2 for a, b in zip(c, col)))


def save(img, rel):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)


def fill(img, rect, col):
    x0, y0, x1, y1 = rect  # inclusive
    col = snap(img, col)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), col + (255,))


def copy(img, rect, dx, dy):
    """Rect rebuilt from the pixels at (+dx, +dy): periodic backgrounds. Source is read from the unedited copy."""
    src = img.copy()
    x0, y0, x1, y1 = rect
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), src.getpixel((x + dx, y + dy)))


def halo(img, x, y, text, rad, col, ymin=0, **kw):
    """White glow: the text mask dilated by an ellipse (rad = (rx, ry)), as the logo's own outline."""
    from letter import mask
    pts, _, _ = mask(text, kw.get("bold", True), 1, kw.get("track", 0))
    rx, ry = rad
    off = [(dx, dy) for dx in range(-rx, rx + 1) for dy in range(-ry, ry + 1) if (dx / (rx + .5)) ** 2 + (dy / (ry + .5)) ** 2 <= 1]
    ring = {(px + dx, py + dy) for px, py in pts for dx, dy in off}
    for px, py in ring:
        if 0 <= x + px < img.width and ymin <= y + py < img.height:
            img.putpixel((x + px, y + py), tuple(col) + (255,))


def subtitle(img, text, cx, y, ink, outline, bold=True, glow=None, rad=(5, 6), track=0, ymin=0):
    """Centre text (ink top at y) on cx; optional glow colour drawn first."""
    w = measure(text, bold, 1, track)
    x = cx - w // 2
    ink, outline = snap(img, ink), snap(img, outline)
    glow = glow and snap(img, glow)
    if glow:
        halo(img, x, y, text, rad, glow, ymin, bold=bold, track=track)
    draw(img, x, y, text, ink=ink, outline=outline, shadow=None, bold=bold, track=track)
    return x, w


def logos():
    out = {}
    # game 7: white screen, dark red lettering, pink ornaments
    im = load("7_LOGO.png")
    fill(im, (60, 121, 205, 141), WHITE)
    subtitle(im, SUB[7], 131, 123, (255, 198, 222), (148, 16, 41))
    out["7_LOGO"] = im
    im = load("8_LOGO.png")
    fill(im, (77, 118, 180, 133), WHITE)
    subtitle(im, SUB[8], 125, 120, (156, 189, 231), (0, 57, 181), bold=False)
    out["8_LOGO"] = im
    im = load("9_LOGO.png")
    fill(im, (60, 119, 205, 140), WHITE)
    subtitle(im, SUB[9], 128, 122, (255, 214, 231), (231, 82, 165))
    out["9_LOGO"] = im
    return out


def cards():
    """Title-screen backdrops: the logo sits in a white glow over a checker, so erase to white and widen the glow."""
    out = {}
    im = load("com_bg_02.png")
    fill(im, (64, 112, 192, 131), WHITE)
    subtitle(im, SUB[7], 130, 115, (255, 198, 222), (148, 16, 41), glow=WHITE, ymin=112)
    out["com_bg_02"] = im
    im = load("com_bg_03.png")
    fill(im, (77, 111, 175, 127), WHITE)
    subtitle(im, SUB[8], 125, 115, (231, 247, 255), (0, 57, 181), bold=False, glow=WHITE, rad=(4, 3), track=1, ymin=111)
    out["com_bg_03"] = im
    im = load("com_bg_04.png")
    fill(im, (64, 111, 198, 131), WHITE)
    subtitle(im, SUB[9], 131, 115, (255, 214, 231), (231, 82, 165), glow=WHITE, ymin=111)
    out["com_bg_04"] = im
    return out


def rowfill(img, rect, xs=4):
    """Backgrounds made of horizontal (dithered) bands: each pixel takes the colour of its row at x = xs + x % 4."""
    x0, y0, x1, y1 = rect
    src = img.copy()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), src.getpixel((xs + x % 4, y)))


FADE_INK, FADE_OUT = (247, 231, 206), (231, 198, 181)


def faded():
    out = {}
    jobs = [("7_subbg_01", (54, 113, 186, 131), 7, 120, 115, True), ("8_subbg_02", (68, 112, 184, 127), 8, 125, 115, False),
            ("9_subbg_03", (56, 112, 190, 131), 9, 124, 115, True)]
    for name, rect, g, cx, y, bold in jobs:
        im = load(name + ".png")
        rowfill(im, rect)
        subtitle(im, SUB[g], cx, y, FADE_INK, FADE_OUT, bold=bold)
        out[name] = im
    im = load("omake_subbg_04.png")
    rowfill(im, (81, 113, 176, 127))
    out["omake_subbg_04"] = im
    return out


def tile(img, rect, src):
    """Paper texture: fill rect with the clean strip src = (x0, x1) of the same rows, repeated sideways."""
    x0, y0, x1, y1 = rect
    s0, s1 = src
    base = img.copy()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), base.getpixel((s0 + (x - x0) % (s1 - s0 + 1), y)))


def erase_header(img, rect):
    """Replace only dark header glyph pixels in rect with random clean neighbours (no rectangle seam)."""
    import random
    x0, y0, x1, y1 = rect
    px = img.load()
    W, H = img.size
    m = {(x + dx, y + dy) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
         if min(px[x, y][:3]) < 215 for dy in (-1, 0, 1) for dx in (-1, 0, 1)
         if x0 <= x + dx <= x1 and y0 <= y + dy <= y1}
    rnd = random.Random(1)
    src = img.copy().load()
    for (x, y) in sorted(m):
        r = 3
        while True:
            c = [src[a, b] for a in range(max(0, x - r), min(W - 1, x + r) + 1)
                 for b in range(max(0, y - r), min(H - 1, y + r) + 1)
                 if (a, b) not in m and src[a, b][3] and min(src[a, b][:3]) >= 215]
            if c:
                break
            r += 1
        px[x, y] = rnd.choice(c)


def paper():
    """Endings / Sound pages: ticket on speckled paper, grey header, faded-colour logo."""
    out = {}
    GREY, LABEL = (156, 148, 148), (123, 115, 90)
    logo = {1: ((189, 99, 115), (247, 198, 214), (60, 117, 200, 140), 131, 118, True),
            2: ((82, 107, 214), (173, 181, 239), (79, 114, 190, 129), 135, 116, False),
            3: ((231, 107, 173), (255, 214, 222), (68, 115, 196, 133), 131, 117, True)}
    for kind, head in (("e", "Endings"), ("s", "Sound")):
        for g in (1, 2, 3):
            name = f"com_{kind}_bg_0{g}"
            im = load(name + ".png")
            erase_header(im, (21, 12, 114, 30))
            draw(im, 24, 16, head, ink=snap(im, GREY), outline=None, shadow=None, bold=True)
            outl, ink, rect, cx, y, bold = logo[g]
            tile(im, rect, (22, 49))
            subtitle(im, SUB[6 + g + 0], cx, y, ink, outl, bold=bold)
            if kind == "e":
                copy(im, (126, 149, 205, 161), 0, 14)
                lab = "Endings Seen"
                draw(im, 163 - measure(lab, False) // 2, 150, lab, ink=snap(im, LABEL), outline=None, shadow=None, bold=False)
            out[name] = im
    return out


def minis():
    """com_obj_02: the card mini-logos have a 5 px subtitle that cannot hold the English, so it is removed.
    Card background is flat (blue-grey normal, white selected): sample it beside the logo."""
    rects = {0: (43, 45, 87, 53), 1: (43, 54, 87, 62), 2: (39, 46, 92, 52), 3: (39, 54, 92, 61),
             4: (45, 47, 89, 54), 5: (45, 55, 89, 62)}
    out = {}
    for c, rect in rects.items():
        rel = f"com_obj_02/cell_0{c}.png"
        im = Image.open(ORIG / rel).convert("RGBA")
        col = im.getpixel((20, 66 if c % 2 else 50))[:3]
        x0, y0, x1, y1 = rect
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                im.putpixel((x, y), col + (255,))
        out[rel[:-4]] = im
    return out


def ruby():
    im = load("com_bg_05.png")
    fill(im, (69, 138, 192, 156), WHITE)
    return {"com_bg_05": im}


def main(names):
    jobs = {}
    jobs.update(ruby())
    jobs.update(paper())
    jobs.update(minis())
    jobs.update(logos())
    jobs.update(cards())
    jobs.update(faded())
    for k, v in jobs.items():
        if not names or k in names:
            save(v, k + ".png")


if __name__ == "__main__":
    main(sys.argv[1:])
