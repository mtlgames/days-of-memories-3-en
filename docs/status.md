# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool (phase 1 recon passed 2026-12-21). Last build: copy-through `build.py` (no edits yet).
- **Done:**
  - Phase 0 setup: hooks (`tools/hooks/pre-commit`, CHECK=`tools/check.py`), `rom.sha1`, DeSmuME QA fork qa-5 in `tools/desmume/`, xdelta3 in `tools/xdelta3/`, selfcheck ok, guard canary blocked. Owner answers in `docs/decisions.md` D1-D7.
  - Phase 1 recon (`docs/re/`): completely different engine from DoM1 — **0 overlays, 0 LZ10 files, 2,537 uncompressed standard NitroSDK files**. `ndsrom.py` already outputs `identical`. `rom_map.md` (9.12 MiB trailing ROM free space, ~1.56 MiB Main RAM arena `0x02251020..0x023E0000`), `text.md` (679/679 `.sbd` files parsed with 0 errors, 0 bad jumps, 0 bad string refs, 100.00% pool coverage = 1,692,028 B, 39,911 unique strings; 3 text-parser copies convert ASCII to FW SJIS; ARM9 rodata tables mapped incl. default player name `仙道`/`葵` at `0x020392E8`/`0x020392E4`, speaker names, profiles, endings, sound titles, 4 credits blocks, save/UI strings; 0 JP in ARM7), `font.md` (`/com/1212.NFTR` 1bpp 11x11 Shift-JIS font with all 95 ASCII mapped + native `NNS_G2dTextCanvas` VWF), `graphics.md` (all 75 BG + 46 OBJ UI assets rendered & inspected + `ocr_jp.py` backstop: 31 flagged), `debug.md` (full built-in Debug Menu exists in retail ARM9 at vtable `0x02042148`, instantiated at `[manager+0x50]`).
- **Next:** Phase 2 debug tool -> `tools/debug/warp.lua`, `tools/debug/scenes.tsv`, `scene_states.py regen` (include `--sav-cases` and string viewer). Trigger the built-in Debug Menu (`[manager+0x50]`) or warp directly to `.sbd` scenarios (`EV000..EV253`/`EV214`/`EV209`), Extra mode, album/ending/sound, name entry, save/load, and confirm the attract-movie name banners live.
- **Open bugs:** none.
- **Waiting on the user:** nothing.