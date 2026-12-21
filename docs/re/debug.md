# Built-In Debug Menu & Warp Recon

Findings below are **verified** by ARM9 disassembly, `.rodata` dumps, live DeSmuME runs, and `scene_states.py regen`.

## Top-Level App & Scene Manager Hierarchy

- **Top-level App State struct (`0x02045330`):**
  - `+0x00` (`0x02045330`): `next_state` (write to transition top-level state)
  - `+0x08` (`0x02045338`): `current_state` (`0`=Splash, `1`=Attract Movie, `2`=Game Select, `3`=`GameSceneMgr`)
  - `+0x0C` (`0x0204533C`): `game_id` (`0`=Game 7, `1`=Game 8, `2`=Game 9)
  - `+0x10` (`0x02045340`): heap pointer to `GameSceneMgr` (valid when `current_state == 3`)
  - `+0x18` (`0x02045348`): `special_flag` (`0`=normal, `1`=Special Scenario / omake)
- **`GameSceneMgr` (vtable `0x0203BB70`, base class `BaseMgr` `0x020131B4`):**
  - `+0x1C + 4*i`: child scene pointers (`0..5`)
    - `0`: Title / Main Menu (`0x0201B280`)
    - `1`: Scenario Player (`0x020402C8` / `0x0203FFA8` / `0x020404D0`, base `0x0202101C`; starts with Name Entry when `SCEN_MODE == 0`)
    - `2`: Extra Mode — Album / Endings / Sound (`0x0203D95C` / `0x0203D634` / `0x02040944`, base `0x0201C014`)
    - `3`: Save / Load / Config (`0x0204194C`)
    - `4`: Backlog (`0x02041A2C`)
    - `5`: **Built-In Debug Menu** (`0x02042148`, size `0x64`, instantiated at `0x02015EA0..0x02015EC0`)
  - `+0x34`: active child pointer; `+0x38`: active child index (`0..5`)
  - **Clean child switch:** hook `BaseMgr::update` at **`0x02013230`** (`cmp r6, #0x64`), check `r4 == *(u32*)0x02045340`, write `[cur + 0x0C] = target_child`, set `r6 = 0x64`. Fires reliably under DeSmuME QA fork JIT (no `--debugger` needed).

## Built-In Debug Menu (`child 5`, vtable `0x02042148`)

- **Confirmed working live** (`work/states/g7_debug.png`, `g8_debug.png`, `g9_debug.png`).
- **Capabilities** (from `.rodata` labels at `0x02041A4C..0x0204225B`): System (version, scenario `EV%03d`, date/time, location, hidden chars, msg speed, CG/ending/BGM flags), Flags, Variables, Affection (`L/R` pages). Controls: `A` confirm, `B` menu, `SELECT` exit.

## Scenario `.sbd` Loading & Logical ID Mapping

- Loader pointer: `0x022461BC` -> `ScenarioLoader*`; loaded logical ID stored at `[ptr + 0x1C]`.
- Loaders (vtable `+0x08`, take `r1 = logical_id`):
  - Game 7: `0x0201A958` (vtable `0x0203C294`). `logical_id = ev + 0x5B`, minus `1` for each `ev >= 0xC5, 0xEA, 0xF7, 0xFA`. (`EV000`=`91`, `EV001`=`92`.)
  - Game 8: `0x0201B118` (vtable `0x0203C2D0`). `logical_id = ev + 0x5B`, minus `1` if `ev >= 0xCB`. (`EV000`=`91`, `EV001`=`92`.)
  - Game 9: `0x0202C594` (vtable `0x020405D4`). `logical_id = ev + 0x47`. (`EV000`=`71`, `EV001`=`72`.)
- `SCEN_MODE` (`0x0224859C`): `0`=New Game, `1`=Load/Continue (verified live: loading slot 1 sets `mode=1`, `ev=91`, surname `草薙` at `0x02246398`), `3`=Special Scenario.
- **Note on DeSmuME JIT:** overriding `r1` at the loader entry requires `--debugger` on DeSmuME QA fork (`EV=<n>` with `g7_ev`/`g8_ev`/`g9_ev`); verified live (`g7_ev001` -> Kula classroom scene `5/12`).

## String Viewer (in `tools/debug/warp.lua`)

- Hooks the 3 text-preparation routines right before `ldr rX, [obj, #0x1bc]` and restores `[obj + 0x1bc]` at the epilogue (pass `--debugger`):
  - Game 8: entry `0x0202A65C` (`r9`), exit `0x0202AB3C`
  - Game 7: entry `0x0202AEA4` (`r9`), exit `0x0202B390`
  - Game 9: entry `0x0202B6FC` (`r10`), exit `0x0202BB80`
- Pass `--var "VIEW_HEX='<hex>'" --var "VIEW_ID='<label>'"` to inject any raw Shift-JIS/ASCII string into the game's real dialogue box (scratch buffer `0x023DF800`). Verified live with `smoke_ascii`.

## Saves & Key RAM Addresses

- **Save editor & layout:** `tools/debug/save.py`, `tools/debug/save_layout.md` (8 KB EEPROM, `SVC_GetCRC16` CRC-16/Modbus u32 LE at record end; system `0x0000..0x0047`, Game 7 `0x0048`, Game 8 `0x0750`, Game 9 `0x0E58`, 10 × `0xB4` slots/game).
- **RAM mirrors:** `0x022478C0` system block (`+0x06` msg speed, `+0x0C..+0x43` CG/ending/BGM/clear flags), `0x022463A8`/`0x02246AB0`/`0x022471B8` save slot caches, `0x02246398` surname (8 B), `0x022463A0` given name (8 B), `0x022461D8` speaker ID.
- **Attract-movie name banners (verified live 2026-12-21):** the attract movie heroine nameplates are the existing `/com/a_obj_02..04` assets listed in `docs/re/graphics.md` §5; no missed graphics-text assets.
