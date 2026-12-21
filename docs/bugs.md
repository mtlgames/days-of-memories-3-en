# Bugs

Playtester reports: open `- [ ]`, fixed `- [x] (fixed in <build>)`, ruled `- [~]` with reason.
Release-candidate playtests (2026-12-22, build `094b1f64`, from warped opening states `work/pt/start{7,8,9}.dst`, all DoM3 games): Game 7 opening to the rooftop (81 steps), Game 8 opening to the Xiao Lon choice with both options (79 steps), Game 9 opening to the library (76 steps). No untranslated Japanese, garbled text, clipped boxes, wrong speakers or stuck screens in any session. Beyond the openings, every EV file is exercised by the text-coverage sweep (`tools/cover_sweep.py`, `textcover.py`).

- [~] All games: apostrophe draws as an acute accent (`It´s`) and `"` as slanted marks. These are the game's own `/com/1212.NFTR` ASCII glyphs; legible. A font glyph swap would stale the whole tour. Deferred to a post-1.0 patch.
- [~] G7 step 0041 (`7/EV000`): "This Friday, we'll decide the groups" while the date bar reads Fri 5/9 (today). Faithful to the Japanese; story pass `ok`.
- [~] G7 step 0075: "It let me run into Leona and talk her into coming on the trip" (`It` = the earlier incident). Story pass `ok`; wording alternative only.
- [~] G7 step 0067: "What are they being so stubborn about?" Style preference, accepted as is.
- [~] G9 step 0038 (`9/EV000`): Rose's archaic "That failures like you should be here at Seisho Academy..." Intentional noble register; wording alternative only, accepted as is.
- [~] G7 portraits sometimes do not match the speaker, speaker `?` on first appearance, `Asamiya` vs `Athena`: the game's own behaviour.
- [~] G8 step 0005 "...and.." ellipsis: three dots typed in the script; interrupted-speech render, not a bug.
