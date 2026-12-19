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


def test_latest_keeps_its_plain_name_and_older_versions_go_to_a_versions_folder():
    # The tree must stay readable: Bracket.f3d next to its siblings, history aside.
    assert pol.target("A/B", "Bracket", 12, 12) == ("A/B", "Bracket")
    assert pol.target("A/B", "Bracket", 11, 12) == (
        os.path.join("A/B", "Bracket - versions"),
        "v11",
    )
