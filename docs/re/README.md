# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [rom_map.md](rom_map.md) | NDS header, ARM9/BSS/arena, NitroFS layout (2,537 uncompressed files), free space, prior work | verified |
| [text.md](text.md) | `.sbd` bytecode (679/679, 39,911 strings), control codes, ASCII->FW converter, ARM9 string tables | verified |
| [font.md](font.md) | `/com/1212.NFTR` (1bpp 11x11, 7,111 glyphs, native ASCII + VWF), `NNS_G2dTextCanvas` | verified |
| [engine_en.md](engine_en.md) | English engine patches: VWF, wrap, names, limits, rare screens | verified |
| [graphics.md](graphics.md) | Complete survey of all 75 BG and 46 OBJ UI/HUD assets + `ocr_jp.py` backstop | verified |
| [debug.md](debug.md) | Built-in ARM9 Debug Menu (`0x02042148`, `[manager+0x50]`) & Phase 2 warp notes | verified |
