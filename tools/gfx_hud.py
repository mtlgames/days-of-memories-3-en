"""Group `hud` (gfx/groups.md): save/load/config sprites, confirm box, date bar, dialogue buttons.

    python -X utf8 tools/gfx_hud.py        originals (work/gfx/orig) -> gfx/out/

Rebuilds the background under each Japanese label by copying a clean neighbouring column (the art is flat across the
label), then letters the English with tools/letter.py in the colours the original used.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from letter import draw, measure  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / "work" / "gfx" / "orig"
OUT = ROOT / "gfx" / "out"

NAVY = (8, 24, 107)
WHITE = (255, 255, 255)
BROWN = (99, 66, 24)
CREAM = (247, 239, 231)
TAN = (222, 198, 173)


def load(asset, cell=None):
    p = ORIG / f"{asset}.png" if cell is None else ORIG / asset / f"cell_{cell:02d}.png"
    return Image.open(p).convert("RGBA")


def save(img, asset, cell=None):
    p = OUT / f"{asset}.png" if cell is None else OUT / asset / f"cell_{cell:02d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)


def colfill(img, x0, x1, y0, y1, src_x):
    """Paint x0..x1 x y0..y1 with column src_x (rows keep their own colour)."""
    for y in range(y0, y1 + 1):
        c = img.getpixel((src_x, y))
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), c)


def flat(img, x0, x1, y0, y1, colour):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), colour)


def shift_erase(img, x0, x1):
    """Erase columns x0..x1 of a horizontal bar by copying the clean columns one width away on each side."""
    w = x1 - x0 + 1
    mid = (x0 + x1) // 2
    src = img.copy()
    for x in range(x0, x1 + 1):
        s = x - w if x <= mid else x + w
        for y in range(img.height):
            img.putpixel((x, y), src.getpixel((s, y)))


def changed_bbox(a, b):
    xs, ys = [], []
    for y in range(a.height):
        for x in range(a.width):
            if a.getpixel((x, y)) != b.getpixel((x, y)):
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def centred(img, cx, y, text, **kw):
    w = measure(text, kw.get("bold", True), 1, kw.get("track", 0))
    draw(img, round(cx - (w - 1) / 2), y, text, **kw)


# ---------------------------------------------------------------- confirm box
def confirm_box():
    img = load("7_subbg_03")
    flat(img, 44, 206, 66, 98, WHITE + (255,))
    k = dict(ink=(0, 0, 0), bold=False)
    draw(img, 93 - measure("OK to", False), 69, "OK to", **k)
    w = measure("replace", False, 1, -1)
    draw(img, 96 + (36 - w) // 2, 69, "replace", track=-1, **k)
    draw(img, 134, 69, "this data?", **k)
    save(img, "7_subbg_03")


# ---------------------------------------------------------------- save / load / config sprites
HDR_DIM = dict(ink=CREAM, outline=(239, 214, 189))
HDR_SEL = dict(ink=BROWN)
FLD_DIM = dict(ink=CREAM, shadow=(181, 165, 148))
FLD_SEL = dict(ink=BROWN, outline=TAN)


def label(asset, cell, box, src_x, text, style, y, cx=None, bold=True, composite_rows=None):
    """Erase box (x0, x1, y0, y1) from column src_x, then letter text centred on cx (default: the old text's centre)."""
    img = load(asset, cell)
    before = img.copy()
    x0, x1, y0, y1 = box
    colfill(img, x0, x1, y0, y1, src_x)
    if cx is None:
        bx0, _, bx1, _ = changed_bbox(before, img)
        cx = (bx0 + bx1) / 2
    centred(img, cx, y, text, bold=bold, **style)
    return img


def sprites():
    A = "7_subobj_01"
    # Save / Load buttons (dim = 10, 12; normal = 11, 13)
    for cell, text, style in ((10, "Save", HDR_DIM), (11, "Save", HDR_SEL), (12, "Load", HDR_DIM), (13, "Load", HDR_SEL)):
        save(label(A, cell, (10, 117, 4, 19), 8, text, style, 6, cx=64), A, cell)
    # message speed panels: header (all of 14..19) + field (14..19 lower half)
    fields = {14: ("Normal", FLD_DIM), 15: ("Normal", FLD_SEL), 16: ("Fast", FLD_DIM), 17: ("Fast", FLD_SEL),
              18: ("Page", FLD_DIM), 19: ("Page", FLD_SEL)}
    for cell, (text, style) in fields.items():
        img = load(A, cell)
        sel = style is FLD_SEL
        colfill(img, 10, 117, 4, 19, 8)
        centred(img, 64, 6, "Text Speed", bold=True, **(HDR_SEL if sel else HDR_DIM))
        before = img.copy()
        colfill(img, 44, 112, 24, 47, 40)
        centred(img, 79, 29, text, bold=True, **style)
        del before
        save(img, A, cell)
    # field-only cells 20..25: dim then selected for Normal, Fast, Page
    for cell, text, style in ((20, "Normal", FLD_DIM), (21, "Normal", FLD_SEL), (22, "Fast", FLD_DIM),
                              (23, "Fast", FLD_SEL), (24, "Page", FLD_DIM), (25, "Page", FLD_SEL)):
        img = load(A, cell)
        colfill(img, 44, 112, 0, 23, 40)
        centred(img, 79, 5, text, bold=True, **style)
        save(img, A, cell)
    # page tabs 28..33
    for cell, text in ((28, "Page 1"), (29, "Page 1"), (30, "Page 2"), (31, "Page 2"), (32, "Page 3"), (33, "Page 3")):
        img = load(A, cell)
        face = img.getpixel((8, 8))
        flat(img, 5, 58, 4, 17, face)
        centred(img, 32, 4, text, ink=BROWN, bold=True)
        save(img, A, cell)
    # Back to Title
    img = load(A, 40)
    flat(img, 24, 112, 5, 18, img.getpixel((60, 17)))
    centred(img, 68, 6, "Back to Title", ink=BROWN, bold=True)
    save(img, A, 40)
    # Yes / No: 41 dim, 42 selected, 43 dim, 44 selected
    for cell, text, style, y in ((41, "Yes", HDR_DIM, 5), (42, "Yes", HDR_SEL, 4), (43, "No", HDR_DIM, 5), (44, "No", HDR_SEL, 4)):
        img = load(A, cell)
        flat(img, 4, 43, 3, 17,img.getpixel((40, 2)))
        centred(img, 23.5, y, text, bold=True, **style)
        save(img, A, cell)


# ---------------------------------------------------------------- date bar
def glyph_slash():
    """The '/' game 9 already has: its pixels from the first to the last navy one on each row."""
    src = load("9_obj_01", 0)
    rows = {}
    for y in range(src.height):
        xs = [x for x in range(20, 36) if src.getpixel((x, y))[3] and src.getpixel((x, y))[0] < 150]
        if xs:
            rows[y] = (min(xs), max(xs))
    x0 = min(a for a, _ in rows.values())
    x1 = max(b for _, b in rows.values())
    return {(x - x0, y): src.getpixel((x, y)) for y, (a, b) in rows.items() for x in range(a, b + 1)}, x1 - x0 + 1


def paste(img, glyph, x, y):
    for (gx, gy), c in glyph.items():
        img.putpixel((x + gx, y + gy), c)


def bars(game, spans, text_box, text_cx, slash=None):
    """Clean bars from cells 0/1 (cells 23/24 share the bar art), then the それから banners."""
    A = f"{game}_obj_01"
    g, gw = glyph_slash()
    clean = {}
    for cell in (0, 1):
        img = load(A, cell)
        for a, b in spans[cell]:
            shift_erase(img, a, b)
        clean[cell] = img.copy()
        if slash:
            paste(img, g, slash[cell] - gw // 2, 1)
            save(img, A, cell)
    for cell, base in ((23, 0), (24, 1)):
        img = load(A, cell)
        x0, x1 = text_box[cell]
        for y in range(img.height):
            for x in range(x0, x1 + 1):
                img.putpixel((x, y), clean[base].getpixel((x, y)))
        centred(img, text_cx[cell], 6, "Afterward", ink=WHITE, outline=NAVY, bold=True)
        save(img, A, cell)


BADGE_Y = (4, 15)


def weekdays(game):
    A = f"{game}_obj_01"
    names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    # The badge sits at the screen's right edge (x=235..255 on screen) and the date digits stay put, so it can only grow 5 px
    # to the right: "Sun" fits, "(Sun)" does not. Left edge unchanged.
    for i, n in enumerate(names):
        cell = 12 + i
        badge = load(A, cell).getpixel((0, 9))
        ink = (255, 173, 198) if i == 0 else WHITE
        w = measure(n, False)
        bw = max(w + 2, 16)
        img = Image.new("RGBA", (24, 16), (0, 0, 0, 0))
        for y in range(BADGE_Y[0], BADGE_Y[1] + 1):
            inset = {4: 2, 5: 1, 14: 1, 15: 2}.get(y, 0)
            for x in range(inset, bw - inset):
                img.putpixel((x, y), badge)
        draw(img, (bw - w) // 2, 5, n, ink=ink, bold=False)
        save(img, A, cell)


def loose_date_cells():
    A = "7_obj_01"
    g, gw = glyph_slash()
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ys = [y for _, y in g]  # the glyph keeps the rows it has in the bar
    paste(img, g, (16 - gw) // 2, (16 - (max(ys) - min(ys) + 1)) // 2 - min(ys))
    save(img, A, 28)
    save(Image.new("RGBA", (16, 16), (0, 0, 0, 0)), A, 29)


def hud_bars():
    bars(7, {0: [(47, 63), (89, 103)], 1: [(175, 191), (217, 231)]}, {23: (36, 100), 24: (164, 228)},
         {23: 68, 24: 196}, slash={0: 55, 1: 183})
    bars(9, {0: [(22, 33), (100, 109)], 1: [(142, 153), (220, 229)]}, {23: (38, 102), 24: (158, 222)},
         {23: 70, 24: 190})
    loose_date_cells()
    weekdays(7)
    weekdays(9)


# ---------------------------------------------------------------- dialogue buttons
def buttons(game):
    A = f"{game}_obj_02"
    spec = {1: ("Skip", 33, True), 2: ("Skip", 33, True), 3: ("Log", 33, True), 4: ("Log", 33, True),
            5: ("Config", 36, False), 6: ("Config", 36, False)}
    for cell, (text, cx, bold) in spec.items():
        img = load(A, cell)
        face = img.getpixel((30, 9))
        # neutral greys of the old text give ink (brightest common) and shadow
        from collections import Counter
        cnt = Counter(img.getpixel((x, y))[:3] for y in range(11, 23) for x in range(19, 54))
        neutral = [(c, n) for c, n in cnt.most_common() if abs(c[0] - c[1]) < 12 and abs(c[1] - c[2]) < 12 and c != (24, 24, 24)
                   and c != (16, 16, 16)]
        ink = neutral[0][0]
        shadow = sorted((c for c, _ in neutral[1:4]), key=sum)[0]
        flat(img, 19, 53, 9, 23, face)
        centred(img, cx, 11, text, ink=ink, shadow=shadow, bold=bold)
        save(img, A, cell)


if __name__ == "__main__":
    confirm_box()
    sprites()
    if "--bars" in sys.argv:  # blocked: gfx.py cannot import the date bar / Afterward cells (mixed palette rows), see the report
        hud_bars()
    else:
        weekdays(7)
        weekdays(9)
    buttons(7)
    buttons(9)
    print("hud: done")
