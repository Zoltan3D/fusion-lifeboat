import os

from lifeboat import policy as pol


def test_latest_only_is_the_default_and_exports_one_version():
    assert pol.versions_to_export(12, pol.DEFAULT_POLICY) == [12]


def test_last_n_gives_the_newest_versions_newest_first():
    assert pol.versions_to_export(12, {"mode": "last", "n": 3}) == [12, 11, 10]


def test_last_n_never_goes_below_version_1():
    assert pol.versions_to_export(2, {"mode": "last", "n": 5}) == [2, 1]


def test_all_gives_every_version():
    assert pol.versions_to_export(4, {"mode": "all"}) == [4, 3, 2, 1]


def test_bad_input_falls_back_to_latest_rather_than_exporting_nothing():
    assert pol.normalize({"mode": "everything", "n": "x"}) == {"mode": "latest", "n": 1}
    assert pol.normalize(None) == pol.DEFAULT_POLICY
    assert pol.normalize({"mode": "last", "n": 0}) == {"mode": "last", "n": 1}


def test_a_project_override_wins_over_the_global_policy():
    glob = {"mode": "latest", "n": 1}
    overrides = {"p1": {"mode": "all", "n": 1}}
    assert pol.effective(glob, overrides, "p1")["mode"] == "all"
    assert pol.effective(glob, overrides, "p2")["mode"] == "latest"


def test_each_design_gets_its_own_folder_with_versions_inside():
    # The flat layout was unreadable with dozens of designs per project.
    assert pol.target("A/B", "Bracket", 12, 12, "f3d") == (
        os.path.join("A/B", "Bracket"),
        "Bracket",
    )
    assert pol.target("A/B", "Bracket", 11, 12, "f3d") == (
        os.path.join("A/B", "Bracket", "Versions", "v11"),
        "Bracket v11",
    )
    assert pol.target("A/B", "Plan", 3, 3, "f2d") == (os.path.join("A/B", "Plan"), "Plan")


def test_uploaded_files_stay_next_to_the_designs():
    assert pol.target("A/B", "notice", 1, 1, "pdf") == ("A/B", "notice")


def test_a_design_named_like_a_cloud_subfolder_gets_a_distinct_folder():
    assert pol.target("A/B", "Parts", 1, 1, "f3d", {"parts"}) == (
        os.path.join("A/B", "Parts (design)"),
        "Parts",
    )


def test_the_old_flat_layout_is_still_known_for_reorganizing():
    assert pol.legacy_target("A/B", "Bracket", 12, 12) == ("A/B", "Bracket")
    assert pol.legacy_target("A/B", "Bracket", 11, 12) == (
        os.path.join("A/B", "Bracket - versions"),
        "v11",
    )
