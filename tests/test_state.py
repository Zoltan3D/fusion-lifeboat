"""What gets written for a file: which formats apply to which kind of file, and when a written
output counts as still present. The journal (test_journal.py) builds on these rules."""

import os

import FusionLifeboat as fe

DESIGN_FMT = {"f3d": True, "step": True, "dxf": False, "pdf": True, "dwg": False}


def touch(tmp_path, *names):
    for name in names:
        (tmp_path / name).write_bytes(b"x")


def test_a_design_gets_its_ticked_design_formats():
    assert fe.wanted_for(DESIGN_FMT)("f3d") == ["f3d", "step"]


def test_drawing_formats_do_not_apply_to_designs_and_vice_versa():
    assert fe.wanted_for(DESIGN_FMT)("f2d") == ["pdf"]


def test_files_get_nothing_when_their_format_is_not_ticked():
    assert fe.wanted_for(DESIGN_FMT)("pdf") == []


def test_uploaded_files_are_downloaded_as_they_are():
    # DXF, STEP or images someone uploaded belong in a backup like the designs.
    assert fe.kind("dxf") == fe.kind("jpg") == "upload"
    assert fe.wanted_for(dict(DESIGN_FMT, orig=True))("dxf") == ["orig"]


def test_native_electronics_files_are_left_out():
    # Fusion refuses to download native files and the add-in has no export for them.
    assert fe.kind("flbr") is None
    assert fe.wanted_for(dict(DESIGN_FMT, orig=True))("flbr") == []


def test_written_archive_counts_as_present_as_f3d_or_f3z(tmp_path):
    # Designs with external references are written as .f3z.
    touch(tmp_path, "Bracket.f3z")
    assert fe.output_exists(str(tmp_path), "Bracket", "f3d")
    assert not fe.output_exists(str(tmp_path), "Bracket", "step")


def test_state_survives_a_save_and_load(tmp_path):
    path = str(tmp_path / "x.json")
    fe.save_json(path, {"a": 1})
    assert fe.load_json(path, {}) == {"a": 1}


def test_broken_json_starts_empty_instead_of_failing(tmp_path):
    path = tmp_path / "x.json"
    path.write_text("{broken")
    assert fe.load_json(str(path), {}) == {}


def test_upload_keeps_its_extension_once(tmp_path):
    named = (str(tmp_path), "Door Panel Left.dxf", "id-4", "dxf", 1)
    bare = (str(tmp_path), "Reflector 2", "id-6", "ste", 1)
    assert fe.upload_path(named) == str(tmp_path / "Door Panel Left.dxf")
    assert fe.upload_path(bare) == str(tmp_path / "Reflector 2.ste")


def test_upload_cannot_escape_its_folder(tmp_path):
    # Cloud names are not trusted: the export name comes from safe(), and so must the extension.
    item = (str(tmp_path), fe.safe("..\\..\\evil"), "id-7", "../x", 1)
    path = fe.upload_path(item)
    assert os.path.dirname(path) == str(tmp_path)


def test_design_without_a_ticked_format_gets_nothing():
    # A run with only "Other files" ticked must not plan its designs.
    only_uploads = {"orig": True}
    assert fe.applicable("f3d", only_uploads) == []
    assert fe.applicable("dxf", only_uploads) == ["orig"]


def test_modules_are_reloaded_before_those_that_use_them():
    # A new version copied while Fusion runs: the old modules are still in memory. A module
    # reloaded before the one it imports from gets the old one, and the add-in does not start.
    import re

    here = os.path.dirname(os.path.abspath(fe.__file__))
    source = open(os.path.join(here, "FusionLifeboat.py"), encoding="utf-8").read()
    order = re.findall(r'"(\w+)"', re.search(r"for _name in \((.*?)\):", source, re.S).group(1))
    package = os.path.join(here, "lifeboat")
    assert sorted(order) == sorted(
        f[:-3] for f in os.listdir(package) if f.endswith(".py") and f != "__init__.py"
    )
    for name in order:
        text = open(os.path.join(package, name + ".py"), encoding="utf-8").read()
        used = re.findall(r"^from \.(\w+) import", text, re.M)
        used += re.findall(r"^from \. import (\w+)", text, re.M)
        assert all(order.index(u) < order.index(name) for u in used), name
