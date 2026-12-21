"""Release notes for GitHub: the CHANGELOG section in English, then the translations from
docs/release-notes/<tag>.md, each folded under its language name.

    python scripts/release_notes.py v0.6.0 > notes.md

Each language is wrapped in <!-- lang:xx --> ... <!-- /lang --> so the add-in can show the
notes of an update in the user's language (FusionLifeboat.py: notes_for_language).
"""

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def unwrap(markdown):
    """Join wrapped lines: GitHub shows every line break of a release as a break."""
    out = []
    for line in markdown.splitlines():
        cont = line.startswith("  ") and not line.lstrip().startswith(("- ", "* "))
        plain = line and not line.startswith(("- ", "* ", "#", "|", "```", "<"))
        if out and out[-1] and (cont or (plain and not out[-1].startswith(("#", "|", "```")))):
            out[-1] = out[-1].rstrip() + " " + line.strip()
        else:
            out.append(line)
    return "\n".join(out).strip() + "\n"


def translations(tag):
    """{code: (name, markdown)} from docs/release-notes/<tag>.md ("## fr Français" headings)."""
    path = os.path.join(REPO, "docs", "release-notes", tag + ".md")
    if not os.path.exists(path):
        return {}
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^## (\S+) (.+)$", text, flags=re.M)
    return {parts[i]: (parts[i + 1].strip(), parts[i + 2].strip()) for i in range(1, len(parts), 3)}


def build(tag, english):
    body = "<!-- lang:en -->\n" + unwrap(english) + "<!-- /lang -->\n"
    for code, (name, text) in translations(tag).items():
        body += (
            f"\n<details>\n<summary>{name}</summary>\n\n<!-- lang:{code} -->\n"
            f"{unwrap(text)}<!-- /lang -->\n\n</details>\n"
        )
    return body


def changelog_section(version):
    """The English notes of any published version (scripts/changelog-section.sh, used before a
    release, only accepts the current one)."""
    text = open(os.path.join(REPO, "CHANGELOG.md"), encoding="utf-8").read()
    m = re.search(rf"^## \[?{re.escape(version)}\]?[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m or not m.group(1).strip():
        sys.exit(f"CHANGELOG.md has no section for {version}")
    return m.group(1)


def main(tag):
    tag = tag if tag.startswith("v") else "v" + tag
    english = changelog_section(tag[1:])
    sys.stdout.write(build(tag, english))


if __name__ == "__main__":
    main(sys.argv[1])
