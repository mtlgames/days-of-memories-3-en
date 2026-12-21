"""Phase 5: engine patches and the marker build (every line replaced by its id)."""
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import arm_patch  # noqa: E402
import build  # noqa: E402
import fit  # noqa: E402
import font_en  # noqa: E402
import insert  # noqa: E402
import marker  # noqa: E402
import sbd  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump (clone without ROM)")
BASE = 0x02000000


@pytest.fixture(scope="module")
def roms():
    orig = build.ROM.read_bytes()
    return ndspy.rom.NintendoDSRom(orig), ndspy.rom.NintendoDSRom(build.build_bytes(orig, marker=True))


def test_no_branch_lands_inside_a_patched_site(roms):
    assert arm_patch.swallowed_targets(bytes(roms[0].arm9)) == []


def test_every_script_line_shows_its_marker(roms):
    docs, _ = insert.load_entries()
    for path, doc in docs.items():
        raw = bytes(roms[1].getFileByName(path))
        sbd.parse(raw)
        for e in doc["entries"]:
            assert f"[{e['id']}]".encode() in raw, e["id"]


def test_old_arm9_strings_are_unreferenced(roms):
    """What jp_left.py still finds in the marker build are these dead bytes."""
    _, arm9 = insert.load_entries()
    widths = font_en.load_widths()
    old = {}
    for e in arm9.values():
        if e["status"] != "data" and marker.marker(e, widths):
            off = int(e["off"], 16)
            size = bytes(roms[0].arm9).index(b"\0", off - BASE) + BASE - off
            old.update({a: e["id"] for a in range(off, off + max(size, 1))})
    new = bytes(roms[1].arm9)
    words = struct.unpack(f"<{len(new) // 4}I", new[: len(new) // 4 * 4])
    assert [(hex(BASE + i * 4), old[w]) for i, w in enumerate(words) if w in old] == []


def test_width_gate_reports_a_wide_line():
    entry = {"id": "x", "op": "", "group": "title_list", "jp": "x"}
    args = font_en.load_widths(), fit.limits()
    assert fit.problems([entry], lambda e: "Short title", *args) == []
    assert "title_list takes" in fit.problems([entry], lambda e: "W" * 40, *args)[0]
    assert "2 rows" in fit.problems([entry], lambda e: "a{nl}b", *args)[0]
