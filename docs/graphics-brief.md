# Graphics brief - Days of Memories 3 (NDS)

You redraw Japanese text drawn as graphics (title subtitles, menus, buttons, banners, map tags, nameplates) in English for a
fan patch. Work only on the group named in your dispatch. Do all the drawing yourself; do not dispatch subagents.
Read files over ~4 KB with Read and offset/limit. Write files only with your Write/Edit tools (no heredocs, no `sed -i`).
Run scripts with `python -X utf8`. `$SKILL` = the folder `python tools/skill.py` prints.

## Read first
1. `gfx/groups.md` - your group: assets, what each says, the English to draw, notes.
2. `tools/gfx.py --help` (render, import rules, sprite cells) and `tools/letter.py --help` (the lettering: the only fonts to use).
3. `docs/re/graphics.md` - the survey. `glossary.md` - names and places exactly as written there.
4. `$SKILL/references/graphics.md` §Edit and re-import and §Lettering.

## How
1. Originals are in `work/gfx/orig/` (screens `ASSET.png`, sprite cells `ASSET/cell_NN.png`, palettes `ASSET.pal.png`). View them
   enlarged: `python -X utf8 $SKILL/scripts/sheet.py FILE.. --div 1 --zoom 3 --out work/gfx/view/<name>.png`, then Read that PNG.
2. Write `tools/gfx_<group>.py`: it reads the originals and writes the English images to `gfx/out/` under the same names, only
   the ones that change. Use `letter.draw` with exact colours sampled from the original. Keep everything that isn't
   Japanese text pixel-identical (frames, art, icons, English logos). Behind removed text restore the background: flat colour
   only where it is flat, else rebuild the gradient or pattern from a clean neighbouring row or column or from another state of the button.
3. Match the original's look: same ink, outline and shadow colours, same weight, centred where the Japanese was centred, at
   least 1 px clear of every edge. A selected/pressed/greyed state differs from the normal one only the way the original does.
   Prefer the full 11 px font, bold; then not bold; then `small=True` capitals. Never abbreviate.
4. Text too long for its sprite: make the sprite cell wider (a PNG of another size, see the `gfx.py` help) when the note in
   `gfx/groups.md` says there is room on screen; keep the original's anchor (left edge for left-aligned labels, else add
   `cells.tsv` to keep it centred). Total new tiles matter: crop images tight, reuse nothing by hand.
5. `python -X utf8 tools/gfx.py check ASSET ..` must pass for your assets.
6. See it in the game: `python -X utf8 build.py --out build/gfx_<group>.nds`, then `$SKILL/scripts/emu.py build/gfx_<group>.nds --out
   work/qa/gfx/<group>_<scene> --script tools/debug/warp.lua --var "SCENE='<scene>'" --route FILE --shot-every 60` (scene names in
   `tools/debug/scenes.tsv`, routes to every menu screen in `tools/debug/box_tour.py`, cold boot only, never a savestate; other
   agents run emulators too: stop only your own PID). Read a zoomed crop of each changed element in every state you can
   reach and fix what is cut off, off-centre, unreadable or has leftover Japanese.

## Report (reply with only this)
Assets done; elements seen in the game / not reached (with why); notes on tiles that grew; anything still Japanese and why.
Do not edit `tools/gfx.py`, `tools/letter.py`, `gfx/groups.md`, `gfx/assets.tsv`, docs or other groups' files: report a bug instead.
