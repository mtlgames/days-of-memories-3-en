# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon (phase 0 setup passed 2026-12-21). Last build: copy-through `build.py` (no edits yet).
- **Done:** Step 0: hooks (`tools/hooks/pre-commit`, CHECK=`tools/check.py`), `rom.sha1`, DeSmuME QA fork qa-5 in `tools/desmume/`, xdelta3 in `tools/xdelta3/`, selfcheck ok (boot, input, Lua), GUI keyboard ok with default settings (Enter = Start, arrows = D-pad), guard canary blocked in session. Boot route `tools/routes/boot.txt`: attract movie -> scenario select (three cards) -> name entry. Owner answers in `docs/decisions.md` D1-D7.
- **Next:** Phase 1 recon -> `docs/re/`. Start from the first game's notes (`../days-of-memories-en/docs/re/`: NitroFS + LZ10, 2-byte glyph text, `.mes` files, `/Script/*.mes` bytecode, `Font_DOM`) and test each finding on this ROM: that both games share the engine is a guess. Graphics-text survey: include the boot-time save-init message, attract-movie name banners, scenario cards and the name-entry card.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
