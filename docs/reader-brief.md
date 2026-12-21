# Reader brief: synopsis, voices and terms for one game

You prepare an English fan translation of Days of Memories 3 (Nintendo DS, SNK Playmore), a compilation of three dating
sims with SNK fighting-game heroines. Game 7 and game 8 are the same Kyoto school trip seen from two rival schools
(Seisho Academy, band member Aoi Sendo; Haten High, delinquent Junpei Suo). Game 9 is the following winter (Atsushi
Kousaka, "global Christmas party" joint assignments, a supernatural plot around the Hell Gate). About 180 translation batches will
be done by agents who each see only a small slice, so what you write is all they know of the plot.

Your dispatch names the game (G = 7, 8 or 9) and your output file `work/syn/G.md`.

## Read
- Your game's scenario in `work/read/G/EVnnn.txt` (line id, speaker, Japanese; `PLAYER` is the protagonist, lines in
  （） are his thoughts). Files over ~4 KB must be read with Read and offset/limit (400 lines at a time is fine).
- Read in full: EV000, every route file and ending listed in your dispatch. Sample at least 25 of the short event files spread over
  the numbering, enough to describe each heroine's and side character's voice.
- For terms: `Grep` in `work/read/G/` for a name's other uses. `../days-of-memories-en/glossary.md` and
  `../days-of-memories-en/docs/style-reference.md` are from the first compilation (games 1-3, done): keep its spellings
  and its voice devices for characters who return (Athena, Mai, Yuri, Leona, Kula, Hotaru, Nakoruru, Mina, Kyo, Iori...),
  adjusted where this game's Japanese differs.

## Write `work/syn/G.md` (your only output file; use the Write tool)
1. `## Setting` - 5-10 lines: time, place, protagonist, how the game runs, who belongs to which school and job.
2. `## Characters` - every named speaker: name JP, English spelling (official SNK spelling where one exists), sex as shown
   by the script, role, relations, how they address the protagonist and each other. Mark unsure readings.
3. `## Routes` - per route file: the plot in 6-15 lines with its turns, reveals and ending, in order. Say which line facts
   change who knows what (disguises, secrets, a ghost, a lie). Mark reveals `REVEAL:` so no translator gives them away early.
4. `## Common events` - 1-2 lines per block of event files on what happens there and running gags (with ids).
5. `## Voices` - a table `| Speaker | JP markers | English devices |` for the protagonist, every heroine and every side
   character with 10+ lines. Devices must be concrete (words, tags, contractions or none, sentence shape), not adjectives.
   Verbal tics need one fixed English device each.
6. `## Terms` - a table `| JP | EN | max | notes | Avoid |`: names, nicknames, places, schools, moves, songs, food, film titles,
   in-jokes, fixed phrases that come back (give the exact English line for repeated catchphrases). One row per term, JP
   forms split with ` / ` and English forms in the same order. Leave out a JP form that is also a common word.
7. `## Example pairs` - 12 to 15 `| id | speaker | JP | EN |` rows in the voices you defined (id as `G/EVnnn/NNNN`), covering all main
   speakers. English rules: honorifics kept and hyphenated (-san, -kun, -chan, -senpai), given name first, no quotation
   marks around speech, thoughts in ( ), sound effects `*Slam!*`, `...` for ‥‥, a real `—` for a dash.

Quote the Japanese for anything a translator could get wrong. Do not translate the script, edit other files, or dispatch
subagents. Final message: file written, plus any reading or plot point you are unsure of (short list).
