"""Group `places` (gfx/groups.md): location banners obj_03_* and map tags obj_04_*.
Reads work/gfx/orig/, writes gfx/out/ (same names). Run: python -X utf8 tools/gfx_places.py"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from letter import draw, measure  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out"

BANNERS = {
    "7_obj_03_01": (0, ["Schoolyard", "Classroom", "Studio", "Library", "Cafeteria", "Rooftop",
                        "Seisho Academy Bus", "Seisho Academy", "Tour Bus"]),
    "7_obj_03_02": (0, ["Shinkaku-ji", "Minazuki Film Village", "Gion", "Ura 108 Torii", "Trolley Train",
                        "Hoyo-ji Pagoda", "Hell Gate", "Inside the Pagoda"]),
    "7_obj_03_03": (8, ["Snow Room", "Moon Room", "Flower Room", "Lobby", "Great Hall", "Bathhouse", "Lobby", "Inn"]),
    "8_obj_03_01": (0, ["Schoolyard", "Classroom", "Staff Room", "Behind School", "School Store", "Rooftop",
                        "Haten High Bus", "Haten High", "Tour Bus"]),
    "9_obj_03_01": (0, ["Seisho Academy", "Haten High", "NeoGeo Mall", "Apartment", "Aoihana Harbor", "Pao Pao Cafe",
                        "Downtown", "Downtown at Night", "Party Hall", "My Room", "Hell Gate", "Aoihana"]),
}
TAGS = {
    "7_obj_04_01": ["Schoolyard", "Library", "Rooftop", "Studio", "Classroom", "Cafeteria"],
    "7_obj_04_02": [f"Seat {i}" for i in range(1, 7)],
    "7_obj_04_03": ["Great Hall", "Snow Room", "Moon Room", "Flower Room", "Bathhouse", "Lobby"],
    "8_obj_04_01": ["Schoolyard", "School Store", "Staff Room", "Rooftop", "Classroom", "Behind School"],
    "9_obj_04_01": ["Seisho", "Haten High", "NeoGeo Mall", "Apartment", "Harbor", "Pao Pao Cafe"],
}
WHITE = (255, 255, 255)
MAXW = 120  # a banner may be about 120 px wide on the top screen


def load(asset, cell):
    return Image.open(ORIG / asset / f"cell_{cell:02d}.png").convert("RGBA")


def save(img, asset, cell):
    d = OUT / asset
    d.mkdir(parents=True, exist_ok=True)
    img.save(d / f"cell_{cell:02d}.png")


def px(im, x, y):
    return im.getpixel((x, y))[:3]


def thicken(im, col):
    """Grow the outline ring by 1 px (8-neighbour) so it is 2 px like the original."""
    out, w, h = im.copy(), *im.size
    for y in range(h):
        for x in range(w):
            if im.getpixel((x, y))[3] == 0 and any(
                    0 <= x + dx < w and 0 <= y + dy < h and im.getpixel((x + dx, y + dy))[3]
                    for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                out.putpixel((x, y), col + (255,))
    return out


def banner(asset, cell, text):
    src = load(asset, cell)
    cols = sorted({c for c in src.getdata() if c[3]}, key=lambda c: -sum(1 for p in src.getdata() if p == c))
    outline = cols[0][:3]  # dominant colour of the old banner is its outline
    for track in (0, -1):
        w = measure(text, bold=True, track=track)
        cw = 7 + w + 3  # tight crop; also never equals the old size by accident, which would edit shared tiles in place
        if cw <= MAXW:
            break
    im = Image.new("RGBA", (cw, 24), (0, 0, 0, 0))
    draw(im, 7, 5, text, ink=WHITE, outline=outline, bold=True, track=track)
    save(thicken(im, outline), asset, cell)
    return cw, track


def tag(asset, base, text):
    """base = normal-state cell; states are base, base+1 (selected), base+2 (greyed)."""
    for st in range(3):
        im = load(asset, base + st)
        bg = px(im, 61, 8)  # frame: black border rows 5 and 23, highlight 6, shade 22; fill is rows 7..21, x 5..61
        inside = [c[:3] for c in (im.getpixel((x, y)) for y in range(7, 22) for x in range(5, 62)) if c[:3] != bg]
        ol = max(set(inside), key=inside.count)  # the plate behind the old text
        ink = max(set(inside), key=sum)  # its brightest colour is the stroke
        for y in range(7, 22):
            for x in range(5, 62):
                im.putpixel((x, y), bg + (255,))
        tab = load(asset, 1 + st).crop((0, 0, 5, 24))  # old plates reach into the white tab; label 0's tab is clean
        im.paste(tab, (0, 0))
        for track, gap in ((0, 3), (-1, 3), (-1, 2), (-1, 1)):  # a 2 px outline eats most of a gap, so keep it wide when it fits
            words = text.split(" ")
            ws = [measure(wd, track=track) for wd in words]
            w = sum(ws) + gap * (len(ws) - 1)
            limit = 52 if text == "Pao Pao Cafe" else 55
            if w <= limit:
                break
        else:
            raise SystemExit(f"{asset} {text!r}: {w} px does not fit the tag")
        x = 6 + (55 - w) // 2 + (1 if text == "Pao Pao Cafe" else 0)
        for wd, wl in zip(words, ws):
            draw(im, x, 9, wd, ink=ink, outline=ol, bold=False, track=track)
            x += wl + gap
        save(im, asset, base + st)
    return w, track, gap


def main():
    for asset, (first, texts) in BANNERS.items():
        for i, t in enumerate(texts):
            print(asset, first + i, t, banner(asset, first + i, t))
    for asset, texts in TAGS.items():
        for i, t in enumerate(texts):
            print(asset, 1 + 3 * i, t, tag(asset, 1 + 3 * i, t))


if __name__ == "__main__":
    main()
