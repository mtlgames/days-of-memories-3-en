"""Days of Memories 3 save editor (DeSmuME .dsv: 8 KB EEPROM + footer).

Usage:
    python -X utf8 tools/debug/save.py info SAVE.dsv
    python -X utf8 tools/debug/save.py edit SAVE.dsv OUT.dsv [--game 7] [--slot 0]
                                       [--surname TEXT] [--given TEXT]
                                       [--unlock] [--corrupt] [--set OFF=HEX..]
    python -X utf8 tools/debug/save.py selftest

Format (verified from ARM9 0x02017E08, 0x02017FA0, 0x02018B60, 0x02000266):
  - EEPROM size: 0x2000 (8,192 bytes)
  - Checksum: NDS BIOS SVC_GetCRC16 (CRC-16/Modbus, poly 0xA001 reflected, init 0xFFFF, no xorout),
              stored as u32 LE at the end of each record.
  - System block: 0x0000..0x0047 (body 0x44 bytes, CRC32/u32 at +0x44).
  - Save slots (10 per game, 0xB4 bytes each = 0xB0 body + u32 CRC at +0xB0):
      Game 7: base 0x0048 (0x0048..0x074F)
      Game 8: base 0x0750 (0x0750..0x0E57)
      Game 9: base 0x0E58 (0x0E58..0x155F)
"""
import argparse
import struct
import sys

EEPROM_SIZE = 0x2000
FOOTER = b"|<--Snip above here"
SYSTEM = (0x0000, 0x0048)
GAMES = {7: 0x0048, 8: 0x0750, 9: 0x0E58}
SLOT_SIZE = 0xB4
SLOTS_PER_GAME = 10

# Slot body offsets (verified on Game 7 slot 0 from work/saves/base.dsv)
SURNAME_OFF = 0x04
SURNAME_LEN = 8
GIVEN_OFF = 0x0C
GIVEN_LEN = 8


def crc16_modbus(data: bytes, init: int = 0xFFFF) -> int:
    c = init
    for b in data:
        c ^= b
        for _ in range(8):
            c = ((c >> 1) ^ 0xA001) if (c & 1) else (c >> 1)
    return c


def split(path: str):
    d = open(path, "rb").read()
    i = d.find(FOOTER)
    if i >= 0:
        return bytearray(d[:i]), d[i:]
    return bytearray(d), b""


def record(game: int, slot: int):
    if game == 0:
        return SYSTEM
    if game not in GAMES or not (0 <= slot < SLOTS_PER_GAME):
        raise SystemExit(f"invalid game/slot: game={game} slot={slot}")
    return GAMES[game] + slot * SLOT_SIZE, SLOT_SIZE


def valid(raw: bytes, start: int, size: int) -> bool:
    stored = struct.unpack_from("<I", raw, start + size - 4)[0]
    return stored == crc16_modbus(raw[start : start + size - 4])


def fix(raw: bytearray, start: int, size: int) -> None:
    struct.pack_into("<I", raw, start + size - 4, crc16_modbus(raw[start : start + size - 4]))


def encode_name(text: str, length: int = 8) -> bytes:
    b = text.encode("cp932")
    if len(b) >= length:
        raise SystemExit(f"name {text!r} ({len(b)} B) does not fit in {length - 1} B + NUL")
    return b + b"\x00" * (length - len(b))


def info(path: str) -> None:
    raw, footer = split(path)
    s, n = SYSTEM
    magic = raw[s : s + 4]
    ver = raw[s + 4]
    print(f"file {path}: eeprom={len(raw)} B footer={len(footer)} B")
    print(f"system @0x{s:04X}: magic={magic!r} ver={ver} crc={'ok' if valid(raw, s, n) else 'BAD'}")
    for g in (7, 8, 9):
        for slot in range(SLOTS_PER_GAME):
            start, size = record(g, slot)
            status = struct.unpack_from("<I", raw, start)[0] & 3
            if status == 0 and raw[start : start + 16] in (b"\x00" * 16, b"\xff" * 16):
                continue
            sur = raw[start + SURNAME_OFF : start + SURNAME_OFF + SURNAME_LEN].split(b"\x00", 1)[0]
            giv = raw[start + GIVEN_OFF : start + GIVEN_OFF + GIVEN_LEN].split(b"\x00", 1)[0]
            try:
                sname = sur.decode("cp932")
                gname = giv.decode("cp932")
            except UnicodeDecodeError:
                sname, gname = sur.hex(), giv.hex()
            ok = "ok" if valid(raw, start, size) else "BAD"
            print(f"game{g} slot {slot} @0x{start:04X}: status={status} crc={ok} name={sname} {gname}")


def edit(a: argparse.Namespace) -> None:
    raw, footer = split(a.save)
    if len(raw) != EEPROM_SIZE:
        raise SystemExit(f"expected {EEPROM_SIZE} B EEPROM, got {len(raw)} B")
    start, size = record(a.game, a.slot)
    if a.game != 0 and (struct.unpack_from("<I", raw, start)[0] & 3) != 1:
        raise SystemExit(f"game{a.game} slot {a.slot}: not a valid game-written save slot")

    if a.surname is not None:
        raw[start + SURNAME_OFF : start + SURNAME_OFF + SURNAME_LEN] = encode_name(a.surname, SURNAME_LEN)
    if a.given is not None:
        raw[start + GIVEN_OFF : start + GIVEN_OFF + GIVEN_LEN] = encode_name(a.given, GIVEN_LEN)
    for kv in a.set or []:
        off_s, hex_s = kv.split("=", 1)
        off = int(off_s, 16)
        b = bytes.fromhex(hex_s)
        if off + len(b) > size - 4:
            raise SystemExit(f"--set {kv}: out of bounds for record size 0x{size - 4:X}")
        raw[start + off : start + off + len(b)] = b

    if a.unlock:
        # Fill CG/Ending/BGM bitfields in system block (0x0C..0x43) and keep magic/header intact
        for off in range(0x0C, 0x44):
            raw[off] = 0xFF
        fix(raw, *SYSTEM)

    if a.corrupt:
        crc_off = start + size - 4
        struct.pack_into("<I", raw, crc_off, struct.unpack_from("<I", raw, crc_off)[0] ^ 0xFFFF)
    else:
        fix(raw, start, size)

    with open(a.out, "wb") as f:
        f.write(raw)
        f.write(footer)
    print(f"wrote {a.out} (game={a.game} slot={a.slot} crc={'CORRUPTED' if a.corrupt else 'ok'})")


def selftest() -> int:
    # Known vector: ASCII "123456789" -> CRC-16/Modbus = 0x4B37
    got = crc16_modbus(b"123456789")
    assert got == 0x4B37, f"CRC-16/Modbus vector mismatch: 0x{got:04X}"
    buf = bytearray(EEPROM_SIZE)
    buf[0:4] = b"DOM3"
    fix(buf, *SYSTEM)
    assert valid(buf, *SYSTEM)
    s, n = record(7, 0)
    struct.pack_into("<I", buf, s, 1)
    buf[s + SURNAME_OFF : s + SURNAME_OFF + SURNAME_LEN] = encode_name("仙道")
    buf[s + GIVEN_OFF : s + GIVEN_OFF + GIVEN_LEN] = encode_name("葵")
    fix(buf, s, n)
    assert valid(buf, s, n)
    print("save.py selftest ok")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_info = sub.add_parser("info")
    p_info.add_argument("save")
    p_edit = sub.add_parser("edit")
    p_edit.add_argument("save")
    p_edit.add_argument("out")
    p_edit.add_argument("--game", type=int, default=7)
    p_edit.add_argument("--slot", type=int, default=0)
    p_edit.add_argument("--surname")
    p_edit.add_argument("--given")
    p_edit.add_argument("--unlock", action="store_true")
    p_edit.add_argument("--corrupt", action="store_true")
    p_edit.add_argument("--set", action="append")
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "info":
        info(a.save)
    elif a.cmd == "edit":
        edit(a)
    elif a.cmd == "selftest":
        return selftest()
    return 0


if __name__ == "__main__":
    sys.exit(main())
