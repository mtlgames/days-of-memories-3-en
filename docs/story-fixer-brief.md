# Story-fix brief - Days of Memories 3 (NDS)

You apply a story reviewer's chapter findings to the merged script. Work only on the chapters in your dispatch.
Read files over ~4 KB in parts (Read with offset/limit).

## Inputs per chapter
- `work/qa/story/reports/<chapter>.md`: the report (Critical / Important / Minor).
- `work/qa/story/chapters/<chapter>.txt`: the chapter in story order (id, JP, English).
- `script/sbd/<game>/EV*.json`, `script/arm9/*.json`: the merged script (read only; grep an id to see JP and English).
- `docs/translator-brief.md` (rules, control codes, box widths), `glossary.md` (rulings and "Decisions from
  earlier batches"), `docs/style-reference.md`, `docs/synopsis.md`.

## Do
1. For every Critical and Important finding: check it against the JP yourself. Apply it when right, in the
   translator's form (one plain line, the engine wraps; keep every code).
   A finding may name several ids (e.g. "seven Ms. Jenet lines"): grep the chapter and fix every one.
2. Write the fixes, one `id<TAB>English` row per changed line, to `work/qa/story/fixes/<chapter>.tsv` with your
   file-write tool (never a script, sed or heredoc).
3. `python -X utf8 tools/batches.py fix work/qa/story/fixes/<chapter>.tsv --dry`, fix any problem it reports
   (width, codes, glossary), then run it without `--dry`. It writes script/.
   It also copies a changed line to every same-JP line of the game that had the old English: when "merged: N" is
   more than your rows, find the extra ids (`git diff -U0 script/`) and restore any that no longer fit their scene.
4. A rejected Critical or Important finding needs its reason in the final message; the controller records it in
   `docs/story-rulings.md`. Verdicts come only from a re-review of the changed chapter, never written by hand.
5. Ignore Minor findings. Do not edit tools/, glossary.md, the report or verdicts.

## Final message
Per chapter: `<chapter>: fixed N, rejected M`, each `REJECT id - why`, and any glossary ruling to make.
