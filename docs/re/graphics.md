# Graphics-Text Survey

Surveyed **2026-12-21** via complete static rendering of all **75 BG (`NCGR/NCLR/NSCR`)** and **46 OBJ (`NCGR/NCLR/NCER`)** UI/HUD assets in `/com/`, `/7/sys/`, `/8/sys/`, `/9/sys/`, and `/omake/sys/` (`work/recon_gfx/`), visual inspection of all contact sheets (`sheet_bg_1..5.png`, `sheet_obj_1..4.png`), and the `ocr_jp.py` backstop (121 rendered PNGs, 31 flagged — 100% matching visual survey).

Policy per `docs/decisions.md` **D5**: *Translate all (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version.* All logos already carry large English titles ("Days of Memories" / "Days of Memories 3") with Japanese subtitles underneath.

## 1. Title Screens, Logos & Main Menu

| Asset(s) | Format | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/com/bg_05.{NCGR,NCLR,NSCR}` | BG 8bpp | `Days of Memories 3` + katakana `デイズ オブ メモリーズ 3` | Compilation logo (remove/translate katakana ruby per D5) |
| `/omake/sys/subbg_04.{NCGR,NCLR,NSCR}` | BG 8bpp | Faded `Days of Memories 3` watermark logo | Matches `/com/bg_05` |
| `/7/sys/LOGO.{NCGR,NCLR,NSCR}`, `/com/bg_02.{NCGR,NCLR,NSCR}`, `/7/sys/subbg_01.{NCGR,NCLR,NSCR}` | BG 8bpp | `Days of Memories` + `僕と彼女と古都の恋` | Game 7 logo, card & faded watermark |
| `/8/sys/LOGO.{NCGR,NCLR,NSCR}`, `/com/bg_03.{NCGR,NCLR,NSCR}`, `/8/sys/subbg_02.{NCGR,NCLR,NSCR}` | BG 8bpp | `Days of Memories` + `風舞う都でつかまえて！` | Game 8 logo, card & faded watermark |
| `/9/sys/LOGO.{NCGR,NCLR,NSCR}`, `/com/bg_04.{NCGR,NCLR,NSCR}`, `/9/sys/subbg_03.{NCGR,NCLR,NSCR}` | BG 8bpp | `Days of Memories` + `世界で一番熱い冬` | Game 9 logo, card & faded watermark |
| `/com/obj_02.{NCGR,NCLR,NCER}` | OBJ | Game 7/8/9 scenario-select card mini-logos (normal + selected) | Match `LOGO` subtitles |
| `/com/obj_01.{NCGR,NCLR,NCER}` | OBJ | `ニューゲーム`, `コンティニュー`, `ロードゲーム`, `エキストラ` (normal, disabled, selected) | Translate (`New Game`, `Continue`, `Load Game`, `Extra`) |

## 2. Name Entry Screen

| Asset(s) | Format | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/com/namebg_01.{NCGR,NCLR,NSCR}` | BG 8bpp | `プレイヤー名入力`, `名字`, `名前`, `上記の者は本校生徒であることを証明する`, `○○△△年口月○日 発行` | Translate student ID card labels (verified live in `work/qa/smoke/final.png`) |
| `/com/nameobj_02.{NCGR,NCER}` (+ `nameobj_01.NCLR`) | OBJ | `かな・漢字`, `英数字・記号`, `決定`, `デフォルト`, `消す` (3/2 states) | Translate tabs & buttons |

## 3. Save/Load, Config, Overwrite Dialog & In-Game HUD

| Asset(s) | Format | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/7/sys/subbg_03.{NCGR,NCLR,NSCR}` | BG 8bpp | `データを上書きします。よろしいですか？` | Translate confirm dialog (shared by all 3 games; also load and erase-all: the ARM9 draws the verb over a 36x12 gap at (96,69), see `engine_en.md`) |
| `/7/sys/subobj_01.{NCGR,NCLR,NCER}` | OBJ | `セーブ`, `ロード`, `メッセージ速度`, `普通`, `速い`, `ページ`, `1ページ`, `2ページ`, `3ページ`, `タイトルに戻る`, `はい`, `いいえ` (normal + selected) | Translate all save/load/config sprites |
| `/7/sys/obj_01.{NCGR,NCLR,NCER}` | OBJ | Date HUD: `月`, `日`, weekdays `(日)`..`(土)`, `それから` | Translate weekday labels & epilogue banner |
| `/9/sys/obj_01.{NCGR,NCLR,NCER}` | OBJ | Date HUD: weekdays `(日)`..`(土)`, `それから` | Translate weekday labels & epilogue banner |
| `/7/sys/obj_02.{NCGR,NCLR,NCER}` | OBJ | Dialogue buttons: `早送り`, `ログ`, `コンフィグ` (normal + pressed) | Translate (`Skip`/`Fast`, `Log`, `Config`); `TOUCH SCREEN` already English |
| `/9/sys/obj_02.{NCGR,NCLR,NCER}` | OBJ | Dialogue buttons: `早送り`, `ログ`, `コンフィグ` (normal + pressed) | Translate (`Skip`/`Fast`, `Log`, `Config`); `TOUCH SCREEN` already English |

## 4. Location Name Banners (`obj_03_*`) & Map Location Tags (`obj_04_*`)

| Asset(s) | Format | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/7/sys/obj_03_01.{NCGR,NCER}` | OBJ | `グラウンド`, `教室`, `スタジオ`, `図書室`, `食堂`, `屋上`, `星翔学園バス内`, `星翔学園`, `観光バス` | Top-screen / header location labels |
| `/7/sys/obj_03_02.{NCGR,NCER}` | OBJ | `神閣寺`, `壬無月映画村`, `祇園`, `裏百八式鳥居`, `トロッコ列車`, `法曜寺・七重塔`, `地獄門`, `七重塔内部` | Game 7 location labels |
| `/7/sys/obj_03_03.{NCGR,NCER}` | OBJ | `雪の間`, `月の間`, `花の間`, `ロビー`, `広間`, `大浴場`, `ロビー裏`, `旅館` | Game 7 inn location labels |
| `/7/sys/obj_04_01..03.{NCGR,NCER}` | OBJ | Map tags (3 states each: blue/orange/dark): `グラウンド`, `図書室`, `屋上`, `スタジオ`, `食堂`, `教室`, `座席1`..`座席6`, `広間`, `雪の間`, `月の間`, `花の間`, `大浴場`, `ロビー` | Game 7 interactive map tags |
| `/8/sys/obj_03_01.{NCGR,NCER}` | OBJ | `グラウンド`, `教室`, `職員室`, `校舎裏`, `購買部`, `屋上`, `覇天高校バス内`, `覇天高校`, `観光バス` | Game 8 location labels |
| `/8/sys/obj_04_01.{NCGR,NCER}` | OBJ | Map tags (3 states): `グラウンド`, `購買部`, `職員室`, `屋上`, `教室`, `校舎裏` | Game 8 interactive map tags |
| `/9/sys/obj_03_01.{NCGR,NCER}` | OBJ | `星翔学園`, `覇天高校`, `ネオジオモール`, `マンション`, `葵花港`, `パオパオカフェ`, `街並み`, `夜の街並み`, `パーティー会場`, `主人公の部屋`, `地獄門`, `葵花町` | Game 9 location labels |
| `/9/sys/obj_04_01.{NCGR,NCER}` | OBJ | Map tags (3 states): `星翔学園`, `覇天高校`, `ネオジオモール`, `マンション`, `葵花港`, `パオパオカフェ` | Game 9 interactive map tags |

## 5. Extra Mode: Album, Ending, Sound & Character Nameplates

| Asset(s) | Format | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/com/obj_06.{NCGR,NCER}` | OBJ | `アルバム`, `エンディング`, `サウンド` (normal + selected) | Translate (`Album`, `Endings`, `Sound`) |
| `/com/a_bg_01.{NCGR,NCLR,NSCR}` | BG 8bpp | `アルバム`, `誕生日`, `年齢`, `血液型`, `身長`, `イベントCG閲覧率` | Translate profile labels & CG completion |
| `/com/e_bg_01..03.{NCGR,NCLR,NSCR}` | BG 8bpp | `エンディング`, `エンディング閲覧率`, + Game 7/8/9 logo | Translate headers + logo subtitles |
| `/com/s_bg_01..03.{NCGR,NCLR,NSCR}` | BG 8bpp | `サウンド`, + Game 7/8/9 logo | Translate header + logo subtitles |
| `/com/a_obj_02.{NCGR,NCLR,NCER}` | OBJ | Game 7 heroine nameplates: `麻宮アテナ`, `アンヘル`, `クーラ・ダイアモンド`, `ウィップ`, `神鷺みさと`, `レオナ`, `リムルル` | Official SNK spellings |
| `/com/a_obj_03.{NCGR,NCLR,NCER}` | OBJ | Game 7 heroine nameplates: `笑龍`, `ナコルル`, `神鷺はるか`, `真鏡名ミナ`, `不知火舞`, `ユリ・サカザキ` | Official SNK spellings |
| `/com/a_obj_04.{NCGR,NCLR,NCER}` | OBJ | Game 9 heroine nameplates: `一条あかり`, `麻宮アテナ`, `ナコルル`, `高嶺響`, `双葉ほたる`, `不知火舞`, `滝田玲奈`, `ローズ`, `初代アテナ` | Official SNK spellings |
| `/com/a_obj_06.{NCGR,NCLR,NCER}` | OBJ | Game 7 album tabs (normal + selected): `アテナ`, `アンヘル`, `ウィップ`, `クーラ`, `みさと`, `レオナ`, `リムルル`, `その他` | Translate |
| `/com/a_obj_07.{NCGR,NCLR,NCER}` | OBJ | Game 8 album tabs (normal + selected): `シャオロン`, `はるか`, `舞`, `ミナ`, `ユリ`, `ナコルル`, `その他` | Translate |
| `/com/a_obj_08.{NCGR,NCLR,NCER}` | OBJ | Game 9 album tabs (normal + selected): `あかり`, `アテナ`, `ナコルル`, `響`, `ほたる`, `舞`, `玲奈`, `ローズ`, `その他`, `初代アテナ` | Translate |

## 6. Verified Non-Text / Already English Assets (Out of Scope)

- **Already English:** `/com/snk.*`, `/com/snklogo.*`, `/com/obj_02_2.*` (`Special Scenario`), `/com/a_bg_02.*` (`TOTAL %`), `/com/a_obj_01.*` & `/com/a_obj_05.*` (digits `0-9`), `TOUCH SCREEN` in `obj_02`.
- **Art / frames / maps / icons only:** `/7/sys/map_01..04`, `/8/sys/map_01..03`, `/9/sys/map_01`, `win_01..04`, `obj_05*`, `obj_06`, `com/bg_07..09`, `com/wipe`, `com/a_bg_03..04`, `com/e_bg_04`, `com/s_bg_04`, `com/namebg_02..04`, `com/nameobj_01`, `com/e_obj_*`, `com/s_obj_*`, `com/obj_03..05`, `omake/sys/obj_06`, `/com/a_07..09_*` (CG thumbnails), `/7,8,9/bg/*`, `/7,9/chr/*`, `/7,8,9/ev/*`.
- **Boot-time save-init message:** drawn from ARM9 text strings (`0x0203BC68..0x0203BD80`), not graphics.
- **Attract-movie name banners (verified live 2026-12-21):** confirmed to use `/com/a_obj_02..04` (§5); no additional graphics-text assets found (`work/qa/attract/sheet*.png`).
