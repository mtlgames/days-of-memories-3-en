"""Group `menus` (gfx/groups.md): title/extra buttons, name-entry card + tabs + buttons, album profile card.
Reads work/gfx/orig/, writes gfx/out/ (same names). Run: python -X utf8 tools/gfx_menus.py"""
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from letter import draw, measure  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out"

BLACK, WHITE = (0, 0, 0), (255, 255, 255)
CRIMSON = (231, 24, 99)


def load(rel):
    return Image.open(ORIG / rel).convert("RGBA")


def save(img, rel):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)


def erase(img, rect, text, seed=1, grow=1, within=False):
    """Replace every pixel in rect whose colour is in `text` (dilated by `grow`) by a random clean neighbour
    pixel (keeps the local speckle of the texture)."""
    x0, y0, x1, y1 = rect
    is_text = text if callable(text) else text.__contains__
    px = img.load()
    W, H = img.size
    m = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if is_text(px[x, y][:3]):
                for dy in range(-grow, grow + 1):
                    for dx in range(-grow, grow + 1):
                        if x0 <= x + dx <= x1 and y0 <= y + dy <= y1:
                            m.add((x + dx, y + dy))
    lx0, ly0, lx1, ly1 = rect if within else (0, 0, W - 1, H - 1)
    rnd = random.Random(seed)
    src = img.copy().load()
    for (x, y) in sorted(m):
        r = 3
        while True:
            c = [src[a, b] for a in range(max(lx0, x - r), min(lx1, x + r) + 1) for b in range(max(ly0, y - r), min(ly1, y + r) + 1)
                 if (a, b) not in m and src[a, b][3] and not is_text(src[a, b][:3])]
            if c:
                break
            r += 1
        px[x, y] = rnd.choice(c)


def bgset(img, rows, xs):
    return {img.getpixel((x, y))[:3] for y in rows for x in xs}


def centred(img, text, cx, cy, ink, outline, shadow=None, bold=True, **kw):
    w = measure(text, bold, **{k: v for k, v in kw.items() if k in ("track", "small")})
    draw(img, cx - w // 2, cy - 5, text, ink, outline, shadow, bold, **kw)


# ---------------------------------------------------------------- title / extra buttons
# state -> (ink, outline); sprite state 0 normal, 1 disabled (com_obj_01 only), 2 selected
STATE = {"n": (BLACK, WHITE), "d": ((156, 156, 156), None), "s": (WHITE, CRIMSON)}


TEXT = {  # colours of the Japanese glyphs (ink, outline, antialias) per state
    "n": {(255, 255, 255), (0, 0, 0), (82, 82, 82), (156, 156, 156), (247, 247, 247)},
    "d": {(156, 156, 156)},
    "s": {(255, 255, 255), (231, 24, 99), (239, 74, 132), (239, 123, 148), (231, 156, 173), (247, 206, 214),
          (231, 49, 107), (247, 99, 140), (255, 231, 239), (181, 0, 41)},
}


def button(rel, text, st):
    img = load(rel)
    erase(img, (22, 1, 122, 21), TEXT[st])
    ink, ol = STATE[st]
    centred(img, text, 72, 12, ink, ol)
    save(img, rel)


def buttons():
    for first, text in ((0, "New Game"), (3, "Continue"), (6, "Load Game"), (9, "Extra")):
        for i, st in enumerate("nds"):
            button(f"com_obj_01/cell_{first + i:02d}.png", text, st)
    for first, text in ((0, "Album"), (2, "Endings"), (4, "Sound")):
        for i, st in enumerate("ns"):
            button(f"com_obj_06/cell_{first + i:02d}.png", text, st)


# ---------------------------------------------------------------- name-entry tabs and buttons (com_nameobj_02)
def flatfill(img, rows, xs, src_x):
    """Overwrite xs on each of rows with the pixel at src_x of the same row (row-wise uniform background)."""
    px = img.load()
    for y in rows:
        c = px[src_x, y]
        for x in xs:
            px[x, y] = c


def widen(img, w):
    out = Image.new("RGBA", (w, img.height))
    out.paste(img, (0, 0))
    for x in range(img.width, w):
        for y in range(img.height):
            out.putpixel((x, y), img.getpixel((img.width - 1, y)))
    return out


TAN, PINKT, CREAM = (255, 247, 239), (WHITE, (206, 16, 82)), ((255, 247, 239), (66, 57, 57))
BROWN, PINKB = (99, 74, 24), (WHITE, (206, 16, 82))


def tab(n, text, kind, w=None):
    rel = f"com_nameobj_02/cell_{n:02d}.png"
    img = load(rel)
    flatfill(img, range(img.height), range(8, img.width - 8), 12 if kind == "pink" else 5)
    if w:
        img = widen(img, w)
    cx = 60 if kind == "pink" else img.width // 2
    ink, ol = {"tan": (TAN, None), "pink": PINKT, "cream": CREAM}[kind]
    draw(img, cx - measure(text, False) // 2, 3, text, ink, ol, None, False)
    save(img, rel)


def pushbuttons():
    # cell, text, kind, bold, rows to clear, cell width
    for n, text, kind, bold, rows, w in (
        (8, "OK", "brown", True, range(3, 21), 56), (9, "OK", "pink", True, range(3, 21), 56),
        (10, "Default", "brown", False, range(5, 19), 48), (11, "Default", "pink", False, range(5, 19), 48),
        (12, "Erase", "brown", False, range(5, 19), 48), (13, "Erase", "pink", False, range(5, 19), 48),
    ):
        rel = f"com_nameobj_02/cell_{n:02d}.png"
        img = load(rel)
        flatfill(img, rows, range(6, w - 6), 5)
        ink, ol = (BROWN, None) if kind == "brown" else PINKB
        draw(img, (w - measure(text, bold)) // 2, 7 if w == 56 else 7, text, ink, ol, None, bold)
        save(img, rel)


def nameobj():
    tab(2, "Kana/Kanji", "tan")
    tab(3, "Kana/Kanji", "pink")
    tab(4, "Kana/Kanji", "cream")
    tab(5, "Letters & Symbols", "tan", 100)
    tab(6, "Letters & Symbols", "pink")
    tab(7, "Letters & Symbols", "cream", 100)
    pushbuttons()


# ---------------------------------------------------------------- paper cards (screens)
def dark(c):
    return min(c) < 215  # paper is >= 225 in every channel


def card_label(img, rect, text, x, y, ink, bold=False, pred=dark, within=False, **kw):
    erase(img, rect, pred, grow=1, within=within)
    draw(img, x, y, text, ink, None, None, bold, **kw)


def cards():
    img = load("com_namebg_01.png")
    card_label(img, (22, 11, 153, 31), "Enter Your Name", 24, 15, (165, 156, 156), True)
    card_label(img, (102, 46, 132, 61), "Surname", 91, 50, (49, 49, 49))
    card_label(img, (102, 77, 132, 92), "Name", 91, 81, (49, 49, 49))
    card_label(img, (22, 105, 185, 118), "This certifies that the bearer is a student", 24, 106, (165, 156, 156))
    card_label(img, (24, 120, 124, 131), "Issued: 00/00/00", 26, 121, (156, 148, 148))
    save(img, "com_namebg_01.png")

    img = load("com_a_bg_01.png")
    card_label(img, (20, 9, 84, 30), "Album", 24, 15, (156, 148, 148), True)
    for line, text in ((79, "Birthday"), (99, "Age"), (119, "Blood"), (139, "Height")):
        card_label(img, (137, line - 14, 181, line - 2), text, 137, line - 12, (99, 90, 90), False,
                   track=-1 if text == "Blood" else 0)
    # 44 px only before the values at x=183: "Blood Type" needs track -1 and a 3 px gap
    draw(img, 162, 107, "Type", (99, 90, 90), None, None, False, track=-1)
    card_label(img, (129, 148, 196, 159), "Event CGs Seen", 131, 149, (123, 115, 90), within=True,
               pred=lambda c: sum(c) < 600)  # tan box: text is darker than the box (sum 651)
    save(img, "com_a_bg_01.png")


if __name__ == "__main__":
    buttons()
    nameobj()
    cards()
