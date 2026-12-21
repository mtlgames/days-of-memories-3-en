"""ARM9 patches for the English build of Days of Memories 3.

A third autoload block at the main-RAM arena start (0x02251020; arenaLo moves past it) holds the hooks, the advance
table, the English ARM9 strings and a bigger backlog buffer. Hooked behaviour (docs/re/engine_en.md):
  - 1-byte ASCII stays 1 byte in the three .sbd text parsers
  - dialogue, backlog, choices, credits and the name-entry header step by the real glyph width, not 6 px a byte
  - dialogue and backlog wrap at spaces, and honour a stored newline (the original only wrapped, per character)
  - string offsets in .sbd files are read unsigned, so a file can grow past 0x7FFF
  - name entry types 1-byte letters, 7 per name, from an upper-case and a lower-case page
"""
from __future__ import annotations

import struct

import capstone
import keystone

BASE = 0x02000000
BLOCK = 0x02251020
WRAP_RIGHT = 222  # last usable column: the pencil icon starts at x=224, the backlog scroll bar at x=232
TEXT_X = 10
NAME_MAX = 7
BACKLOG_SLOTS = 100
BACKLOG_NAME = 32
BACKLOG_TEXT = 256

# Two 50-cell pages. Cells stay two bytes on screen; the letter typed comes from the row of NAME_ASCII below it.
NAME_PAGES = (
    "ＡＢＣＤＥＦＧＨＩＪ" "ＫＬＭＮＯＰＱＲＳＴ" "ＵＶＷＸＹＺ　　　　" "０１２３４５６７８９" "－’．　　　　　　　",
    "ａｂｃｄｅｆｇｈｉｊ" "ｋｌｍｎｏｐｑｒｓｔ" "ｕｖｗｘｙｚ　　　　" "０１２３４５６７８９" "－’．　　　　　　　",
)
NAME_ASCII = "".join(NAME_PAGES).translate(
    {**{c: c - 0xFEE0 for c in range(0xFF01, 0xFF5F)}, 0x3000: 0x20, ord("’"): 0x27}
)
assert all(len(p) == 50 for p in NAME_PAGES) and NAME_ASCII.isascii()

HOOKS_ASM = """
wrap_decide:            @ r0=x r1=text -> r0: 0 draw, 1 newline and skip this byte, 2 newline and draw
    ldrb r2, [r1], #1
    cmp  r2, #0x0A
    bne  wd_not_nl
    ldrb r2, [r1]
    cmp  r2, #0
    cmpne r2, #0x0B
    moveq r0, #0
    movne r0, #1
    bx   lr
wd_not_nl:
    ldr  ip, lit_adv
    cmp  r2, #0x20
    beq  wd_space
    cmp  r2, #0x81
    blo  wd_draw
    cmp  r2, #0xA0
    blo  wd_kanji
    cmp  r2, #0xDF
    bls  wd_draw
wd_kanji:
    cmp  r0, #0xD6
    movlt r0, #0
    movge r0, #2
    bx   lr
wd_draw:
    mov  r0, #0
    bx   lr
wd_space:
    ldrb r3, [ip, r2]
    add  r0, r0, r3
wd_word:
    ldrb r2, [r1], #1
    cmp  r2, #0x20
    bls  wd_word_end
    cmp  r2, #0x81
    blo  wd_single
    cmp  r2, #0xA0
    blo  wd_double
    cmp  r2, #0xDF
    bls  wd_single
wd_double:
    add  r0, r0, #12
    add  r1, r1, #1
    b    wd_word
wd_single:
    ldrb r3, [ip, r2]
    add  r0, r0, r3
    b    wd_word
wd_word_end:
    cmp  r0, #{limit}
    movle r0, #0
    movgt r0, #1
    bx   lr

hook_dialogue_wrap:     @ from 0x02022000: r2=text sb=index r5={{x,y}} r4=player
    ldm  r5, {{r7, r8}}
    mov  r0, r7
    add  r1, r2, sb
    bl   wrap_decide
    cmp  r0, #0
    beq  dw_draw
    mov  r7, #{text_x}
    add  r8, r8, #16
    cmp  r0, #2
    beq  dw_draw
    ldr  r0, [r4, #0x160]
    add  r0, r0, #1
    str  r0, [r4, #0x160]
    ldr  pc, lit_dialogue_next
dw_draw:
    ldr  pc, lit_dialogue_draw

hook_backlog_wrap:      @ from 0x0202F108: r5=text r6=x r7=y
    mov  r0, r6
    mov  r1, r5
    bl   wrap_decide
    cmp  r0, #0
    beq  bw_draw
    mov  r6, #{text_x}
    add  r7, r7, #15
    cmp  r0, #2
    beq  bw_draw
    add  r5, r5, #1
    ldr  pc, lit_backlog_next
bw_draw:
    mov  r1, #1
    ldr  pc, lit_backlog_draw

hook_adv_dialogue:      @ x r7 += width; r2=bytes sb=char
    ldr  ip, lit_adv
    ldrb r0, [sb]
    cmp  r2, #2
    moveq r0, #12
    ldrbne r0, [ip, r0]
    add  r7, r7, r0
    bx   lr

hook_adv_backlog:       @ x r6 += width; r1=bytes r5=char
    ldr  ip, lit_adv
    ldrb r0, [r5]
    cmp  r1, #2
    moveq r0, #12
    ldrbne r0, [ip, r0]
    add  r6, r6, r0
    bx   lr

hook_adv_choice:        @ r0 = r1 + width; r2=bytes r8=char
    ldr  ip, lit_adv
    ldrb r0, [r8]
    cmp  r2, #2
    moveq r0, #12
    ldrbne r0, [ip, r0]
    add  r0, r1, r0
    bx   lr

hook_adv_credits:       @ r0 = r1 + width; r2=bytes r7=char already stepped by r2 only after us
    ldr  ip, lit_adv
    ldrb r0, [r7]
    cmp  r2, #2
    moveq r0, #12
    ldrbne r0, [ip, r0]
    add  r0, r1, r0
    bx   lr

hook_adv_name:          @ replaces ldrsb r1,[r8,r0]! / add r0,r7,#0x10
    ldr  ip, lit_adv
    ldrb r1, [r8]
    cmp  r0, #2
    moveq r1, #16
    ldrbne r1, [ip, r1]
    add  ip, r7, r1
    ldrsb r1, [r8, r0]!
    mov  r0, ip
    bx   lr

hook_string_offset:     @ r3 = sign-extended u16 string offset
    lsl  r0, r3, #16
    lsr  r0, r0, #16
    bx   lr

hook_name_insert:       @ r1=cell r8=name sb=screen
    ldr  r2, [sb, #0x270]
    mov  r0, #50
    mla  r1, r2, r0, r1
    ldr  r3, lit_ascii
    ldrb r2, [r3, r1]
    mov  r0, #0
ni_len:
    ldrb r3, [r8, r0]
    cmp  r3, #0
    addne r0, r0, #1
    bne  ni_len
    cmp  r0, #{name_max}
    movge r0, #{name_last}
    strb r2, [r8, r0]
    add  r0, r0, #1
    mov  r3, #0
    strb r3, [r8, r0]
    cmp  r0, #{name_max}
    movge r1, #0x34
    strge r1, [sb, #0x288]
    cmp  r0, #2
    movgt r0, #2
    str  r0, [sb, #0x274]
    ldr  pc, lit_name_done

hook_name_delete:       @ r8=name (not empty) sb=screen
    mov  r0, #0
nd_len:
    ldrb r3, [r8, r0]
    cmp  r3, #0
    addne r0, r0, #1
    bne  nd_len
    sub  r0, r0, #1
    strb r3, [r8, r0]
    cmp  r0, #2
    movgt r0, #2
    str  r0, [sb, #0x274]
    ldr  pc, lit_name_deleted

hook_name_caret:        @ one blinking dash after the name instead of three 16 px slots; fp=screen -> r7=slot r8=x
    ldr  r0, [fp, #0x284]
    ldr  r1, lit_surname
    cmp  r0, #1
    addne r1, r1, #8
    ldr  ip, lit_adv
    mov  r8, #0x69
nc_char:
    ldrb r0, [r1], #1
    cmp  r0, #0
    ldrbne r0, [ip, r0]
    addne r8, r8, r0
    bne  nc_char
    mov  r7, #2
    str  r7, [fp, #0x274]
    bx   lr

lit_surname:        .word 0x02246398
lit_adv:            .word {adv}
lit_ascii:          .word {ascii}
lit_dialogue_next:  .word 0x02022690
lit_dialogue_draw:  .word 0x02022148
lit_backlog_next:   .word 0x0202F360
lit_backlog_draw:   .word 0x0202F22C
lit_name_done:      .word 0x02026328
lit_name_deleted:   .word 0x020261AC
"""
HOOK_NAMES = [
    "hook_dialogue_wrap", "hook_backlog_wrap", "hook_adv_dialogue", "hook_adv_backlog", "hook_adv_choice",
    "hook_adv_credits", "hook_adv_name", "hook_string_offset", "hook_name_insert", "hook_name_delete",
    "hook_name_caret",
]
NOP = 0xE1A00000


def branch(src: int, dst: int, link: bool = False) -> int:
    diff = (dst - src - 8) >> 2
    assert -(1 << 23) <= diff < (1 << 23)
    return (0xEB if link else 0xEA) << 24 | (diff & 0xFFFFFF)


# (address, original words, replacement: words or (hook name, link) + padding NOPs)
SITES: list[tuple[int, list[int], list]] = [
    # .sbd parsers: `cmp r0,#0x30` starts the ASCII -> fullwidth rewrite; branch over it
    (0x0202A920, [0xE3500030], [branch(0x0202A920, 0x0202A9A0)]),
    (0x0202B174, [0xE3500030], [branch(0x0202B174, 0x0202B1F4)]),
    (0x0202B964, [0xE3500030], [branch(0x0202B964, 0x0202B9E4)]),
    (0x02021E7C, [0xE1A00003], [("hook_string_offset", False)]),
    (0x02022000, [0xE8950180], [("hook_dialogue_wrap", False)]),
    (0x0202267C, [0xE3A00006, 0xE0277092], [("hook_adv_dialogue", True), NOP]),
    (0x0202F108, [0xE35600D6], [("hook_backlog_wrap", False)]),
    (0x0202F354, [0xE3A00006, 0xE0266091], [("hook_adv_backlog", True), NOP]),
    (0x02029544, [0xE3A00006, 0xE0201092], [("hook_adv_choice", True), NOP]),
    (0x02029C58, [0xE3A00006, 0xE0201092], [("hook_adv_credits", True), NOP]),
    # Name entry
    (0x020255F4, [0xE1B810D0,0xE2870010], [("hook_adv_name", True), NOP]),
    (0x0202625C, [0x1A000003], [branch(0x0202625C, 0x02026270)]),
    (0x02026278, [0x1A000011], [NOP]),
    (0x02026284, [0xE5992280], [("hook_name_insert", False)]),
    (0x02026164, [0xE5991274], [("hook_name_delete", False)]),
    (0x02028EC0, [0xE3A07000, 0xE3A08068], [("hook_name_caret", True), NOP]),
    (0x0202579C, [0xE3A00032], [0xE3A00040]),  # clear 64 px, not 50, behind the two names
    (0x02025930, [0xE3A00018], [0xE3A000C0]),  # clear the whole prompt line, not a 24 px label
    # Save slot row: date x 116 -> 142, past two 7-letter names (WWWWW...WWWWW ends at 133); arc label x 44 -> 20
    (0x0202DFE4, [0xE3A05074], [0xE3A0508E]),
    (0x0202E0F4, [0xE3A01074], [0xE3A0108E]),
    (0x0202E38C, [0xE3A01074], [0xE3A0108E]),
    (0x0202E74C, [0xE3A0102C], [0xE3A01014]),
    # Confirm dialog verbs centered inside the 93..129 gap of 7_subbg_03: erase (28 px) x=98, load (20 px) x=102
    (0x020186C0, [0xE3A01060], [0xE3A01062]),
    (0x0202D4B4, [0xE3A01060], [0xE3A01066]),
    # Backlog ring: name stride 17 -> 32, text stride 128 -> 256
    (0x0202F020, [0xE0840204], [0xE1A00284]),
    (0x0202F028, [0xE0815384], [0xE0815404]),
    (0x0202F3E8, [0xE0822202], [0xE1A02282]),
    (0x0202F408, [0xE0820380], [0xE0820400]),
]
BACKLOG_TEXT_LITS = (0x0202F3BC, 0x0202F454)
BACKLOG_NAME_LITS = (0x0202F3C0, 0x0202F450)
NAME_PAGE_SLOTS = (0x0203DDDC, 0x0203DE94)
ARENA_LO = 0x02004B4C
MODULE_PARAMS = 0x02000B9C  # autoload list start, list end, autoload data start, bss start, bss end


class Patcher:
    """Builds the resident block: code first, then data added with add(); finish() installs it."""

    def __init__(self, arm9: bytes, advances: bytes):
        self.orig = bytes(arm9)
        self.buf = bytearray(arm9)
        self.writes: list[tuple[int, bytes, str]] = []
        self.data = bytearray()
        ascii_table = NAME_ASCII.encode("ascii")
        # Two passes: the first gives the code size, the second the addresses after it.
        size = len(self._assemble(0, 0)[0])
        self.adv = BLOCK + size
        # cells arrive as list index + page * 50
        code, labels = self._assemble(self.adv, self.adv + len(advances))
        assert len(code) == size
        self.labels = labels
        self.data += code + advances + ascii_table
        self._align()

    @staticmethod
    def _assemble(adv: int, ascii_: int) -> tuple[bytes, dict[str, int]]:
        table = "".join(f"b {n}\n" for n in HOOK_NAMES)
        src = table + HOOKS_ASM.format(
            limit=WRAP_RIGHT + 1, text_x=TEXT_X, name_max=NAME_MAX, name_last=NAME_MAX - 1, adv=adv, ascii=ascii_
        )
        src = "\n".join(line.split("@")[0] for line in src.splitlines())
        ks = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
        code = bytes(ks.asm(src, BLOCK)[0])
        assert len(code) % 4 == 0
        return code, {n: BLOCK + 4 * i for i, n in enumerate(HOOK_NAMES)}

    def _align(self) -> None:
        self.data += bytes(-len(self.data) % 4)

    def put(self, addr: int, new: bytes, expect: bytes, why: str) -> None:
        off = addr - BASE
        assert self.orig[off : off + len(expect)] == expect, f"{why}: {addr:#x} holds {self.orig[off:off+len(expect)].hex()}"
        for a, w, y in self.writes:
            assert addr + len(new) <= a or a + len(w) <= addr, f"{why} overlaps {y}"
        self.writes.append((addr, new, why))
        self.buf[off : off + len(new)] = new

    def put_words(self, addr: int, new: list[int], expect: list[int], why: str) -> None:
        self.put(addr, struct.pack(f"<{len(new)}I", *new), struct.pack(f"<{len(expect)}I", *expect), why)

    def add_string(self, raw: bytes) -> int:
        """Append a NUL-terminated string; 8 readable bytes at least, as some callers copy a fixed 7."""
        addr = BLOCK + len(self.data)
        self.data += (raw + b"\0").ljust(8, b"\0")
        self._align()
        return addr

    def repoint(self, slots: list[str], old: int, raw: bytes, why: str) -> None:
        assert slots, f"{why}: no pointer to repoint"
        new = self.add_string(raw)
        for slot in slots:
            self.put_words(int(slot, 16), [new], [old], why)

    def apply_hooks(self) -> None:
        for addr, expect, new in SITES:
            words = [branch(addr + 4 * i, self.labels[w[0]], w[1]) if isinstance(w, tuple) else w for i, w in enumerate(new)]
            self.put_words(addr, words, expect, f"hook {addr:#x}")
        for slot, page in zip(NAME_PAGE_SLOTS, NAME_PAGES):
            old = struct.unpack_from("<I", self.orig, slot - BASE)[0]
            self.repoint([hex(slot)], old, page.encode("cp932"), "name page")

    def finish(self) -> bytes:
        self.data += bytes(-len(self.data) % 32)
        bss = BLOCK + len(self.data)
        names, texts = bss, bss + BACKLOG_SLOTS * BACKLOG_NAME
        end = (texts + BACKLOG_SLOTS * BACKLOG_TEXT + 31) & ~31
        assert end <= 0x023E0000, f"resident block overflows arenaHi: {end:#x}"
        for lit in BACKLOG_NAME_LITS:
            self.put_words(lit, [names], [0x02248714], "backlog names")
        for lit in BACKLOG_TEXT_LITS:
            self.put_words(lit, [texts], [0x02248DB8], "backlog text")
        self.put_words(ARENA_LO, [end], [BLOCK], "arenaLo")
        lst, lst_end = struct.unpack_from("<2I", self.orig, MODULE_PARAMS - BASE)
        assert lst_end - BASE == len(self.orig), "autoload list is not last in arm9"
        table = self.orig[lst - BASE :] + struct.pack("<3I", BLOCK, len(self.data), end - bss)
        self.put_words(
            MODULE_PARAMS, [lst + len(self.data), lst + len(self.data) + len(table)], [lst, lst_end], "module params"
        )
        self.end = end
        self.lst_off = lst - BASE
        self.tail = bytes(self.data) + table
        return bytes(self.buf[: self.lst_off]) + self.tail

    def write_log(self) -> str:
        """Every ARM9 write in romdiff.py --writes format (file offsets relative to arm9.bin)."""
        lines = []
        for addr, new, why in self.writes:
            off = addr - BASE
            orig = self.orig[off : off + len(new)]
            lines.append(f"{off:X} {orig.hex()} {new.hex()} {why.replace(' ', '_')}")
        tail_orig = self.orig[self.lst_off :].ljust(len(self.tail), b"\xff")
        lines.append(f"{self.lst_off:X} {tail_orig.hex()} {self.tail.hex()} resident_block_and_autoload")
        return "\n".join(lines) + "\n"


def swallowed_targets(orig: bytes) -> list[str]:
    """Branches in the original code that land inside a multi-word patched span (they would hit a hook's middle)."""
    inner = {a + 4 * i for a, _, new in SITES for i in range(1, len(new))}
    bad = []
    for off in range(0x800, 0x39000, 4):
        w = struct.unpack_from("<I", orig, off)[0]
        if (w >> 25) & 7 == 5 and w >> 28 != 0xF:
            rel = w & 0xFFFFFF
            dst = BASE + off + 8 + ((rel - (1 << 24) if rel & 0x800000 else rel) << 2)
            if dst in inner:
                bad.append(f"{BASE + off:#x} -> {dst:#x}")
    return bad


def disassemble(code: bytes, addr: int) -> list[str]:
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    return [f"{i.address:08X} {i.mnemonic} {i.op_str}" for i in md.disasm(code, addr)]
