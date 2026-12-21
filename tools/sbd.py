"""Parser and byte-exact rebuilder for Days of Memories 3 .sbd scenario files.

File format (verified on 679/679 files in rom.sha1):
  - Header (5 bytes): 01 <size:u16 LE> 05 00
  - Code section (offset 5 .. code_end), where code_end = min(string_ref_offsets):
      0x00 <target:u16>                  branch if false
      0x01 <t1:u8 v1:u16> <t2:u8 v2:u16> condition compare (7 bytes)
      0x02 <target:u16>                  unconditional jump
      0x03 <sub:u8> <argc:u8> (<type:u8> <val:u16>)*argc   VM call
           arg type 3 = u16 LE byte offset into this file's string pool
           sub=0 (argc=1): dialogue line
           sub=2 (argc=1): choice menu ('#' separates options)
      0x04 <target:u16>                  branch if true / OR
      0x05 <target:u16>                  branch / block jump
      0x40                               section marker (1 byte)
      0x41                               block end / return (1 byte; 14 files have 2 blocks)
  - String pool (code_end .. EOF): NUL-terminated Shift-JIS strings, 100% referenced.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field


HEADER_SIZE = 5
JUMP_OPS = (0x00, 0x02, 0x04, 0x05)
SUB_DIALOGUE = 0
SUB_CHOICE = 2


@dataclass
class SbdString:
    index: int
    offset: int
    raw: bytes
    op: str  # "dialogue" | "choice"
    sub: int
    ref_positions: list[int] = field(default_factory=list)  # byte offset of the u16 arg value


@dataclass
class SbdFile:
    size: int
    header: bytes
    code: bytes
    code_end: int
    pool_size: int
    strings: list[SbdString]
    jumps: list[tuple[int, int, int]]  # (instr_offset, opcode, target)
    instr_starts: set[int]
    trailing_pad: bytes = b""  # any trailing NUL bytes after last string's NUL


def parse(data: bytes) -> SbdFile:
    if len(data) < HEADER_SIZE:
        raise ValueError(f".sbd too short: {len(data)} bytes")
    b0, hdr_size, b3, b4 = struct.unpack_from("<BHBB", data, 0)
    if (b0, b3, b4) != (1, 5, 0) or hdr_size != len(data):
        raise ValueError(
            f"bad .sbd header: b0={b0:#x} size={hdr_size:#x} (actual {len(data):#x}) b3={b3:#x} b4={b4:#x}"
        )

    pos = HEADER_SIZE
    code_end = len(data)
    instr_starts: set[int] = set()
    jumps: list[tuple[int, int, int]] = []
    # (ref_val_offset, sub, str_offset)
    str_refs: list[tuple[int, int, int]] = []

    while pos < code_end:
        instr_starts.add(pos)
        op = data[pos]
        if op in JUMP_OPS:
            tgt = struct.unpack_from("<H", data, pos + 1)[0]
            jumps.append((pos, op, tgt))
            pos += 3
        elif op == 0x01:
            pos += 7
        elif op == 0x03:
            sub = data[pos + 1]
            argc = data[pos + 2]
            pos += 3
            for _ in range(argc):
                arg_type = data[pos]
                arg_val = struct.unpack_from("<H", data, pos + 1)[0]
                if arg_type == 3:
                    if sub not in (SUB_DIALOGUE, SUB_CHOICE):
                        raise ValueError(f"unexpected string call sub={sub} at {pos:#x}")
                    str_refs.append((pos + 1, sub, arg_val))
                    if arg_val < code_end:
                        code_end = arg_val
                pos += 3
        elif op in (0x40, 0x41):
            pos += 1
        else:
            raise ValueError(f"unknown .sbd opcode {op:#04x} at {pos:#x}")

    if pos != code_end:
        raise ValueError(f".sbd code ended at {pos:#x}, expected {code_end:#x}")

    for jpos, jop, tgt in jumps:
        if tgt not in instr_starts and tgt != code_end:
            raise ValueError(f"bad jump at {jpos:#x} (op {jop:#x}) -> {tgt:#x}")

    # Group refs by string offset in ascending offset order (matches original pool order).
    by_off: dict[int, tuple[int, list[int]]] = {}
    for ref_val_pos, sub, str_off in str_refs:
        if str_off < code_end or str_off >= len(data):
            raise ValueError(f"string offset {str_off:#x} out of pool [{code_end:#x}..{len(data):#x})")
        if str_off in by_off:
            prev_sub, positions = by_off[str_off]
            if prev_sub != sub:
                raise ValueError(f"string {str_off:#x} referenced with mixed sub ops {prev_sub} vs {sub}")
            positions.append(ref_val_pos)
        else:
            by_off[str_off] = (sub, [ref_val_pos])

    strings: list[SbdString] = []
    covered = bytearray(len(data) - code_end)
    cursor = code_end
    for idx, str_off in enumerate(sorted(by_off)):
        sub, ref_positions = by_off[str_off]
        end = data.find(b"\x00", str_off)
        if end == -1:
            raise ValueError(f"unterminated string at {str_off:#x}")
        for p in range(str_off, end + 1):
            if covered[p - code_end]:
                raise ValueError(f"overlapping string byte at {p:#x}")
            covered[p - code_end] = 1
        if str_off + (end - str_off + 1) > cursor:
            cursor = end + 1
        op_name = "choice" if sub == SUB_CHOICE else "dialogue"
        strings.append(
            SbdString(
                index=idx,
                offset=str_off,
                raw=data[str_off:end],
                op=op_name,
                sub=sub,
                ref_positions=ref_positions,
            )
        )

    trailing_pad = data[cursor:]
    for i, flag in enumerate(covered):
        if not flag:
            abs_pos = code_end + i
            if abs_pos < cursor or data[abs_pos] != 0:
                raise ValueError(f"uncovered pool byte at {abs_pos:#x}: {data[abs_pos]:#04x}")

    return SbdFile(
        size=len(data),
        header=data[:HEADER_SIZE],
        code=data[HEADER_SIZE:code_end],
        code_end=code_end,
        pool_size=len(data) - code_end,
        strings=strings,
        jumps=jumps,
        instr_starts=instr_starts,
        trailing_pad=trailing_pad,
    )


def rebuild(sbd: SbdFile, replacements: dict[int, bytes] | None = None) -> bytes:
    """Rebuild an .sbd binary from a parsed SbdFile and optional {index: new_raw_bytes} map.

    When replacements is None, the output is byte-identical to the original file.
    """
    repl = replacements or {}
    out = bytearray()
    out += sbd.header
    out += sbd.code
    assert len(out) == sbd.code_end

    for s in sbd.strings:
        new_raw = repl.get(s.index, s.raw)
        if b"\x00" in new_raw:
            raise ValueError(f"NUL byte inside replacement for string index {s.index}")
        new_off = len(out)
        if new_off > 0xFFFF:
            raise ValueError(f".sbd string offset {new_off:#x} exceeds u16 limit (0xFFFF)")
        for ref_val_pos in s.ref_positions:
            struct.pack_into("<H", out, ref_val_pos, new_off)
        out += new_raw
        out.append(0)

    out += sbd.trailing_pad
    if len(out) > 0xFFFF:
        raise ValueError(f".sbd total size {len(out):#x} exceeds u16 limit (0xFFFF)")
    struct.pack_into("<H", out, 1, len(out))
    return bytes(out)
