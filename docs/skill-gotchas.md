# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `setup.md` §Emulators: scripted GUI keyboard test on Windows: `SetForegroundWindow` is refused unless an Alt press is held around it, and that Alt opens the emulator's menu (send Esc after it). Check `GetForegroundWindow` before each key, hold keys ~500 ms with real scan codes, and test on a static screen, not a movie: this game ignored one press during its attract movie.
- `emulator-qa.md` §DeSmuME: on DeSmuME QA fork without `--debugger`, `L.on_exec(0x02013230)` (called every frame) fires reliably under JIT, while one-shot hooks on `.sbd` loaders (`0x0201A958`/`0x0201A964`) miss under JIT and need `--debugger`.
- `emulator-qa.md` §Debug tool: `scene_states.py` does not pass `--debugger`, so keep `scenes.tsv` entries JIT-safe and document `--debugger` for one-shot loader / string-viewer hooks.
- `emulator-qa.md` §Debug tool: on DoM3, warping straight to `g7_saveload` without `SCEN_MODE` and pressing Load > Yes crashes with `0xC0000005` on both EN and JP ROMs; drive Load Game routes from cold boot > Title > Load Game.
- `docs/re/debug.md` §String Viewer: `0x0202AEA4` is Game 7 and `0x0202A65C` is Game 8 (swapped in earlier notes); `textcover.lua` reads `GAME_ID` (`0x0204533C`) directly to avoid swaps.
