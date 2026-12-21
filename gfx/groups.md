# Graphics groups (docs/graphics-brief.md)

Game subtitles (no official English exists; fixed for all graphics and the README):
- Game 7 僕と彼女と古都の恋 -> `Me, Her & Love in Old Kyoto`
- Game 8 風舞う都でつかまえて！ -> `Catch Me in Windswept Kyoto!`
- Game 9 世界で一番熱い冬 -> `The World's Hottest Winter`

## titles
Scenes: `game_select` (cards), `g7_title` `g8_title` `g9_title`, `g7_saveload`.. (faded watermark), Extra endings and sound lists.
- com_bg_05: logo with the katakana ruby デイズ オブ メモリーズ 3 under "Days of Memories 3". The ruby only repeats the English: remove
  it and close the ornament line cleanly behind it.
- omake_subbg_04: the same logo, faded. Same treatment.
- 7_LOGO, com_bg_02, 7_subbg_01: subtitle of game 7. 8_LOGO, com_bg_03, 8_subbg_02: game 8. 9_LOGO, com_bg_04, 9_subbg_03: game 9.
  The English subtitle may run wider than the Japanese (up to the logo's full width, even 10 px past it), one line, same outline and
  shadow colours; the ornaments beside it may be shortened to make room.
- com_obj_02: scenario-select card mini-logos (normal + selected), subtitle about 5 px tall: `small=True` capitals if
  they fit, else remove the subtitle cleanly.
- com_e_bg_01..03: header エンディング -> `Endings`; エンディング閲覧率 -> `Endings Seen`; faded logo with the game's subtitle.
- com_s_bg_01..03: header サウンド -> `Sound`; faded logo with the game's subtitle.
  Headers: the originals are 14 px grey serif; draw them at scale 1 bold or scale 2, grey as the original.

## menus
Scenes: `g7_title`, `g7_extra` (album top page), `g7_name_entry`.
- com_obj_01: ニューゲーム コンティニュー ロードゲーム エキストラ in 3 states -> `New Game` `Continue` `Load Game` `Extra`
- com_obj_06: アルバム エンディング サウンド in 2 states -> `Album` `Endings` `Sound`
- com_namebg_01 (student ID card): プレイヤー名入力 -> `Enter Your Name`; 名字 -> `Surname`; 名前 -> `Name` (drawn left of the ruled lines, values start at
  x=135); 上記の者は本校生徒であることを証明する -> `This certifies that the bearer is a student`; ○○△△年□月○日 発行 -> `Issued: 00/00/00`;
  red seal stamp: decorative kanji, keep as it is.
- com_nameobj_02: tabs かな・漢字 -> `ABC`, 英数字・記号 -> `abc` (the English engine's two pages are capitals and small letters); buttons 決定 -> `OK`,
  デフォルト -> `Default`, 消す -> `Erase`; every state.
- com_a_bg_01 (album profile): アルバム -> `Album`; 誕生日 -> `Birthday`; 年齢 -> `Age`; 血液型 -> `Blood Type`; 身長 -> `Height` (values start at x=183 of the
  screen, labels end before it); イベントCG閲覧率 -> `Event CGs Seen`

## hud
Scenes: `g7_saveload` (save, load, config pages, confirm box), `g7_ev000` `g9_ev000` (date bar, buttons), `g7_title`.
- 7_subbg_03 (confirm box, shared by overwrite, load and erase-all): データを上書きします。よろしいですか？ The game clears the 36x12 px gap at
  (96,69) and prints another verb there (`load` or `erase`, black, the 11 px font, not bold). So draw row 1 as `OK to` ending at
  x=93, then `replace` inside x=96..131 (use `small=True` or track=-1 if it does not fit), then `this data?` from x=134; nothing on row 2,
  or centre the row vertically if the gap allows (the gap itself can't move).
- 7_subobj_01: セーブ -> `Save`; ロード -> `Load`; メッセージ速度 -> `Text Speed`; 普通 -> `Normal`; 速い -> `Fast`; ページ -> `Page`
  (message speed: a whole page at once); 1ページ.. -> `Page 1` `Page 2` `Page 3`; タイトルに戻る -> `Back to Title`; はい -> `Yes`; いいえ -> `No`; every state.
- 7_obj_01, 9_obj_01: weekdays (日)(月)(火)(水)(木)(金)(土) -> `(Sun)` `(Mon)` .. , 24x16 cells: the date bar has room to widen to the
  right only up to the screen edge (x=256), else `small=True`; それから banner -> `Afterward`. Game 7's 月 and 日 between
  the date digits: replace 月 by a `/` (as game 9 already does) and remove 日, in the banner cells and the loose cells.
- 7_obj_02, 9_obj_02: buttons 早送り -> `Skip`, ログ -> `Log`, コンフィグ -> `Config` (normal + pressed); keep the button letters.

## places
Scenes: `g7_ev000` `g8_ev000` `g9_ev000` (banner at the top left of both screens), the map screens of each game.
Banners obj_03_* (white with a dark red outline, drawn at the left end of the date bar): the date starts at x=36 of the right-hand bar, so on the
top screen a banner may be up to about 120 px wide; check the widest one against the bar. Map tags obj_04_* (64x24, three states):
text sits right of the white tab; keep the 64 px tag, narrow (track=-1, not bold) before anything else, never abbreviate.
- 7_obj_03_01: `Schoolyard` `Classroom` `Studio` `Library` `Cafeteria` `Rooftop` `Seisho Academy Bus` `Seisho Academy` `Tour Bus`
- 7_obj_03_02: `Shinkaku-ji` `Minazuki Film Village` `Gion` `Ura 108 Torii` `Trolley Train` `Hoyo-ji Pagoda` `Hell Gate` `Inside the Pagoda`
- 7_obj_03_03 (cells 8..15): `Snow Room` `Moon Room` `Flower Room` `Lobby` `Great Hall` `Bathhouse` `Lobby` `Inn`
- 8_obj_03_01: `Schoolyard` `Classroom` `Staff Room` `Behind School` `School Store` `Rooftop` `Haten High Bus` `Haten High` `Tour Bus`
- 9_obj_03_01: `Seisho Academy` `Haten High` `NeoGeo Mall` `Apartment` `Aoihana Harbor` `Pao Pao Cafe` `Downtown` `Downtown at Night`
  `Party Hall` `My Room` `Hell Gate` `Aoihana`
- 7_obj_04_01: `Schoolyard` `Library` `Rooftop` `Studio` `Classroom` `Cafeteria`; 7_obj_04_02: `Seat 1`..`Seat 6`;
  7_obj_04_03: `Great Hall` `Snow Room` `Moon Room` `Flower Room` `Bathhouse` `Lobby`
- 8_obj_04_01: `Schoolyard` `School Store` `Staff Room` `Rooftop` `Classroom` `Behind School`
- 9_obj_04_01: `Seisho` `Haten High` `NeoGeo Mall` `Apartment` `Harbor` `Pao Pao Cafe`

## names
Scenes: the attract movie after the title screen (nameplates), `g7_extra` and the album pages (tabs). Full names, given name first.
- com_a_obj_02 (white-edged pink script): `Athena Asamiya` `Angel` `Kula Diamond` `Whip` `Misato Kamisagi` `Leona` `Rimururu`
- com_a_obj_03: `Xiao Lon` `Nakoruru` `Haruka Kamisagi` `Mina Majikina` `Mai Shiranui` `Yuri Sakazaki`
- com_a_obj_04: `Akari Ichijo` `Athena Asamiya` `Nakoruru` `Hibiki Takane` `Hotaru Futaba` `Mai Shiranui` `Rena Takita` `Rose` `Athena Hatsushiro`
- com_a_obj_06, 07, 08 (album tabs, normal + selected): the first name as in the Japanese; その他 -> `Others`; 初代アテナ -> `Hatsushiro`
  (tells the two Athenas apart).
