# Text Format, `.sbd` Bytecode & ARM9 String Tables

All `.sbd` findings are **verified** by parsing **679 / 679** `.sbd` files with **0 failures**, **0 bad jumps**, **0 bad string references**, **0 invalid Shift-JIS pairs**, and **100.00% string-pool coverage** (`1,692,028 / 1,692,028` bytes, `0` unreferenced non-NUL bytes). ARM9 findings are **verified** by disassembly and pointer-table dumps.

## `.sbd` Scenario Bytecode & String Pools (679 files)

- Loaded via `snprintf("%d\\snr\\EV%03d.sbd")` in 3 subclasses sharing base class `0x02018164`:
  - Game 7: vtable `0x0203C294`, loader `0x0201A958` (254 files, 12,470 unique strings)
  - Game 8: vtable `0x0203C2D0`, loader `0x0201B118` (215 files, 10,553 unique strings)
  - Game 9: vtable `0x020405D4`, loader `0x0202C594` (210 files, 16,888 unique strings)
  - **Total: 679 files, 39,911 unique strings.**
- Largest original `.sbd`: `/9/snr/EV182.sbd` (`31,958` bytes = `0x7CD6`).
- Longest original string: `113` bytes (`/7/snr/EV037.sbd` @ `0x32A`).

### File Structure

- **Header (5 bytes):** `01 <size:u16 LE> 05 00` (`size == len(file)` verified on 679/679 files).
  - **Rebuild note:** `size`, jump targets, and string offsets are **16-bit LE**. Keeping English in **1-byte ASCII** (after patching the ASCII->fullwidth conversion in Phase 5) keeps files compact; check `<= 0xFFFF` (or `<= 0x7FFF` if treated signed — verify in Phase 5!).
- **Code section** (`offset 5` up to `min(string_ref_offsets)`):
  - `0x00 <target:u16>`: branch if false (1,271 total)
  - `0x01 <t1:u8 v1:u16> <t2:u8 v2:u16>`: condition compare (1,379 total; 7 bytes)
  - `0x02 <target:u16>`: unconditional jump (674 total)
  - `0x03 <sub:u8> <argc:u8> (<type:u8> <val:u16>)*argc`: VM call (67,737 total)
    - Arg types: `0` (imm, 45,746), `1` (var, 4,451), `2` (other, 188), **`3` (u16 string byte offset into this file, 39,719)**.
    - Only two call opcodes carry string refs: **`03 00 argc=1`** (dialogue text, 39,121) and **`03 02 argc=1`** (choice menu, 598; options separated by `#` / `0x23`).
  - `0x04 <target:u16>`: branch if true / OR (5 total)
  - `0x05 <target:u16>`: branch / block jump (85 total)
  - `0x40`: section/marker (680 total; 1 byte)
  - `0x41`: block end / return (679 total; 1 byte — note **14 files** have **two** `0x41` bytes because a second code block follows the first! Always determine `code_end = min(string_ref_offsets)`, never stop at the first `0x41`.)
- **String pool** (`code_end..EOF`): NUL-terminated (`0x00`) Shift-JIS strings. Every non-NUL byte is referenced by `type 0x03` args.

### `.sbd` Text Control Codes (verified from ARM9 `0x0202A63C..0x0202A9CC`)

Three copies of the text-preparation routine exist at `0x0202A63C`, `0x0202AEA0` (approx), and `0x0202B6F0` (approx) — all three contain the same parser + ASCII-to-fullwidth converter! Output buffer is at `obj + 0x48` (space up to `obj + 0x1BC` = **372 bytes**; verify exact struct layout in Phase 5).

| Byte(s) | Effect (verified from disassembly) | Count |
|---|---|---:|
| `0x0A` | Line break (copied to output) | 39,317 |
| `0x0B` | End-of-page / wait marker (copied to output) | 39,313 |
| `0x0C` | Ignored (skip 1) | 0 |
| `0x0D` | Emits `0x0A` (newline) | 3 |
| `0x0E <b1>` | Skip 2 bytes | 0 |
| `0x0F` | Insert player **surname** from RAM `0x02246398` (default `仙道` at `0x020392E8`) | 693 |
| `0x10` | Insert player **given name** from RAM `0x022463A0` (default `葵` at `0x020392E4`) | 1,576 |
| `0x11 <arg>` | Insert character nickname by virtual call `[obj+0x20]` (`0x020400AC..0x020400E4`: シャオロンくん / 神鷺くん / 真鏡名くん / サカザキくん / 不知火くん) | 4 |
| `0x12..0x16` | Skip 1 byte | 3 (`0x15`, `0x16`) |
| `0x17 <b1 b2 b3>` | Skip 4 bytes | 0 |
| `0x18` | Skip 1 byte | 0 |
| `0x19 <b1>` | Skip 2 bytes | 0 |
| `0x1A <id>` | Set speaker ID (`*(u32*)0x022461D8 = id`), skip 2 | 37,659 |
| `0x1B` | If followed by `81 75` (`「`) or `81 77` (`『`), skip 3; else skip 1 | 39,313 |

- **CRITICAL Phase 5 note (`0x0202A920..0x0202A9A0`):** All 3 parser copies explicitly **convert 1-byte ASCII `0-9`, `A-Z`, `a-z` to 2-byte fullwidth Shift-JIS `0x82 0x4F..0x9A`!** Patch these 3 checks out so English stays compact 1-byte ASCII using `/com/1212.NFTR`'s proportional glyphs.

## ARM9 String Tables (verified by pointer-table scan)

Note: ARM7 contains **0** Japanese strings. All non-`.sbd` text lives in ARM9 `.rodata` (plus the 6 default protagonist names at `0x020392B4..0x02039B24`). Verified by `tests/test_extract.py` (full ARM9 pointer sweep + unmasked `.rodata` kana-run scan + byte-exact `tbl.py` roundtrip on all 600 extracted entries, 0 `[XX]` escapes).

| Address Range | Count / Size | Contents | Notes |
|---|---|---|---|
| `0x020392E4` / `0x020392E8` | 2 strings | Game 7 default protagonist name: `葵` (given) / `仙道` (surname) | RAM buffers `0x02246398` (surname) and `0x022463A0` (given) are **8 bytes apart**! Evaluate widening in Phase 5. Literal refs in `protagonists.json`. |
| `0x020392B4` / `0x020392BC` | 2 strings | Game 8 default protagonist name: `順平` (given) / `周防` (surname) | Discovered via literal pool `0x020268AC`/`0x020268BC` in Phase 4. |
| `0x02039B18` / `0x02039B20` | 2 strings | Game 9 default protagonist name: `篤志` (given) / `香坂` (surname) | Discovered via literal pool `0x020268A4`/`0x020268B4` in Phase 4. |
| `0x0203BB08..0x0203BB5C` | 4 strings | Complete / Special Scenario unlock message (`コンプリート`, `おめでとうございます！`, `「スペシャルシナリオ」`, `が追加されました！`) | |
| `0x0203BC58..0x0203BC68` | 4 ptrs -> `0x0203BC68..0x0203BD80` | Save/backup errors & init prompts | Corrupt, initializing, read error, write error |
| `0x0203BD90` | 1 string | `初期化` (Initialize button label) | Drawn on `7/sys/subbg_03` confirm dialog |
| `0x0203D1FC..0x0203D2D8` | 55 ptrs -> `0x0203D00C..0x0203D1FC` | Game 7 speaker names | Index 0=`名字`, 1=`名前`, 2=`アテナ`, ..., 54=`""` |
| `0x0203CEA4..0x0203D008` | 89 ptrs -> `0x0203CB64..0x0203CEA4` | Game 8 speaker names | Index 0=`名字`, 1=`名前`, 2=`アテナ`, ..., 88=`""` (NULL at `0x0203D008`) |
| `0x0204113C..0x02041274` | 78 ptrs -> `0x02040E70..0x0204113C` | Game 9 speaker names | Index 0=`名字`, 1=`名前`, ..., 77=`""` |
| `0x0203D8D0..0x0203D8F0` | 8 ptrs (7 non-empty + 1 `""`) | Game 7 heroine profiles | Ref `0x0201BF20` |
| `0x0203D8F0..0x0203D954` | 25 ptrs | Game 7 ending + sound track titles | Ref `0x0201BFB0`; NULL at `0x0203D954` |
| `0x0203D5A8..0x0203D5C8` | 8 ptrs (6 non-empty + 2 `""`) | Game 8 heroine profiles | Separate table from titles (ref `0x0201BDB0`) |
| `0x0203D5C8..0x0203D62C` | 25 ptrs | Game 8 ending + sound track titles | Ref `0x0201BE7C`; NULL at `0x0203D62C` |
| `0x020408A8..0x020408D0` | 10 ptrs (9 non-empty + 1 `""`) | Game 9 heroine profiles | Ref `0x0202C680` |
| `0x020408D0..0x0204093C` | 27 ptrs | Game 9 ending + sound track titles | Ref `0x0202C71C`; NULL at `0x0204093C` |
| `0x0203DA5C..0x0203DAD0` | 4 strings | `？？？？？？？？` (×2), ending prompt (`見たいエンディングを選んでください。`), sound prompt (`聴きたいサウンドを選んでください。`) | |
| `0x0203DDD8..0x0203DE98` | 48 ptrs | Name-entry kana/kanji picker tables (`あいうえお...`, `ＡＢＣＤＥ...`, kanji rows) | Marked `data` in `data_tables.json`; ref `0x02038518` |
| `0x0203DEA0..0x0203DEBC` | 7 ptrs | **NDS Staff Credits** (`$c\x0e` / `$c\x0f` color codes) | Translate per D3; ref `0x02029F3C` |
| `0x0203DEBC..0x0203DF04` | 18 ptrs | Kinsoku (line-break prohibited) characters | Marked `data` in `data_tables.json`; ref `0x0202A488` |
| `0x0204010C..0x02040130` | 9 ptrs | **Game 7 Original Staff Credits** | Translate per D3; ref `0x0202B5FC` |
| `0x0203FE10..0x0203FE34` | 9 ptrs | **Game 8 Original Staff Credits** | Translate per D3; ref `0x0202ADA4` |
| `0x02040348..0x0204036C` | 9 ptrs | **Game 9 Original Staff Credits** | Translate per D3; ref `0x0202BE00` |
| `0x0203FBD8` | 1 string | `移動先を選んでください。` (map move prompt) | |
| `0x0203FC2C..0x0203FC64` | 2 strings | `メニューからエキストラが` / `選択できるようになりました。` (Extra unlocked) | |
| `0x0203FC68..0x0203FD2B` | 7 strings | Name-entry prompts (`名字`, `名前`, `名字`×2 at `0x0203FCC8`/`0x0203FCD0`, `を入力してください。`, `最大３文字です。`, `最初からはじめる#%d月%d日からはじめる`) | Update max-char text if widened in Phase 5 |
| `0x0203FDAC..0x0203FDD0` | 2 strings | `& Thanks for` / `      playing you!` (already English; note typo `playing you!`) | |
| `0x020400AC..0x020400F0` | 5 strings | Nickname suffixes (`シャオロンくん`, `神鷺くん`, `真鏡名くん`, `サカザキくん`, `不知火くん`) | Used by `0x11` control code |
| `0x02040310..0x02040348` | 6 strings | Game 8 extra speaker/protagonist labels (`麻宮アテナ`, `クーラ`, `レオナ`, `神鷺みさと`, `アンヘル`, `私`) | Literal pool `0x0202B3A8..0x0202B3BC` |
| `0x02041964..0x0204198C` | 10 ptrs | Fullwidth digits `０`..`９` | Ref `0x0202E8E4` |
| `0x0204198C..0x02041A1E` | 9 strings | Save/load prompts (`ロード`, `※データが破損しています`, `／`, `それから`, `地獄門`, `篇`, `ロード`/`セーブ`, `するファイルを選んでください。`) | |
| `0x02041D0C..0x02041EBC` + `0x02042160..0x0204225B` | 6+101 ptrs + 7 strings | **Built-in Debug Menu** strings (`システム`, `フラグ`, `変数`, `好感度`, `A : 決定`, `SELECT : 終了`, etc.) | Marked `data` in `data_tables.json`; see `docs/re/debug.md` |

- **Relocation space:** 9.12 MiB of `0xFF` padding at end of ROM, or expand ARM9 / place relocated strings in a resident autoload block at `0x02251020` (raising `arenaLo`).
