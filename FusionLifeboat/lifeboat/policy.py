# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by xTremePower. Not affiliated with Autodesk.
"""Which versions of a file to export, and where each one goes.

A policy is a dict {"mode": "latest" | "last" | "all", "n": int}. The global policy applies to
every project without its own override.

Layout: the latest version keeps the plain name next to its siblings, older versions go to a
"<name> - versions" folder as "v<N>", so the tree stays readable:

    Bracket.f3d
    Bracket.step
    Bracket - versions/v11.f3d
    Bracket - versions/v11.step
"""

import os

MODES = ("latest", "last", "all")
DEFAULT_POLICY = {"mode": "latest", "n": 1}
VERSIONS_SUFFIX = " - versions"


def normalize(policy):
    """A valid policy from user input: unknown modes become "latest", n is at least 1."""
    if not isinstance(policy, dict):
        return dict(DEFAULT_POLICY)
    mode = policy.get("mode") if policy.get("mode") in MODES else "latest"
    try:
        n = max(1, int(policy.get("n", 1)))
    except (TypeError, ValueError):
        n = 1
    return {"mode": mode, "n": n}


def effective(global_policy, overrides, project_id):
    """The policy of a project: its override if it has one, else the global policy."""
    own = (overrides or {}).get(project_id)
    return normalize(own if own else global_policy)


def versions_to_export(latest, policy):
    """Version numbers to export for a file whose newest version is `latest`, newest first.

    Fusion numbers versions 1..latest. "last" with n=3 on version 12 gives [12, 11, 10]."""
    policy = normalize(policy)
    latest = int(latest)
    if latest < 1:
        return []
    if policy["mode"] == "latest":
        count = 1
    elif policy["mode"] == "last":
        count = policy["n"]
    else:
        count = latest
    return list(range(latest, max(0, latest - count), -1))


def target(folder, name, version, latest):
    """(folder, name) to export one version to. The latest version keeps the plain name."""
    if int(version) == int(latest):
        return folder, name
    return os.path.join(folder, name + VERSIONS_SUFFIX), f"v{int(version)}"
