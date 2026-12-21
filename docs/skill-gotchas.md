# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `setup.md` §Emulators: scripted GUI keyboard test on Windows: `SetForegroundWindow` is refused unless an Alt press is held around it, and that Alt opens the emulator's menu (send Esc after it). Check `GetForegroundWindow` before each key, hold keys ~500 ms with real scan codes, and test on a static screen, not a movie: this game ignored one press during its attract movie.
- `emulator-qa.md` §DeSmuME: on DeSmuME QA fork without `--debugger`, `L.on_exec(0x02013230)` (called every frame) fires reliably under JIT, while one-shot hooks on `.sbd` loaders (`0x0201A958`/`0x0201A964`) miss under JIT and need `--debugger`.
- `emulator-qa.md` §Debug tool: `scene_states.py` does not pass `--debugger`, so keep `scenes.tsv` entries JIT-safe and document `--debugger` for one-shot loader / string-viewer hooks.
- `emulator-qa.md` §Debug tool: on DoM3, warping straight to `g7_saveload` without `SCEN_MODE` and pressing Load > Yes crashes with `0xC0000005` on both EN and JP ROMs; drive Load Game routes from cold boot > Title > Load Game.
- `docs/re/debug.md` §String Viewer: `0x0202AEA4` is Game 7 and `0x0202A65C` is Game 8 (swapped in earlier notes); `textcover.lua` reads `GAME_ID` (`0x0204533C`) directly to avoid swaps.
- `pipeline.md` §Release: `release.py` xdelta recipe (`-B` + `-C 8,...`) still ADDed a moved 710 KB `.sdat` plus font/graphics blocks on NDS when earlier NitroFS files grew (patchaudit: 1.7 MB "carried verbatim"); adding `-W <built size>` (one target window, default 8 MiB) and `-C 16,1,4,65536,8192,1024,1024` cut it to 0.
- `emulator-qa.md` §Text coverage: `textcover.py` reads the nearest `strings.tsv` above a log, so a stale `work/qa/cover/strings.tsv` from an older build silently hides hits; copy `build/strings.tsv` over it before each count.
- `emulator-qa.md` §Text coverage: a Windows command line overflows (WinError 206) on a long `--route-str`; write the route to a file and pass `--route`.
