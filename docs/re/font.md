# Font & Text Renderer (`/com/1212.NFTR`, NitroSystem `NNS_G2dTextCanvas`)

All findings below are **verified** by parsing `/com/1212.NFTR` completely (all 77 blocks, exact end offset `0x22E8C == len(file)`) and disassembling ARM9 `0x02011348..0x02011518`.

## Engine

- **Standard NitroSystem `NNS_G2dFont` / `NNS_G2dCharCanvas` / `NNS_G2dTextCanvas`!**
- `FontInit` (`0x02011348`):
  - Loads `/com/1212.NFTR` via `0x02011954`, initializes font object at `0x02045358` via `0x02034270`.
  - Initializes two `32×24` tile (`256×192` px) 4bpp `NNS_G2dCharCanvas` objects at `0x020453A0` (main/top) and `0x020453B8` (sub/bottom) via `0x02035284`.
  - Wires two `NNS_G2dTextCanvas` objects at `0x02045330 + 0x40` and `0x02045330 + 0x50`.
  - Main text-draw call `0x020355D8` has **73 callers** across ARM9.
- **Native VWF support:** Because `NNS_G2dTextCanvas` reads per-glyph `(left, glyph_width, char_width)` straight from the NFTR `HDWC` (`CWDH`) block, **true proportional VWF requires zero rendering-code hooks** — just updating the glyph bitmaps (`PLGC`) and width entries (`HDWC`) in `/com/1212.NFTR`!
- **Only code patch needed for 1-byte ASCII:** All three `.sbd` text-prep routines (`0x0202A63C`, `0x0202AEA0`, `0x0202B6F0` region) explicitly convert ASCII `0-9`, `A-Z`, `a-z` to 2-byte fullwidth Shift-JIS (`0x82 0x4F..0x9A`). Bypassing those 3 checks lets English stay 1-byte proportional ASCII.

## `/com/1212.NFTR` Format (142,988 bytes = `0x22E8C`)

| Block | Offset | Size | Details |
|---|---|---|---|
| Header (`RTFN`) | `0x00` | `0x10` | BOM `0xFEFF`, version `0x0101`, `77` blocks |
| `FNIF` (`FINF`) | `0x10` | `0x1C` | `type=0`, `linefeed=11`, `alt=0`, `default_w=(0,11,11)`, **`encoding=2` (Shift-JIS)**, `cglp=0x34`, `cwdh=0x1BCB4`, `cmap=0x2101C` |
| `PLGC` (`CGLP`) | `0x2C` | `0x1BC80` | `cell=11×11`, `cellSize=16 B`, `baseline=10`, `maxWidth=12`, **`bpp=1`** (1-bit bitmap), `flags=0`, **`7,111` glyphs** |
| `HDWC` (`CWDH`) | `0x1BCAC` | `0x5368` | `7,111` entries (`0..7110`), 3 signed bytes each `(left, glyph_w, char_w)`. Original ASCII glyphs `0x20..0x7E` are all monospace **`char_w=6` px**. |
| `PAMC` (`CMAP`) ×74 | `0x21014` | `0x1E78` | CMAP `[0]` is `0x0020..0x007E` type 0 `base=0` (**all 95 printable ASCII chars already mapped!**). Remaining 73 CMAPs cover halfwidth katakana (`0xA1..0xDF`) and Shift-JIS symbols, kana, and Level 1–2 kanji. |

## Palette Setup (`0x02011498`)

Writes text palette indices into BG palette RAM (`0x05000000` and `0x05000400`): bank entries `2`, `0xC`, `0xD`, `0xE`, `0xF` are populated (`0x6F1F`, `0x7F1F`, `0x7FF8`, `0x7FE0`, `0x7FFF`).
