# ROM Map, Filesystem, Compression & Memory Layout

Addresses and sizes are for `rom/Days of Memories 3 (Japan).nds` (33,554,432 bytes = 32.00 MiB, SHA-1 in `rom.sha1`: `bd215b48bf955d09ddd06061dd3d8b88286a0428`).

## Prior Work

- **No complete English fan translation exists** (web search 2026-12-21). Only sporadic GBAtemp discussions and stalled attempts exist; no public `.sbd` script or font tools exist.
- **Different engine from the first DS compilation** (`../days-of-memories-en`): *Days of Memories 3* does **not** use LZ10, `.mes`, `Font_DOM`, or ARM9 overlays. Everything uses standard uncompressed NitroSDK formats (`NCGR`, `NCLR`, `NSCR`, `NCER`, `NANR`, `NFTR`, `SDAT`), Shift-JIS text, and custom `.sbd` bytecode scenarios.
- **Compilation contents** (verified from NitroFS & logos): 3 mobile visual novels bundled on one DS cartridge:
  1. `7` — *Days of Memories ~Boku to Kanojo to Koto no Koi~* (`僕と彼女と古都の恋`)
  2. `8` — *Days of Memories ~Kaze Mau Miyako de Tsukamaete!~* (`風舞う都でつかまえて！`)
  3. `9` — *Days of Memories ~Sekai de Ichiban Atsui Fuyu~* (`世界で一番熱い冬`)
  4. `omake` — Bonus / Special Scenario (`Special Scenario` card in `com/obj_02_2`).

## NDS Header & Binaries (verified via `ndspy` + `ndsrom.py`)

| Field | Value | Notes |
|---|---|---|
| Title / Game Code / Maker | `DOM3` / `C63J` / `H4` (SNK Playmore) | Version 0 |
| Identity repack | `ndsrom.py "rom/Days of Memories 3 (Japan).nds"` -> `identical` | Verified (exit 0) |
| Used ROM size | `0x16E2624` (22.88 MiB) | Header `+0x80` |
| **Trailing ROM free space** | `0x16E2624..0x2000000` (**9.12 MiB** of `0xFF` padding) | Ample room for expansion / relocation |
| ARM9 | RAM `0x02000000`, entry `0x02000800`, len `0x42898` | **Uncompressed** (`compressed_static_end == 0`; `sdk_version = 0x04027531`) |
| ARM9 `postData` | `2106c0de 9c0b0000 00000000` (12 bytes) | Module params at offset `0xB9C` (`0x02000B9C`) |
| ARM9 Overlays | **0 overlays** | All game code resides in ARM9 |
| ARM7 | RAM `0x02380000`, entry `0x02380000`, len `0x26F28` | Uncompressed; 0 overlays; 0 Japanese strings |

### ARM9 Static, Autoloads & Main RAM Arena (verified via module params & disassembly)

| Region | RAM Start | RAM End | Size | Notes |
|---|---|---|---|---|
| ARM9 Static | `0x02000000` | `0x02042280` | `0x42280` | Code + rodata + data (`0x02042280..0x02042898` autoload table/info) |
| ARM9 BSS | `0x02042280` | `0x02251020` | `~2.06 MiB` | Static zero-initialized RAM |
| Autoload 0 (ITCM) | `0x01FF8000` | `0x01FF85A0` | `0x5A0` | BSS `0` |
| Autoload 1 (DTCM) | `0x027E0000` | `0x027E0080` | `0x60` + `0x20` BSS | |
| **Main RAM Arena (heap)** | **`0x02251020`** | **`0x023E0000`** | **`~1.56 MiB`** | `arenaLo` literal at `0x02004B4C` (also `0x02000BAC`), `arenaHi` at `0x02004B54` (also `0x02004AA0`) |

## NitroFS Layout (verified via full `ndspy` tree walk)

Total files: **2,537** named files in FNT, **all uncompressed** (0 LZ10 files).

| Directory | Files | Total Size | Contents |
|---|---:|---:|---|
| `/` | 1 | 717,568 B | `DoM3_DS.sdat` (audio) |
| `/7/bg`, `/8/bg`, `/9/bg` | 66 + 27 + 27 = 120 | 1,357,984 B | Dialogue backgrounds (22 + 9 + 9 sets of `NCGR/NCLR/NSCR`) |
| `/7/chr`, `/9/chr` | 176 + 116 = 292 | 1,941,646 B | Character portraits (Game 8 reuses portraits from `/7/chr` & `/9/chr`) |
| `/7/ev`, `/8/ev`, `/9/ev` | 336 + 264 + 400 = 1,000 | 13,153,128 B | Event CGs (85 + 66 + 100 entries, including `*S` small thumbnails) |
| `/7/meta`, `/8/meta`, `/9/meta`, `/omake/meta` | 4 + 4 + 4 + 1 = 13 | 9,470 B | Binary table files: `CutIn`, `MapInfo`, `SinarioMap`, `TourInfo` (header `0a 00 00 ...`, no text) |
| `/7/snr`, `/8/snr`, `/9/snr` | 254 + 215 + 210 = 679 | 2,179,752 B | Scenario bytecode + Shift-JIS string pools (`EV000.sbd`..`EV253.sbd`, etc.) |
| `/7/sys`, `/8/sys`, `/9/sys`, `/omake/sys` | 87 + 30 + 52 + 7 = 176 | 1,172,936 B | Logos, map BGs, map tags, HUD sprites, message/choice windows, save/load/config UI |
| `/com` | 256 | 2,047,020 B | `/com/1212.NFTR` (font), shared menu/title/album/ending/sound/name-entry BGs & OBJs, SNK logos |

### File Type Breakdown

- `.sbd`: 679 | `.ncgr`: 481 | `.nclr`: 457 | `.nanr`: 395 | `.ncer`: 395 | `.nscr`: 115 | `(none)` (`meta`): 13 | `.sdat`: 1 | `.nftr`: 1
