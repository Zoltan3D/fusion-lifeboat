# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""Translations of what Fusion Lifeboat shows (panel, messages, window).

The catalogs are FusionLifeboat/i18n/<code>.json: {"English text": "translation"}. The English
text is the key, so a text without translation simply stays in English. Placeholders are
written {name} and filled after translation:

    tr("Previews: {done} of {total}", done=3, total=10)

The log file stays in English on purpose: it goes into bug reports.
"""

import functools
import json
import os
import re
import sys

I18N_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "i18n")
LANGUAGES = {  # code: name shown in the language menu, in its own language
    "en": "English",
    "fr": "Français",
    "de": "Deutsch",
    "it": "Italiano",
    "es": "Español",
    "pt": "Português (Brasil)",
    "ja": "日本語",
}
# Fusion's language (GeneralPreferences.userLanguage, enum UserLanguages) -> code. Matched on
# the enum member's name, so new Fusion languages simply fall back to English.
FUSION_NAMES = {
    "French": "fr", "German": "de", "Italian": "it", "Spanish": "es", "Portuguese": "pt",
    "Japanese": "ja",
}  # fmt: skip

MAC_FILE = "mac.json"  # {code: {English text: text to show on macOS}}

# Kept in the journal in English, see again().
ERRORS_WITH_VALUES = (
    "the DXF export of sketch '{sketch}' failed",
    "version {version} not found in the cloud",
)

_catalogs = {}
_current = "en"


def mac_texts(code):
    """The texts that differ on a Mac (Finder, Force Quit...), English included."""
    try:
        with open(os.path.join(I18N_DIR, MAC_FILE), encoding="utf-8") as f:
            return json.load(f).get(code, {})
    except (OSError, ValueError):
        return {}


def catalog(code):
    """The translations of one language ({} for English or a missing file), with this
    system's own wording on a Mac."""
    key = (sys.platform == "darwin", code)
    if key not in _catalogs:
        data = {}
        if code != "en":
            try:
                with open(os.path.join(I18N_DIR, code + ".json"), encoding="utf-8") as f:
                    data = {k: v for k, v in json.load(f).items() if v and not k.startswith("_")}
            except (OSError, ValueError):
                data = {}
        if key[0]:
            data = {**data, **mac_texts(code)}
        _catalogs[key] = data
    return _catalogs[key]


def set_language(code):
    global _current
    _current = code if code in LANGUAGES else "en"
    return _current


def current():
    return _current


class Msg(str):
    """A translated text that remembers its English version (.en), for the log."""

    en = ""


def _msg(shown, en):
    m = Msg(shown)
    m.en = en
    return m


def tr(text, **values):
    """`text` in the current language, placeholders filled. The result also carries the
    English text as .en."""
    out = catalog(_current).get(text, text)
    return _msg(out.format(**values) if values else out, fmt(text, **values))


def both(shown, en):
    """A text shown as `shown` but written to the log as `en`."""
    return _msg(shown, en)


def again(text):
    """An English text from an earlier tr() (an error kept in the journal) in the current
    language. Texts that are not ours, such as Fusion's own errors, come back unchanged."""
    text = text or ""
    bare = text.removeprefix("RuntimeError: ")
    known = catalog(_current)
    if bare in known:
        return _msg(known[bare], text)
    for key, pattern in _patterns():
        if key in known:
            m = pattern.fullmatch(bare)
            if m:
                return _msg(known[key].format(**m.groupdict()), text)
    return _msg(text, text)


@functools.lru_cache(maxsize=1)
def _patterns():
    """The error texts with a value inside, as patterns that find the value back."""
    return [
        (key, re.compile(re.sub(r"\\{(\w+)\\}", r"(?P<\1>.+)", re.escape(key)), re.S))
        for key in ERRORS_WITH_VALUES
    ]


def join(*parts, sep=" "):
    """Join texts, translated or not, keeping their English versions together."""
    parts = [p for p in parts if p]
    return _msg(sep.join(parts), sep.join(english(p) for p in parts))


def english(text):
    """The English version of a text from tr(), or the text itself."""
    return getattr(text, "en", "") or str(text)


def fmt(text, **values):
    """The same text in English (for the log)."""
    return text.format(**values) if values else text


def from_fusion(user_language, enum_class=None):
    """Code for Fusion's user language, or 'en'."""
    name = ""
    if enum_class is not None:
        for attr in dir(enum_class):
            if not attr.startswith("_") and getattr(enum_class, attr, None) == user_language:
                name = attr
                break
    name = name or str(user_language)
    for key, code in FUSION_NAMES.items():
        if key in name:
            return code
    return "en"


def resolve(setting, detect):
    """The language to use: the setting ('auto' or a code); 'auto' asks detect()."""
    if setting in LANGUAGES:
        return setting
    try:
        return detect()
    except Exception:
        return "en"
