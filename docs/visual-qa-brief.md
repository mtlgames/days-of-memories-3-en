# Visual-QA reviewer brief - Days of Memories 3

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, open the same id from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok` (the controller adds the game's own below):
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original's sheet;
- the decorative red seal stamp on the student ID card (`/com/namebg_01`) intentionally stays Japanese kanji;
- "TOUCH SCREEN" on dialogue button bars (`obj_02`) and "TOTAL %" on Extra screens are original English;
- the Japanese game ROM's own title screen shows English "Days of Memories" / "Days of Memories 3" logos;
- on `save_err`, the original also renders the boot screen text left-aligned in the same black frame;
- `stress_wide` uses intentionally synthetic `WWWWWWW` names to test width limits;
- `g7_ev` EV=199 is warped straight in without playing the prior event, so the background/CG may be whatever the scenario expects;
- fade-in/out frames inside an attract movie sequence or mid-animation sprite transitions;
- `game_select` and `popup` `Days of Memories 3` logo: the katakana ruby was removed per `gfx/groups.md` (it only repeated the English); the mini-logo 5 px subtitles on the scenario-select cards were removed cleanly per `gfx/groups.md`;
- `thanks`: `& Thanks for` / `playing!` mirrors the original JP `& Thanks for` / `playing you!` layout;
- `map_prompt`: `Harbor` and `Seisho` on fixed 64x24 map tags are per `gfx/groups.md`, and the 2 px outline on `Pao Pao Cafe` / `NeoGeo Mall` / `Apartment` / `Haten High` naturally fits tight inside the 55 px interior;
- `/com/1212.NFTR` ASCII apostrophe (`'`): the ROM's original glyph is slightly slanted (looks like `´` in `Didn't`, `It'd`, `What're`);
- `backlog`: EN/JP dialogue advance offset differs by 1 line due to English line length; both frames render cleanly;
- `profile9`: `HATSU-SHIRO` two-line small capitals fit the 43 px tab interior where `Hatsushiro` (44 px) overflows by 1 px;
- `g9_ev001`: EN and JP dialogue advance by 1 line differently due to route press timing (both frames render cleanly);
- `backlog`: verified pixel-flush at x=10 on both lines of Aoi's wrapped entry (leading `(` gives an optical illusion);
- `g7_title`, `g8_title`, `g9_title`, and any screen displaying the game logo watermark/card (`save_slot`, `confirm_word`, `sound_list*`, `ending_list*`): the subtitle sits inside a white halo/bar over the curved ribbon or faded watermark per `gfx/groups.md`;
- `g7_name_entry`, `g8_name_entry`, `g9_name_entry`, `name_entry`: the English engine uses proportional 1-byte letters (up to 7 characters), so the JP's 3 fixed-width pink character-slot underlines are intentionally omitted;
- `confirm_word` and `erase_all`: the single line shares the hardcoded ARM9 verb clear-rect at `(96, 69)` (`36 px` wide for `replace`; shorter `load`/`erase` are centered inside it with symmetric padding), and the dimmed unselected `Yes`/`No` palette is the original `7_subobj_01` art;
- `g8_ev001`: the wrapped dialogue line `"room?"` is natural word-wrap; `profile*` album tab buttons (`Rimururu`, `Nakoruru`, `Xiao Lon`) are tightly fitted inside the fixed 43 px plate width per `gfx/groups.md`.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
