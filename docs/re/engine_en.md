# English engine patches

Verified in the emulator with the marker build (`build.py --marker`, `tools/debug/box_tour.py`, 20 screens in `docs/boxes/`).
Code: `tools/arm_patch.py` (every site checks the original words first), `tools/font_en.py`, `tools/insert.py`.

- **Free space:** a third autoload block at `0x02251020` (arenaLo moves past it) holds hooks, advance table, English ARM9
  strings and the bigger backlog buffer. The old Japanese ARM9 strings stay as dead bytes: no word points at them
  (`tests/test_marker.py`), so `jp_left.py` hits at `0x03FB08..0x0417xx` are expected.
- **Font:** the ROM's own ASCII in `/com/1212.NFTR`, trimmed to ink + 1 px; `M W m w` redrawn; `… — – ‘ ’ “ ” ♪ ♥ × °` and accented
  letters sit in half-width katakana codes from `A1` up. No outside font.
- **Dialogue:** 1-byte ASCII is kept, stepped by glyph width, wrapped at spaces at x=222. A fourth row draws below the box:
  `tools/fit.py` holds lines to three.
- **Limits:** 256-byte parser buffer per line with names expanded (`insert.py` checks); a `.sbd` file, and so every string offset,
  stays below 64 KB (offsets are u16, read unsigned after the patch). `7/snr/EV228.sbd` is the one that came closest: full-box
  lines everywhere went over.
- **Names:** 7 one-byte letters each, 8-byte buffers. Save-slot date moved from x=116 to x=142 (`0x8E`) to clear two names of `W` (`WWWWWWW WWWWWWW` ends at x=133); row-2 arc label moved from x=44 to x=20 (`0x0202E74C`) so `Athena Hatsushiro Arc` (112 px) clears the date column (verified live).
- **Joined strings:** file prompt = verb (6 bytes) + `select_file`; arc label = heroine name + `arc_suffix` (116 px, `fit.py` checks).
- **Confirm dialog:** `ui/saveload/load_title` (`0x0202D4B4`: x=102) and `ui/save_init_btn` (`0x020186C0`: x=98) are centered inside the 96..131 gap of `/7/sys/subbg_03` (`OK to` ending x=93, `replace` at x=96, `this data?` at x=133).
- **Ending sequence:** VM sub `0x17` = state machine `0x02024460` on `[player+0x1CC]` (`0x5A` start, 4 credits pages, thanks, first-clear
  popup). Scenes `g7_credits`/`g8_credits`/`g9_credits` start it from any dialogue.
- **Rare screens:** restart choice = clear bit set (`UNLOCK=true`); "erase all data" = hold L+R at boot; 100% popup = `unlocked_complete.dsv`.
