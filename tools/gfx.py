"""Graphics text: render NCGR + NSCR screens and NCGR + NCER sprite cells to PNG, and put edited PNGs back.

    python -X utf8 tools/gfx.py render [ASSET ..]    originals to work/gfx/orig/ (all of gfx/assets.tsv without names)
    python -X utf8 tools/gfx.py check [ASSET ..]     re-import everything in gfx/out/ and compare the result with the PNGs
    python -X utf8 tools/gfx.py --selftest

gfx/assets.tsv: asset, bg|obj, NCGR, NCLR, NSCR or NCER (NitroFS paths). `render` writes
  bg:   work/gfx/orig/ASSET.png                        the whole screen
  obj:  work/gfx/orig/ASSET/cell_NN.png + cells.tsv    one image per sprite cell; cells.tsv: cell, x, y, w, h, palette
Edited files go to the same place under gfx/out/ (only the ones that change); build.py imports them.
Transparent pixels (colour 0) have alpha 0. Draw in colours of the asset's palette only (sprites: of the cell's own palette
row), no antialiasing; `render` also writes work/gfx/orig/ASSET.pal.png (one row of 16 per palette, or 256 for 8bpp).

Sprite cells: an edit of the same size goes back into the cell's own tiles. If it is another size, or a tile is shared with a
cell that looks different, the cell gets new tiles and a new sprite layout. Its top left stays at the x, y of the
original; to move it, add gfx/out/ASSET/cells.tsv rows `cell<TAB>x<TAB>y` (the game draws the cell around 0, 0).
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ORIG, OUT = ROOT / "work/gfx/orig", ROOT / "gfx/out"
SIZES = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
         (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
         (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}


def section(data: bytes, magic: bytes) -> tuple[int, int]:
    """(offset, size) of a section in a Nitro container."""
    pos, n = struct.unpack_from("<HH", data, 12)
    for _ in range(n):
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if data[pos : pos + 4] == magic:
            return pos, size
        pos += size
    raise ValueError(f"no {magic} section")


def replace_section(data: bytes, magic: bytes, new: bytes) -> bytes:
    pos, size = section(data, magic)
    new += b"\0" * (-len(new) % 4)
    new = new[:4] + struct.pack("<I", len(new)) + new[8:]
    out = bytearray(data[:pos] + new + data[pos + size :])
    struct.pack_into("<I", out, 8, len(out))
    return bytes(out)


class Char:
    """NCGR tiles as lists of 64 colour indices."""

    def __init__(self, data: bytes):
        self.data = data
        pos, _ = section(data, b"RAHC")
        self.head = data[pos : pos + 32]
        self.th, self.tw, fmt, self.mapping, _, size, off = struct.unpack_from("<HHIIIII", data, pos + 8)
        self.bpp = 4 if fmt == 3 else 8
        raw = data[pos + 8 + off : pos + 8 + off + size]
        self.orig = raw
        step = self.bpp * 8
        self.tiles = [list(t) if self.bpp == 8 else [x for b in t for x in (b & 15, b >> 4)]
                      for t in (raw[i : i + step] for i in range(0, len(raw) - step + 1, step))]
        self.count = len(self.tiles)

    def raw(self) -> bytes:
        if self.bpp == 8:
            return bytes(p for t in self.tiles for p in t)
        return bytes(t[i] | t[i + 1] << 4 for t in self.tiles for i in range(0, 64, 2))

    def save(self) -> bytes:
        raw = self.raw()
        if raw == self.orig:
            return self.data
        head = bytearray(self.head)
        struct.pack_into("<I", head, 24, len(raw))
        if len(raw) != len(self.orig) and self.th != 0xFFFF:  # the 2D size only counts tiles
            struct.pack_into("<H", head, 8, -(-len(self.tiles) // self.tw))
        return replace_section(self.data, b"RAHC", bytes(head) + raw)


def palette(data: bytes) -> list[int]:
    pos, size = section(data, b"TTLP")
    off = struct.unpack_from("<I", data, pos + 20)[0]
    raw = data[pos + 8 + off : pos + size]
    return [v & 0x7FFF for (v,) in struct.iter_unpack("<H", raw)]


def rgba(v: int, index: int) -> tuple[int, int, int, int]:
    r, g, b = v & 31, v >> 5 & 31, v >> 10 & 31
    return (r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2, 255 if index else 0)


def to_index(px, old: int, pal: list[int], base: int, n: int, where: str, opaque0: bool) -> int:
    """Palette index of an edited pixel; the original index wins when its colour matches."""
    if px[3] < 128:
        if opaque0:
            raise ValueError(f"{where}: transparent pixel")
        return 0
    v = px[0] >> 3 | px[1] >> 3 << 5 | px[2] >> 3 << 10
    if (old or opaque0) and base + old < len(pal) and pal[base + old] == v:
        return old
    for i in range(1, n):
        if base + i < len(pal) and pal[base + i] == v:
            return i
    raise ValueError(f"{where}: colour {px[:3]} is not in palette row {base // n}")


def flip(t: list[int], h: bool, v: bool) -> list[int]:
    rows = [t[i : i + 8] for i in range(0, 64, 8)]
    if v:
        rows.reverse()
    return [p for r in rows for p in (r[::-1] if h else r)]


# ---- screens ----

def screen(data: bytes) -> tuple[int, int, list[int]]:
    pos, _ = section(data, b"NRCS")
    w, h, _, size = struct.unpack_from("<HHII", data, pos + 8)
    return w // 8, h // 8, [v for (v,) in struct.iter_unpack("<H", data[pos + 20 : pos + 20 + size])]


def render_bg(char: Char, pal: list[int], nscr: bytes) -> Image.Image:
    w, h, ents = screen(nscr)
    img = Image.new("RGBA", (w * 8, h * 8))
    for n, e in enumerate(ents[: w * h]):
        t = char.tiles[e & 0x3FF] if e & 0x3FF < len(char.tiles) else [0] * 64
        base = (e >> 12) * 16 if char.bpp == 4 else 0
        for i, c in enumerate(flip(t, bool(e & 0x400), bool(e & 0x800))):
            # colour 0 is the backdrop on a screen: shown opaque so that it can be told from a painted pixel
            img.putpixel((n % w * 8 + i % 8, n // w * 8 + i // 8), rgba(pal[base + c], 1))
    return img


def import_bg(img: Image.Image, char: Char, pal: list[int], nscr: bytes, where: str, locked: set[int]) -> bytes:
    """Edits char in place; returns the new NSCR. locked: tiles other screens use."""
    w, h, ents = screen(nscr)
    img = img.convert("RGBA")
    if img.size != (w * 8, h * 8):
        raise ValueError(f"{where}: {img.size}, the screen is {(w * 8, h * 8)}")
    px_at = img.load()
    want: dict[int, list[tuple[int, list[int]]]] = {}
    for n, e in enumerate(ents[: w * h]):
        t = e & 0x3FF
        if t >= len(char.tiles):
            continue
        fh, fv = bool(e & 0x400), bool(e & 0x800)
        base, size = ((e >> 12) * 16, 16) if char.bpp == 4 else (0, 256)
        old = flip(char.tiles[t], fh, fv)
        new = [to_index(px_at[n % w * 8 + i % 8, n // w * 8 + i // 8], old[i], pal, base, size,
                        f"{where} cell {n % w},{n // w}", True) for i in range(64)]
        want.setdefault(t, []).append((n, flip(new, fh, fv)))
    moved = []
    for t, uses in want.items():
        blocks = [b for _, b in uses]
        if t not in locked and all(b == blocks[0] for b in blocks):
            char.tiles[t] = blocks[0]
        else:
            moved += [(n, b) for n, b in uses if b != char.tiles[t]]
    known = {bytes(t): i for i, t in reversed(list(enumerate(char.tiles)))}
    for n, b in moved:
        if bytes(b) not in known:
            known[bytes(b)] = len(char.tiles)
            char.tiles.append(b)
        ents[n] = ents[n] & ~0x3FF | known[bytes(b)]
    if len(char.tiles) > 1024:
        raise ValueError(f"{where}: {len(char.tiles)} tiles, a screen can address 1024")
    pos, _ = section(nscr, b"NRCS")
    out = bytearray(nscr)
    struct.pack_into(f"<{len(ents)}H", out, pos + 20, *ents)
    return bytes(out)


# ---- sprite cells ----

class Cells:
    """NCER: a list of cells, each a list of [attr0, attr1, attr2]."""

    def __init__(self, data: bytes):
        self.data = data
        pos, self.size = section(data, b"KBEC")
        n, self.kind, off, self.mode = struct.unpack_from("<HHII", data, pos + 8)
        self.head = data[pos : pos + 8 + off]
        self.unit = 32 << (self.mode & 3)  # bytes per tile number
        step = 16 if self.kind == 1 else 8
        table = pos + 8 + off
        self.attrs, self.cells = [], []
        for i in range(n):
            count, attr, first = struct.unpack_from("<HHI", data, table + i * step)
            self.attrs.append((attr, data[table + i * step + 8 : table + (i + 1) * step]))
            at = table + n * step + first
            self.cells.append([list(struct.unpack_from("<HHH", data, at + 6 * k)) for k in range(count)])
        if struct.unpack_from("<I", data, pos + 20)[0]:
            raise ValueError("VRAM transfer data in the NCER: not handled")
        self.before = [[list(o) for o in c] for c in self.cells]

    def save(self) -> bytes:
        if self.cells == self.before:
            return self.data
        table, oam = b"", b""
        for (attr, box), cell, old in zip(self.attrs, self.cells, self.before):
            if self.kind == 1 and cell != old:
                x0, y0, x1, y1 = bounds(cell)
                box = struct.pack("<4h", x1 - 1, y1 - 1, x0, y0)
            table += struct.pack("<HHI", len(cell), attr, len(oam)) + box
            oam += b"".join(struct.pack("<HHH", *o) for o in cell)
        return replace_section(self.data, b"KBEC", self.head + table + oam)


def place(o: list[int]) -> tuple[int, int, int, int]:
    y, x = o[0] & 0xFF, o[1] & 0x1FF
    w, h = SIZES[o[0] >> 14, o[1] >> 14]
    return x - 512 if x >= 256 else x, y - 256 if y >= 128 else y, w, h


def bounds(cell) -> tuple[int, int, int, int]:
    ps = [place(o) for o in cell]
    return (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] + p[2] for p in ps), max(p[1] + p[3] for p in ps))


def first_tile(o: list[int], cells: Cells, char: Char) -> int:
    return (o[2] & 0x3FF) * cells.unit // (char.bpp * 8)


def pixels(o: list[int], cells: Cells, char: Char):
    """(x, y, tile, pixel in tile) of one sprite."""
    x0, y0, w, h = place(o)
    first = first_tile(o, cells, char)
    fh, fv = o[1] >> 12 & 1, o[1] >> 13 & 1
    for y in range(h):
        for x in range(w):
            sx, sy = w - 1 - x if fh else x, h - 1 - y if fv else y
            yield x0 + x, y0 + y, first + sy // 8 * (w // 8) + sx // 8, sy % 8 * 8 + sx % 8


def render_cell(cell, cells: Cells, char: Char, pal: list[int]) -> Image.Image:
    x0, y0, x1, y1 = bounds(cell)
    img = Image.new("RGBA", (x1 - x0, y1 - y0))
    for o in reversed(cell):
        base = (o[2] >> 12) * 16 if char.bpp == 4 else 0
        for x, y, t, i in pixels(o, cells, char):
            if t < len(char.tiles) and (c := char.tiles[t][i]):
                img.putpixel((x - x0, y - y0), rgba(pal[base + c], c))
    return img


def import_cell(n: int, img: Image.Image, cells: Cells, char: Char, pal: list[int], where: str, at=None) -> None:
    img = img.convert("RGBA")
    cell = cells.cells[n]
    x0, y0, x1, y1 = bounds(cell)
    if at in (None, (x0, y0)) and img.size == (x1 - x0, y1 - y0):
        try:
            if in_place(n, img, cells, char, pal, where):
                return
        except ValueError:  # a colour from another sprite's palette row: only a new layout can place it
            if len({o[2] >> 12 for o in cell}) == 1:
                raise
    relayout(n, img, cells, char, pal, where, at or (x0, y0))


def users(cells: Cells, char: Char, skip: int) -> set[int]:
    return {t for i, c in enumerate(cells.cells) if i != skip for o in c for t in tiles_of(o, cells, char)}


def tiles_of(o: list[int], cells: Cells, char: Char) -> range:
    first, (_, _, w, h) = first_tile(o, cells, char), place(o)
    return range(first, first + w * h // 64)


def in_place(n, img, cells, char, pal, where) -> bool:
    x0, y0, _, _ = bounds(cells.cells[n])
    px_at = img.load()
    new: dict[int, list[int]] = {}
    top = {}  # screen pixel -> sprite that shows it
    for k, o in enumerate(cells.cells[n]):
        for x, y, t, i in pixels(o, cells, char):
            if t < len(char.tiles) and char.tiles[t][i]:
                top.setdefault((x, y), k)
    owner = {}
    for k, o in enumerate(cells.cells[n]):
        base, size = ((o[2] >> 12) * 16, 16) if char.bpp == 4 else (0, 256)
        for x, y, t, i in pixels(o, cells, char):
            if t >= len(char.tiles):
                return False
            tile = new.setdefault(t, list(char.tiles[t]))
            if top.get((x, y), k) != k:
                continue  # covered by another sprite
            v = to_index(px_at[x - x0, y - y0], char.tiles[t][i], pal, base, size, f"{where} {x - x0},{y - y0}", False)
            if owner.setdefault((t, i), v) != v:
                return False  # one tile, two looks
            if v and (x, y) not in top:
                top[x, y] = k
            tile[i] = v
    changed = {t for t in new if new[t] != char.tiles[t]}
    if changed & users(cells, char, n):
        return False
    for t in changed:
        char.tiles[t] = new[t]
    return True


def split(w: int, h: int):
    """Sprites (x, y, w, h) that cover w x h."""
    y = 0
    while y < h:
        left = h - y
        row = next(s for s in (64, 32, 16, 8) if s <= left or s == 8)
        x = 0
        while x < w:
            size = max((s for s in SIZES.values() if s[1] == row and s[0] <= max(w - x + 7 & ~7, 8)), default=None)
            if size is None and not x:  # no sprite is this tall and this narrow
                row //= 2
                continue
            size = size or min(s for s in SIZES.values() if s[1] == row)  # row's last piece: the rest stays transparent
            yield x, y, *size
            x += size[0]
        y += row


def pieces(layer: dict, layers: int):
    """Sprites (x, y, w, h) that cover a layer's pixels: from 0, 0 when it is the only one, else from its own corner."""
    if not layer:
        return
    x0, y0 = (0, 0) if layers == 1 else (min(x for x, _ in layer), min(y for _, y in layer))
    for x, y, w, h in split(max(x for x, _ in layer) + 1 - x0, max(y for _, y in layer) + 1 - y0):
        yield x0 + x, y0 + y, w, h


def relayout(n, img, cells, char, pal, where, at) -> None:
    old = cells.cells[n]
    keep0, keep1, prio = old[0][0] & 0x3F00 & ~0x0300, 0, old[0][2] & 0x0C00  # mode, colours; priority
    per = max(cells.unit // (char.bpp * 8), 1)  # tiles per tile number
    busy = users(cells, char, n)
    free = sorted({t for o in old for t in tiles_of(o, cells, char)} - busy)
    px_at = img.load()
    mine = set(free)
    out = []
    # Sprites of a mixed cell (text over a bar) have a palette row each: one layer per row, bottom sprite's row first,
    # every pixel in the first row that has its colour. The layers share no pixel, so their order doesn't matter.
    layers = {row: {} for row in dict.fromkeys(o[2] >> 12 for o in reversed(old))}
    for y in range(img.height):
        for x in range(img.width):
            for last, row in enumerate(layers, 1):
                base, size = (row * 16, 16) if char.bpp == 4 else (0, 256)
                try:
                    v = to_index(px_at[x, y], 0, pal, base, size, f"{where} {x},{y}", False)
                except ValueError:
                    if last == len(layers):
                        raise
                    continue
                if v:
                    layers[row][x, y] = v
                break
    for x, y, sw, sh, row in [(x, y, sw, sh, row) for row in layers for x, y, sw, sh in pieces(layers[row], len(layers))]:
        layer, keep2 = layers[row], prio | row << 12
        need = sw * sh // 64
        block = [[0] * 64 for _ in range(need)]
        for py in range(sh):
            for px in range(sw):
                block[py // 8 * (sw // 8) + px // 8][py % 8 * 8 + px % 8] = layer.get((x + px, y + py), 0)
        if not any(any(t) for t in block):
            continue
        start = next((t for t in free if t % per == 0 and all(t + k in mine for k in range(need))), None)
        if start is None:
            char.tiles += [[0] * 64 for _ in range(-len(char.tiles) % per)]
            start = len(char.tiles)
            char.tiles += block
        else:
            char.tiles[start : start + need] = block
        mine -= set(range(start, start + need))
        number = start // per
        if number > 1023:
            raise ValueError(f"{where}: tile number {number} is past 1023")
        shape, sz = next(k for k, v in SIZES.items() if v == (sw, sh))
        out.append([keep0 | shape << 14 | (at[1] + y & 0xFF), keep1 | sz << 14 | (at[0] + x & 0x1FF), keep2 | number])
    cells.cells[n] = out


# ---- assets ----

def assets() -> dict[str, list[str]]:
    rows = [r.split("\t") for r in (ROOT / "gfx/assets.tsv").read_text(encoding="utf-8").splitlines() if r and r[0] != "#"]
    return {r[0]: r[1:] for r in rows}


def out_cells(asset: str) -> dict[int, Path]:
    return {int(p.stem[5:]): p for p in sorted((OUT / asset).glob("cell_*.png"))}


def positions(asset: str) -> dict[int, tuple[int, int]]:
    p = OUT / asset / "cells.tsv"
    rows = [r.split("\t") for r in p.read_text(encoding="utf-8").splitlines() if r and r[0] != "#"] if p.exists() else []
    return {int(r[0]): (int(r[1]), int(r[2])) for r in rows}


def import_all(rom, names=None) -> list[str]:
    """Import gfx/out/ into an ndspy ROM; returns notes on files that grew."""
    get = lambda path: bytes(rom.getFileByName(path))  # noqa: E731
    notes = []
    table = assets()
    for asset, (kind, ncgr, nclr, layout) in table.items():
        if names and asset not in names:
            continue
        done = (OUT / f"{asset}.png").exists() if kind == "bg" else out_cells(asset)
        if not done:
            continue
        char, pal = Char(get(ncgr)), palette(get(nclr))
        if kind == "bg":
            locked = {e & 0x3FF for a, r in table.items() if r[1] == ncgr and a != asset for e in screen(get(r[3]))[2]}
            new = import_bg(Image.open(OUT / f"{asset}.png"), char, pal, get(layout), asset, locked)
        else:
            cells, move = Cells(get(layout)), positions(asset)
            for n, path in done.items():
                import_cell(n, Image.open(path), cells, char, pal, f"{asset}/cell_{n:02}", move.get(n))
            new = cells.save()
        rom.setFileByName(ncgr, char.save())
        rom.setFileByName(layout, new)
        if len(char.tiles) != char.count:
            notes.append(f"{asset}: {char.count} -> {len(char.tiles)} tiles, check it in the emulator")
        # What the game will show is what was drawn
        char = Char(get(ncgr))
        if kind == "bg":
            same = render_bg(char, pal, get(layout)).tobytes() == snapped(Image.open(OUT / f"{asset}.png")).tobytes()
            if not same:
                raise ValueError(f"{asset}: the imported screen differs from the PNG")
        else:
            cells = Cells(get(layout))
            for n, path in done.items():
                got, want = render_cell(cells.cells[n], cells, char, pal), snapped(Image.open(path))
                if trim(got) != trim(want):
                    raise ValueError(f"{asset}/cell_{n:02}: the imported cell differs from the PNG")
    return notes


def snapped(img: Image.Image) -> Image.Image:
    """The PNG at the DS's 15-bit colours, transparent pixels cleared."""
    img = img.convert("RGBA")
    img.putdata([(0, 0, 0, 0) if a < 128 else rgba(r >> 3 | g >> 3 << 5 | b >> 3 << 10, 1) for r, g, b, a in img.getdata()])
    return img


def trim(img: Image.Image) -> tuple:
    box = img.getchannel("A").getbbox()
    return (img.crop(box).size, img.crop(box).tobytes()) if box else ((0, 0), b"")


def load_rom():
    import ndspy.rom

    import check_rom

    check_rom.check()
    return ndspy.rom.NintendoDSRom((ROOT / "rom" / "Days of Memories 3 (Japan).nds").read_bytes())


def render(names) -> None:
    rom = load_rom()
    get = lambda path: bytes(rom.getFileByName(path))  # noqa: E731
    for asset, (kind, ncgr, nclr, layout) in assets().items():
        if names and asset not in names:
            continue
        char, pal = Char(get(ncgr)), palette(get(nclr))
        ORIG.mkdir(parents=True, exist_ok=True)
        strip = Image.new("RGBA", (16 * 8, -(-len(pal) // 16) * 8))
        for i, v in enumerate(pal):
            strip.paste(rgba(v, 1), (i % 16 * 8, i // 16 * 8, i % 16 * 8 + 8, i // 16 * 8 + 8))
        strip.save(ORIG / f"{asset}.pal.png")
        if kind == "bg":
            render_bg(char, pal, get(layout)).save(ORIG / f"{asset}.png")
            continue
        (ORIG / asset).mkdir(exist_ok=True)
        cells, rows = Cells(get(layout)), ["# cell\tx\ty\tw\th\tpalette row"]
        for n, cell in enumerate(cells.cells):
            if cell:
                img = render_cell(cell, cells, char, pal)
                img.save(ORIG / asset / f"cell_{n:02}.png")
                x, y, _, _ = bounds(cell)
                rows.append(f"{n}\t{x}\t{y}\t{img.width}\t{img.height}\t{','.join(sorted({str(o[2] >> 12) for o in cell}))}")
        (ORIG / asset / "cells.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")


def selftest() -> None:
    """Every asset survives load + save, an unedited import and a relayout of every cell."""
    rom = load_rom()
    get = lambda path: bytes(rom.getFileByName(path))  # noqa: E731
    for asset, (kind, ncgr, nclr, layout) in assets().items():
        char, pal = Char(get(ncgr)), palette(get(nclr))
        assert char.raw() == char.orig[: len(char.raw())], asset
        if kind == "bg":
            img = render_bg(char, pal, get(layout))
            assert import_bg(img, char, pal, get(layout), asset, set()) == get(layout) and char.raw() == char.orig, asset
            continue
        cells = Cells(get(layout))
        shots = [render_cell(c, cells, char, pal) if c else None for c in cells.cells]
        for n, img in enumerate(shots):
            if img:
                assert in_place(n, img, cells, char, pal, asset), (asset, n)
        assert char.save() == get(ncgr) and cells.save() == get(layout), asset
        for n, img in enumerate(shots):
            if img and trim(img)[1]:
                relayout(n, img, cells, char, pal, asset, bounds(cells.cells[n])[:2])
                char, cells = Char(char.save()), Cells(cells.save())
                assert trim(render_cell(cells.cells[n], cells, char, pal)) == trim(img), (asset, n)
    print("gfx selftest ok")


def main(argv) -> int:
    if argv[:1] == ["--selftest"]:
        selftest()
    elif argv[:1] == ["render"]:
        render(argv[1:])
    elif argv[:1] == ["check"]:
        print("\n".join(import_all(load_rom(), argv[1:])) or "every image imports in place")
    else:
        print(__doc__)
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
