"""Every English text Fusion Lifeboat translates, collected from the sources.

    python scripts/i18n_keys.py            prints them, one JSON string per line
    python scripts/i18n_keys.py --check    lists what each catalog misses or has too much

The keys are the English texts themselves (see FusionLifeboat/lifeboat/i18n.py):
- palette.html: elements with data-t (their inner HTML, spaces collapsed), data-t-title and
  data-t-ph attributes, and t("...") / tn(n, "...", "...") calls in the script;
- Python: tr("...") calls, plus the format, profile and step names shown in the panel;
- the window: T "..." calls (FusionLifeboat-Viewer.ps1), data-t and t("...") (its macOS page).

i18n/mac.json holds, for every language and English, the texts that read differently on a Mac.
"""

import ast
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDIN = os.path.join(REPO, "FusionLifeboat")
I18N = os.path.join(ADDIN, "i18n")
# Shown through tr(variable) / t(variable): step names, memory steps.
EXTRA = [
    "opening", "download", "Fusion archive", "STEP", "sketch DXF", "PDF", "DWG",
    "open", "export", "close", "linked designs",
    "the DXF export of sketch '{sketch}' failed", "version {version} not found in the cloud",
    # up to 0.8.2, still in the journals of existing backups
    "Autodesk did not deliver the .f3z of this design with linked designs: "
    "open it in Fusion, update its links, save it, then Retry",
]  # fmt: skip


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def js_strings(expr):
    """The value of "a" + "b" ... (string literals joined by +)."""
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', expr)
    return "".join(json.loads(f'"{p}"') for p in parts)


def from_html(path):
    src = open(path, encoding="utf-8").read()
    keys = []
    for m in re.finditer(r"<(\w+)([^>]*\bdata-t\b(?![-\w])[^>]*)>", src):
        tag, start = m.group(1), m.end()
        depth, pos = 1, start
        while depth:
            nxt = re.search(rf"<(/?){tag}\b[^>]*>", src[pos:])
            depth += -1 if nxt.group(1) else 1
            pos += nxt.end()
        inner = src[start : pos - len(f"</{tag}>")]
        keys.append(norm(inner))
    keys += re.findall(r'data-t-(?:title|ph)="([^"]*)"', src)
    script = src[src.index("<script>") :]
    for m in re.finditer(r'\bt\(\s*((?:"(?:[^"\\]|\\.)*"\s*\+\s*)*"(?:[^"\\]|\\.)*")', script):
        keys.append(js_strings(m.group(1)))
    for m in re.finditer(
        r'\b(?:tn|pl)\([^,]+,\s*("(?:[^"\\]|\\.)*")\s*,\s*("(?:[^"\\]|\\.)*")', script
    ):
        keys += [js_strings(m.group(1)), js_strings(m.group(2))]
    return keys


def from_python(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    keys = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and getattr(node.func, "id", getattr(node.func, "attr", None)) == "tr"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            keys.append(node.args[0].value)
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in (
            "FORMATS", "PROFILES", "FORMAT_NAMES", "TAG_LABELS",
        ):  # fmt: skip
            value = ast.literal_eval(node.value) if not isinstance(node.value, ast.List) else None
            if isinstance(value, dict):
                keys += list(value.values())
            elif isinstance(node.value, ast.List):
                for elt in node.value.elts:
                    keys.append(elt.elts[1].value)
    return keys


def from_ps1(path):
    src = open(path, encoding="utf-8").read()
    return [m.group(1) for m in re.finditer(r'\(?\bT "((?:[^"`]|`.)*)"', src)]


def all_keys():
    keys = list(EXTRA)
    keys += from_html(os.path.join(ADDIN, "palette.html"))
    for root, _, files in os.walk(ADDIN):
        for name in files:
            if name.endswith(".py"):
                keys += from_python(os.path.join(root, name))
    keys += from_ps1(os.path.join(ADDIN, "monitor", "FusionLifeboat-Viewer.ps1"))
    keys += from_html(os.path.join(ADDIN, "monitor", "FusionLifeboat-Viewer.html"))
    seen, out = set(), []
    for k in keys:
        if k and k not in seen:
            seen.add(k)
            out.append(k)
    return out


def placeholders(text):
    return sorted(set(re.findall(r"\{(\w+)[^}]*\}", text)))


def check():
    keys = set(all_keys())
    problems = 0
    for name in sorted(os.listdir(I18N)):
        if not name.endswith(".json") or name == "mac.json":
            continue
        data = json.load(open(os.path.join(I18N, name), encoding="utf-8"))
        data = {k: v for k, v in data.items() if not k.startswith("_")}
        missing = sorted(keys - set(data))
        extra = sorted(set(data) - keys)
        wrong = [k for k in keys & set(data) if placeholders(k) != placeholders(data[k])]
        for label, items in (("missing", missing), ("unused", extra), ("placeholders", wrong)):
            for k in items:
                print(f"{name}: {label}: {k}")
                problems += 1
    return problems + check_mac(keys)


def check_mac(keys):
    mac = json.load(open(os.path.join(I18N, "mac.json"), encoding="utf-8"))
    codes = {"en"} | {n[:-5] for n in os.listdir(I18N) if n.endswith(".json") and n != "mac.json"}
    problems = (
        [f"mac.json: languages differ: {sorted(codes ^ set(mac))}"] if codes ^ set(mac) else []
    )
    for code, texts in mac.items():
        problems += [f"mac.json {code}: missing: {k}" for k in set(mac["en"]) - set(texts)]
        for k, v in texts.items():
            if k not in keys:
                problems.append(f"mac.json {code}: unused: {k}")
            if placeholders(k) != placeholders(v):
                problems.append(f"mac.json {code}: placeholders: {k}")
    print("\n".join(problems), end="\n" if problems else "")
    return len(problems)


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
    for k in all_keys():
        print(json.dumps(k, ensure_ascii=False))
