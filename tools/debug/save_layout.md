# Save Layout (`DOM3` — 8 KB EEPROM)

Verified from ARM9 disassembly (`0x02017E08`, `0x02017FA0`, `0x02018B60`, `0x0202F480`, `0x02000266`) and live game-written save `work/saves/base.dsv`.

- **Backup type:** `0x0D01` (`CARD_BACKUP_TYPE_EEPROM_64KBITS` = `0x2000` bytes).
- **DeSmuME `.dsv`:** `8,192` raw EEPROM bytes followed by the `122`-byte `|<--Snip above here` footer.
- **Checksum:** NDS BIOS `SVC_GetCRC16` (CRC-16/Modbus: init `0xFFFF`, reflected poly `0xA001`, no xorout), stored as **u32 LE** at the end of each record.

## Regions

| Offset | Size | Count | RAM Mirror | Notes |
|---|---:|---:|---|---|
| `0x0000..0x0047` | `0x48` | 1 | `0x022478C0` | System block (CRC at `+0x44`) |
| `0x0048..0x074F` | `0xB4` | 10 | `0x022463A8` | Game 7 save slots 0..9 (CRC at `+0xB0`) |
| `0x0750..0x0E57` | `0xB4` | 10 | `0x02246AB0` | Game 8 save slots 0..9 (CRC at `+0xB0`) |
| `0x0E58..0x155F` | `0xB4` | 10 | `0x022471B8` | Game 9 save slots 0..9 (CRC at `+0xB0`) |
| `0x1560..0x1FFF` | `0xAA0` | — | — | Unused padding |

## System Block (`0x0000..0x0047`)

| Offset | Size | Field |
|---|---:|---|
| `+0x00` | 4 | Magic `b"3MOD"` (u32 LE `0x444F4D33`, `'DOM3'`) |
| `+0x04` | 1 | Format version (`1`) |
| `+0x05` | 1 | Last play mode (`0`=New, `1`=Continue, `2`=Load, `3`=Special) |
| `+0x06` | 1 | Message speed (`0`=Normal, `1`=Fast) |
| `+0x07` | 1 | Initialized flag (`1`) |
| `+0x08` | `0x14` | Game 7 metadata & last-slot (`+0x0B`) |
| `+0x0C..0x43` | `0x38` | Per-game save presence, CG viewed flags, ending flags, BGM flags (checked at `0x02015990..0x02015AE4`) |
| `+0x44` | 4 | `SVC_GetCRC16(0xFFFF, bytes[0x00:0x44])` (u32 LE) |

## Save Slot (`0xB4` bytes)

| Offset | Size | Field |
|---|---:|---|
| `+0x00` | 4 | Packed header: bits `0..1` status (`0`=empty, `1`=valid, `2`=corrupt), bits `2..8` year, `9..12` month, `13..17` day, `18..22` hour, `23..28` minute |
| `+0x04` | 8 | Player surname (Shift-JIS, NUL-terminated) |
| `+0x0C` | 8 | Player given name (Shift-JIS, NUL-terminated) |
| `+0x14..+0xAF` | `0x9C` | Scenario ID, date/time, flags, affection & VM state |
| `+0xB0` | 4 | `SVC_GetCRC16(0xFFFF, bytes[0x00:0xB0])` (u32 LE) |
