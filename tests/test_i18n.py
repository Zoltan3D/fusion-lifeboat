"""Translations: every shown text exists in every language, placeholders match."""

import json
import os
import subprocess
import sys

from lifeboat import i18n

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_every_catalog_is_complete_with_the_same_placeholders():
    result = subprocess.run(
        [sys.executable, os.path.join(REPO, "scripts", "i18n_keys.py"), "--check"],
        capture_output=True, text=True,
    )  # fmt: skip
    assert result.returncode == 0, result.stdout


def test_every_language_has_a_catalog():
    for code in i18n.LANGUAGES:
        if code != "en":
            path = os.path.join(i18n.I18N_DIR, code + ".json")
            assert json.load(open(path, encoding="utf-8"))


def test_tr_translates_fills_and_keeps_the_english_for_the_log():
    try:
        i18n.set_language("fr")
        m = i18n.tr("Previews: {done} of {total}", done=3, total=10)
        assert m == "Aperçus : 3 sur 10"
        assert m.en == "Previews: 3 of 10"
        joined = i18n.join(i18n.tr("Stopped."), "x")
        assert joined == "Arrêté. x" and joined.en == "Stopped. x"
        assert i18n.tr("Not a known text") == "Not a known text"
    finally:
        i18n.set_language("en")


def test_fusion_language_is_matched_by_enum_name():
    class UserLanguages:
        EnglishLanguage = 0
        FrenchLanguage = 1
        GermanLanguage = 2
        JapaneseLanguage = 3
        PortugueseBrazilianLanguage = 4
        KoreanLanguage = 5

    assert i18n.from_fusion(1, UserLanguages) == "fr"
    assert i18n.from_fusion(2, UserLanguages) == "de"
    assert i18n.from_fusion(3, UserLanguages) == "ja"
    assert i18n.from_fusion(4, UserLanguages) == "pt"
    assert i18n.from_fusion(5, UserLanguages) == "en"  # not translated yet
    assert i18n.resolve("auto", lambda: "it") == "it"
    assert i18n.resolve("es", lambda: "it") == "es"
    assert i18n.resolve("auto", lambda: 1 / 0) == "en"
