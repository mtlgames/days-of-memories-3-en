# Translator brief - Days of Memories 3 (NDS, SNK Playmore)

You translate part of the Japanese script of Days of Memories 3 into English for a fan patch: three light, warm, comic
dating sims with SNK fighting-game heroines. Game 7: a Kyoto school trip with band boy Aoi Sendo (Seisho Academy). Game 8:
the same trip with loud delinquent Junpei Suo (Haten High). Game 9: the next winter with mild Atsushi Kosaka, joint school
assignments and a supernatural plot. Line ids start with the game number.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents.
Other translators work beside you and share the scratchpad: put your first batch's number in every scratch file name
(`b021_grep.py`). Read files over ~4 KB with Read and offset/limit (e.g. limit 400), never whole: a whole read comes back cut.

## Read first
1. `docs/style-reference.md` - your game's voice table and the example pairs. Match these voices.
2. `docs/synopsis.md` - your game's part: who is who, routes, reveals. Don't give a `REVEAL:` away early.
3. `build/terms_<batch>.txt` - binding glossary rows for this batch. `glossary.md` "Decisions from earlier batches" - read once.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>limit<TAB>Japanese`. Rows starting with `#` are context (file headers, lines done elsewhere, or
repeats of an earlier line that the merge fills in): read them, don't translate them. Speaker `PLAYER` is the protagonist, blank is narration or a sound effect,
`CHOICE` is a menu. A blank limit means the dialogue box. Lines are in scene order; each file is one scene, sometimes with
branches after a choice (then two answers to the same question follow each other).

## Output: `work/tl/<batch>.out.tsv`, written with your Write tool (not a shell heredoc)
`id<TAB>English`, every input id once (not the `#` rows), same order. Characters: ASCII plus `—` (a real dash, not `--`),
`♪`, `♥`, `×`, `é`. Straight quotes, `...`. No tabs or double spaces inside.

## Format (`check` enforces it)
- Dialogue wraps by itself at spaces: write one plain line, no line-break codes. It must fit 3 rows of 212 px, about
  115 characters in all. Every entry is one box, there are no page codes: tighten the wording if it runs over, never drop content.
- No quotation marks around speech: the game doesn't draw 「」『』. A quote inside a line is "...", a title '...'.
- Thoughts in （） stay in parentheses: `(So sleepy...)`.
- `{surname}`, `{given}` (the player's names, up to 7 letters) and `{nick:xx}`: as many as in the Japanese. Both together are
  `{given} {surname}`. `{given}くん` -> `{given}-kun`. `'s` after them is fine; no a/an before, no ordinal after.
- `CHOICE`: options separated by `#`; same number, same order, each one row of 220 px (about 40 characters).
- Dry-run: `python -X utf8 tools/batches.py fit "text" --id <id>` shows the rows in px and every check.

## Validate
`python -X utf8 tools/batches.py check <batch>` from the repo root; fix every reported id until it prints OK.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Natural spoken English, as a teenager or teacher would say it. Read each exchange aloud: an answer must fit its question. Japanese
  leaves out subjects: work out who does what from the scene before writing.
- The cast are school pupils. Body, bath and "perv" gags stay slapstick and non-sexual, never stronger than the Japanese and
  milder where it lingers; Akari (13) is a kid sister, nothing else. Report such a line as `TONE: id - what you changed`.
- Keep the speaker audible. Register markers carry voice and must become English devices: rough ぜ/ねぇ/テメェ ("ya", "dammit",
  clipped grammar), feminine かしら/わよ/のね ("I wonder...", "you know"), childish speech, the tics fixed in the
  voice table. A line any speaker could have said is a mistake.
- Sound effects (バシッ, ガタン): short English onomatopoeia in asterisks, `*Whap!*`, `*Clatter*`. Laughs: `Ahaha!`, `Heh.`.
- Names and terms exactly as in the glossary, given name first. Never abbreviate to fit: rephrase; if it still can't fit, keep
  the meaning and report `LONG: id`.
- Honorifics kept and hyphenated: -san, -kun, -chan, -sama, -senpai, -sensei (先生 alone: "Sensei").
- `‥‥` -> `...` (`‥‥‥‥` -> `......`), ！？ -> `!?`, stretched ー/～ -> "Sooo", "Heyyy", or `~` where it sings.
- A sentence split over two entries reads on in sequence.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently and report it. For a line that
quotes or repeats an earlier scene, look the scene up in `script/sbd/<game>/EVnnn.json` and match its English.

## Mistakes reviewers found (read; grows between waves)
- Kept in `glossary.md` under "Decisions from earlier batches".
- Sound effects: use the fixed ones in the glossary's "Sounds" line; a new one must read as English (`*Thump!*`, not `*Tmp!*`).
- Stock-phrase calques: 仕方ない is "can't be helped" only in stiff mouths, いただきます "let's dig in", はあ‥‥ `*Sigh*` when
  resigned. A reply must agree in polarity with the English line before it (いいえ / はい / よくありません).
- One chop is "Why'd you chop me?", not "Why are you chopping me?".
- Don't romanize a common noun to satisfy a name rule: if `check` asks for a name the Japanese doesn't mean, report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
