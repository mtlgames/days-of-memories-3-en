"""Put the English text, font and engine patches into the ROM image (used by build.py).

`en` in script/ is plain text. Dialogue leaves out the control codes that frame a line ({spk:xx}{c1B} ... {page}{nl}):
the build copies them from `jp`. An empty `en` keeps the Japanese.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import arm_patch
import font_en
import sbd
from tbl import Table

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"
FRAME = re.compile(r"((?:\{(?:spk:..|c1B|c15|c16)\})*)(.*?)((?:\{(?:nl|cr)\})*\{page\}\{nl\})", re.S)
TOKEN = re.compile(r"\{[^{}]*\}")

DEFAULT_NAMES = {"surname": "W" * arm_patch.NAME_MAX, "given": "W" * arm_patch.NAME_MAX}  # widest 7-letter names (56 px)
NICK_WIDEST = "Misato Kamisagi"  # game 7; check_arm9 holds every nickname to 16 bytes
DIALOGUE_W = arm_patch.WRAP_RIGHT - arm_patch.TEXT_X
DIALOGUE_ROWS = 3
PARSER_BUFFER = 0x148 - 0x48  # player object +0x48 up to its text pointer at +0x148; the backlog slot is as long


def load_entries(root: Path = SCRIPT) -> tuple[dict[str, dict], dict[str, dict]]:
    """({sbd path: doc}, {arm9 entry id: entry})"""
    docs = {}
    for p in sorted((root / "sbd").rglob("*.json")):
        doc = json.loads(p.read_text(encoding="utf-8"))
        docs[doc["file"]] = doc
    arm9 = {}
    for p in sorted((root / "arm9").glob("*.json")):
        for e in json.loads(p.read_text(encoding="utf-8"))["entries"]:
            arm9[e["id"]] = e
    return docs, arm9


def frame(jp: str) -> tuple[str, str, str]:
    """(leading codes, text, trailing codes) of a dialogue line."""
    m = FRAME.fullmatch(jp)
    if not m:
        raise ValueError(f"unknown dialogue frame: {jp!r}")
    return m[1], m[2], m[3]


def sbd_text(entry: dict, en: str) -> str:
    if entry["op"] == "choice":
        if en.count("#") != entry["jp"].count("#"):
            raise ValueError(f"{entry['id']}: {en.count('#') + 1} options, original has {entry['jp'].count('#') + 1}")
        return en
    head, _, tail = frame(entry["jp"])
    return head + en + tail


def as_drawn(text: str) -> str:
    """Codes resolved the way the screen shows them: names at their widest 7-letter value, newlines real."""
    for k, v in DEFAULT_NAMES.items():
        text = text.replace("{%s}" % k, v)
    text = re.sub(r"\{nick:..\}", NICK_WIDEST, text)
    return TOKEN.sub("", text.replace("{nl}", "\n").replace("{cr}", "\n"))


def insert_all(rom, docs: dict[str, dict], arm9: dict[str, dict], text_of) -> arm_patch.Patcher:
    """Patch an ndspy ROM in place. text_of(entry) gives the English ('' keeps the original)."""
    font_id = rom.filenames.idOf(font_en.NFTR)
    font, advances = font_en.patch_font(bytes(rom.files[font_id]))
    rom.files[font_id] = font

    t_sbd = Table.load(ROOT / "tbl" / "en_sbd.tbl")
    t_arm9 = Table.load(ROOT / "tbl" / "en_arm9.tbl")
    for path, doc in docs.items():
        repl = {}
        for i, e in enumerate(doc["entries"]):
            en = text_of(e)
            if en:
                assert e["status"] != "data", f"{e['id']}: data entry has text to insert"
                try:
                    raw = t_sbd.encode(sbd_text(e, en))
                    # {surname} {given} {nick:xx} are 1-2 bytes that the parser expands
                    room = len(raw) + en.count("{surname}") * 6 + en.count("{given}") * 6 + en.count("{nick:") * 14
                    if room >= PARSER_BUFFER:
                        raise ValueError(f"{room} bytes with names, the text buffer takes {PARSER_BUFFER - 1}")
                    repl[i] = raw
                except ValueError as err:
                    raise ValueError(f"{e['id']}: {err}") from None
        expected_sbd = sum(1 for e in doc["entries"] if e.get("en"))
        assert len(repl) == expected_sbd, f"{path}: sbd write count mismatch: {len(repl)} != {expected_sbd}"
        if repl:
            fid = rom.filenames.idOf(path)
            try:
                rom.files[fid] = sbd.rebuild(sbd.parse(bytes(rom.files[fid])), repl)
            except ValueError as err:
                raise ValueError(f"{path}: {err}") from None

    p = arm_patch.Patcher(bytes(rom.arm9), advances)
    p.apply_hooks()
    written: Counter[tuple[str, str]] = Counter()
    for eid, e in arm9.items():
        en = text_of(e)
        if en:
            assert e["status"] != "data", f"{eid}: data entry has text to insert"
            raw = t_arm9.encode(en)
            check_arm9(e, raw)
            p.repoint(e["ptr"], int(e["off"], 16), raw, eid)
            written[(e["group"], eid.split("/", 1)[0])] += 1
    expected = Counter((e["group"], eid.split("/", 1)[0]) for eid, e in arm9.items() if e.get("en"))
    assert written == expected, f"arm9 write count mismatch: {dict(written)} != {dict(expected)}"
    rom.arm9 = p.finish()
    return p


def check_arm9(e: dict, raw: bytes) -> None:
    """Fixed-size copies of ARM9 strings."""
    limit = {
        "protagonist": arm_patch.NAME_MAX,  # 8-byte name buffers, save slots included
        "speaker": arm_patch.BACKLOG_NAME - 1,
        "dialogue": 16,  # nicknames, counted at 16 in the parser-buffer check
    }.get(e["group"])
    limit = {
        "ui/saveload/load_verb": 6,  # copied as a fixed 7 bytes
        "ui/saveload/save_verb": 6,
        "ui/saveload/select_file": 50,  # joined to the verb in a 64-byte stack buffer
        "ui/saveload/arc_suffix": 20,  # joined to a speaker name in the same buffer
        "ui/start_choices": 70,  # sprintf target 0x022486BC, 76 bytes
    }.get(e["id"], limit)
    if limit is not None and len(raw) > limit:
        raise ValueError(f"{e['id']}: {len(raw)} bytes, its buffer takes {limit}")
