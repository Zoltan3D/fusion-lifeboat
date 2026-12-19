"""Metadata lives in <target>/.fusion-lifeboat/ so the export tree only holds exported files."""

import os

import FusionLifeboat as fe


def test_metadata_goes_into_its_own_folder(tmp_path):
    path = fe.meta_path(str(tmp_path), fe.LOG_FILE)
    assert path == os.path.join(str(tmp_path), ".fusion-lifeboat", fe.LOG_FILE)
    assert os.path.isdir(os.path.dirname(path))


def test_metadata_from_older_versions_is_moved_not_lost(tmp_path):
    # Exports made by very old versions kept their files in the target folder itself.
    (tmp_path / fe.LOG_FILE).write_text('{"a": 1}')
    path = fe.meta_path(str(tmp_path), fe.LOG_FILE)
    assert not (tmp_path / fe.LOG_FILE).exists()
    assert fe.load_json(path, {}) == {"a": 1}


def test_existing_metadata_folder_wins_over_a_stray_old_file(tmp_path):
    meta = tmp_path / ".fusion-lifeboat"
    meta.mkdir()
    (meta / fe.LOG_FILE).write_text('{"new": 1}')
    (tmp_path / fe.LOG_FILE).write_text('{"old": 1}')
    assert fe.load_json(fe.meta_path(str(tmp_path), fe.LOG_FILE), {}) == {"new": 1}


class FakeCollection:
    def __init__(self, items, has_array):
        self._items = items
        self.count = len(items)
        if has_array:
            self.asArray = lambda: list(items)

    def item(self, i):
        return self._items[i]


def test_items_of_gives_the_same_items_with_or_without_asarray():
    items = ["a", "b", "c"]
    assert fe.items_of(FakeCollection(items, True)) == items
    assert fe.items_of(FakeCollection(items, False)) == items
