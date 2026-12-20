"""Renders the real palette.html with the demo data of demo_state.py, as Fusion would show
it, into PNG files (docs/images). Needs Playwright and Chrome.

    python scripts/screenshots/shoot.py DATA_DIR OUT_DIR"""

import json
import os
import sys

from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(REPO, "FusionLifeboat", "palette.html")


def main(data_dir, out):
    snap = json.load(open(os.path.join(data_dir, "snapshot.json")))
    stub = """
    window.__snap = SNAPSHOT;
    window.adsk = { fusionSendData: function (action, data) {
        if (action === "ready") return JSON.stringify(window.__snap);
        return "{}";
    } };
    """.replace("SNAPSHOT", json.dumps(snap))
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        page = browser.new_page(viewport={"width": 520, "height": 900}, device_scale_factor=2)
        page.add_init_script(stub)
        page.goto("file://" + PAGE)
        page.wait_for_timeout(600)
        page.evaluate(
            "window.fusionJavaScriptHandler.handle("
            "'progress', JSON.stringify(window.__snap.status))"
        )
        page.evaluate("for (const d of document.querySelectorAll('details')) d.open = false")
        page.wait_for_timeout(300)
        page.screenshot(
            path=os.path.join(out, "panel-backup.png"),
            clip={"x": 0, "y": 0, "width": 520, "height": 760},
        )

        def section(name, element_id=None, index=None, height=None):
            box = page.evaluate(
                """([id, i]) => {
                    const el = id ? document.getElementById(id)
                                  : document.querySelectorAll('section')[i];
                    const r = el.getBoundingClientRect();
                    return {x: 0, y: r.top + window.scrollY - 8, width: 520, height: r.height + 16};
                }""",
                [element_id, index],
            )
            if height:
                box["height"] = min(box["height"], height)
            page.screenshot(path=os.path.join(out, name), clip=box, full_page=True)

        # the selection tree, expanded, with a per-project version policy
        page.evaluate("window.scrollTo(0, 0)")
        page.get_by_role("button", name="Expand").click()
        page.wait_for_timeout(200)
        section("panel-selection.png", index=1)
        # after the backup: problems list with Retry / Skip
        finished = json.load(open(os.path.join(data_dir, "status-finished.json")))
        page.evaluate(
            "s => window.fusionJavaScriptHandler.handle('progress', JSON.stringify(s))", finished
        )
        page.evaluate("""() => {
            for (const d of document.querySelectorAll('details')) d.open = false;
            document.getElementById('problemsBox').open = true;
            window.scrollTo(0, 0);
        }""")
        page.wait_for_timeout(300)
        section("panel-problems.png", element_id="problemsBox")
        page.evaluate("""() => {
            document.getElementById('problemsBox').open = false;
            document.getElementById('toolsBox').open = true;
        }""")
        page.wait_for_timeout(200)
        section("panel-tools.png", element_id="toolsBox")
        browser.close()
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
