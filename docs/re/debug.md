# Built-In Debug Menu & Warp Recon

Findings below are **verified** by ARM9 disassembly and `.rodata` string dumps.

## Built-In Debug Menu (already in retail ARM9!)

- **Vtable:** `0x02042148` (entries: `0x02031774`, `0x02015D14`, `0x0202FD80`, `0x0202FECC`, `0x0202FF28`, `0x020304EC`).
- **Instantiated inside the scene manager constructor** at `0x02015EA0..0x02015EC0` (size `0x64`, stored at `[manager + 0x50]`).
- **Render/update entry:** `0x020304EC` (uses `0x020453A0` canvas + Japanese strings at `0x02041D0C..0x0204225B`).
- **Confirmed capabilities** (from its `.rodata` labels at `0x02041A4C..0x0204225B`):
  - **System (`システム`):** version, scenario number (`シナリオ番号`, formatted `%d (EV%03d)`), date/time (`時刻`), location (`場所`), hidden characters (`隠しキャラクタ`), map type/result, message speed, CG completion (`イベントCG閲覧状況`), ending counter & flags (`エンディング到達フラグ`), BGM played flags.
  - **Flags (`フラグ`):** toggle system flags `0..4` and event flags.
  - **Variables (`変数`):** edit arbitrary integer variables (`←→` change value, `X/Y` move digit).
  - **Affection (`好感度`):** per-character affection editor (`%s好感度`, `L/R` page switch).
  - **Controls:** `A : 決定`, `B : メニュー`, `SELECT : 終了`.

## Phase 2 Plan

1. Find the exact scene-switch index/flag for `[manager + 0x50]` (DebugMenu) and/or call the `.sbd` scenario loader directly from `tools/debug/warp.lua`.
2. Verify direct scenario warping (`EV000..EV253` for Game 7, `EV000..EV214` for Game 8, `EV000..EV209` for Game 9) plus Extra mode (Album / Ending / Sound) and save-edit tests (`--sav-cases`).
3. Verify the exact game-mode ID, scenario ID, and player-name RAM addresses (`0x02246398` surname, `0x022463A0` given name, `0x022461D8` current speaker ID, `0x022461BC` scenario manager pointer).
