"""Phase 3 identity build test: unpack -> repack all NitroFS files with no edits -> byte-identical."""
import hashlib
import subprocess
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import ndsrom  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories 3 (Japan).nds"
needs_rom = pytest.mark.skipif(not ROM_PATH.is_file(), reason="no dump (clone without ROM)")


def _walk_fnt(folder, prefix=""):
    items = []
    fid = folder.firstID
    for name in folder.files:
        items.append((f"{prefix}{name}", fid))
        fid += 1
    for subname, sub in folder.folders:
        items.extend(_walk_fnt(sub, f"{prefix}{subname}/"))
    return items


@pytest.fixture(scope="module")
def rom_pair():
    if not ROM_PATH.is_file():
        pytest.skip("no dump (clone without ROM)")
    orig = ROM_PATH.read_bytes()
    built = build.build_bytes(orig, identity=True)
    return orig, built


@needs_rom
def test_identity_build_byte_identical(tmp_path, rom_pair):
    orig, built = rom_pair
    out_path = tmp_path / "identity.nds"
    out_path.write_bytes(built)

    assert len(built) == len(orig)
    assert hashlib.sha1(built).hexdigest() == hashlib.sha1(orig).hexdigest()
    assert built == orig


@needs_rom
def test_ndsrom_save_identity(rom_pair):
    orig, _ = rom_pair
    assert ndsrom.save(ndspy.rom.NintendoDSRom(orig), orig) == orig


@needs_rom
def test_identity_nitrofs_roundtrip(rom_pair):
    orig, built = rom_pair
    orig_rom = ndspy.rom.NintendoDSRom(orig)
    rebuilt_rom = ndspy.rom.NintendoDSRom(built)

    assert len(rebuilt_rom.files) == len(orig_rom.files) == 2537
    assert _walk_fnt(rebuilt_rom.filenames) == _walk_fnt(orig_rom.filenames)
    assert rebuilt_rom.arm9 == orig_rom.arm9
    assert rebuilt_rom.arm7 == orig_rom.arm7
    assert len(rebuilt_rom.arm9OverlayTable) == 0
    assert len(rebuilt_rom.arm7OverlayTable) == 0
    assert rebuilt_rom.files == orig_rom.files


@needs_rom
def test_build_cli_identity(tmp_path, rom_pair):
    orig, _ = rom_pair
    out_path = tmp_path / "cli_identity.nds"
    r = subprocess.run(
        [sys.executable, "-X", "utf8", "build.py", "--identity", "--out", str(out_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert out_path.read_bytes() == orig
