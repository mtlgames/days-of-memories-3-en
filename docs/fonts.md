# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| none (`/com/1212.NFTR` from the ROM, edited in place by `tools/font_en.py`) | the game itself; extra glyphs drawn for this project | game's own, only shipped as a patch | yes | all text | trimmed widths, `M W m w`, punctuation and accents |
| `SMALL` 5x5 bitmap in `tools/letter.py` | drawn for this project | project art | yes | small graphics labels (`com_a_obj_08` tab) | original |
