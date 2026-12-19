"""Previews next to the exports: PNG checks, the .ico wrapper and the folder icon files."""

import os
import struct
import zlib

import pytest
from lifeboat import thumbs


def png(width=256, height=256):
    def chunk(kind, data):
        return (
            struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    raw = b"".join(b"\0" + b"\0" * 4 * width for _ in range(height))
    return (
        thumbs.PNG_SIGNATURE
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def test_png_size_reads_the_header_and_rejects_other_data():
    assert thumbs.png_size(png(256, 128)) == (256, 128)
    assert thumbs.png_size(b"GIF89a....................") is None
    assert thumbs.png_size(b"") is None


def test_the_icon_wraps_the_png_with_256_written_as_zero():
    data = png(256, 256)
    ico = thumbs.ico_from_png(data)
    reserved, kind, count = struct.unpack("<HHH", ico[:6])
    w, h, _, _, planes, bpp, size, offset = struct.unpack("<BBBBHHII", ico[6:22])
    assert (reserved, kind, count) == (0, 1, 1)
    assert (w, h, planes, bpp, size, offset) == (0, 0, 1, 32, len(data), 22)
    assert ico[22:] == data
    assert struct.unpack("<BB", thumbs.ico_from_png(png(64, 48))[6:8]) == (64, 48)
    with pytest.raises(ValueError):
        thumbs.ico_from_png(b"not a picture")


def test_a_preview_and_its_folder_icon_are_written_in_the_design_folder(tmp_path):
    folder = tmp_path / "Bracket"
    thumbs.save_preview(str(folder), png())
    assert (folder / "preview.png").read_bytes() == png()
    assert thumbs.set_folder_icon(str(folder))
    ini = (folder / "desktop.ini").read_text(encoding="utf-8")
    assert ini.startswith(thumbs.MARK) and "IconResource=folder.ico,0" in ini
    assert (folder / "folder.ico").read_bytes()[22:] == png()
    assert thumbs.set_folder_icon(str(folder))  # its own desktop.ini: rewritten


def test_a_desktop_ini_written_by_someone_else_is_left_alone(tmp_path):
    thumbs.save_preview(str(tmp_path), png())
    (tmp_path / "desktop.ini").write_text("[.ShellClassInfo]\nLocalizedResourceName=Mine\n")
    assert not thumbs.set_folder_icon(str(tmp_path))
    assert "Mine" in (tmp_path / "desktop.ini").read_text()
    assert not (tmp_path / "folder.ico").exists()


def test_no_icon_without_a_preview_and_no_preview_from_bad_data(tmp_path):
    assert not thumbs.set_folder_icon(str(tmp_path))
    with pytest.raises(ValueError):
        thumbs.save_preview(str(tmp_path), b"<html>error</html>")
    assert not os.listdir(tmp_path)


def test_missing_lists_folders_without_preview(tmp_path):
    thumbs.save_preview(str(tmp_path / "A"), png())
    (tmp_path / "B").mkdir()
    assert thumbs.missing(str(tmp_path), ["A", "B", os.path.join("x", "C")]) == [
        "B",
        os.path.join("x", "C"),
    ]
