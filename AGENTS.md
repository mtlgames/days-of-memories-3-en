# Days of Memories 3 (NDS) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 build.py`        -> build/dom3_en.nds (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/dom3_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Setup:    `python -X utf8 tools/phase0_check.py` (doctor.py + smoke, no shell substitution)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/scene_states.py" regen tools/debug/scenes.tsv --rom build/dom3_en.nds --warp tools/debug/warp.lua --out work/states --jobs 4` (single scene: `emu.py ... --script tools/debug/warp.lua --var "SCENE='g7_debug'"`; arbitrary EV or `VIEW_HEX` string viewer: add `--debugger`); never ask the user to play to a scene
- Release:  not built yet (phase 9: `tools/release.py`); never publish without the user

## Paths
- Original ROM: `rom/Days of Memories 3 (Japan).nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own DeSmuME QA fork in `tools/desmume/` (qa-5, `fetch_emu.py desmume`; gitignored; version and URL in its `SOURCE.txt`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.
- Sister repo `../days-of-memories-en` (first game of the series, finished to a verified release): its `docs/re/`, `tools/` and `docs/decisions.md` are the first place to look. Copy what fits into this repo and verify it on this ROM; never import from the sibling or edit it.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin's agent types (translator, reviewer, visual-qa, playtester, graphics) as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`); reproduce in the emulator, fix, commit with `Fixes #N`, update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
