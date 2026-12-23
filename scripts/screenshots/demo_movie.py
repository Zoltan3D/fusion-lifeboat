"""The animation at the top of the README, and the pictures of the guide: the real panel and
the real Fusion Lifeboat window, fed by the real engine with the made-up account of
demo_state.py. Nothing comes from a real account.

    python scripts/screenshots/demo_parts.py PARTS_DIR
    python scripts/screenshots/demo_movie.py PARTS_DIR OUT_DIR [en fr ...]

Needs Playwright, Chrome, Pillow and ffmpeg."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import demo_state as demo
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

fe = demo.fe
ADDIN = os.path.join(demo.REPO, "FusionLifeboat")
PANEL, WINDOW, WIDE = (520, 620), (640, 620), (1000, 620)
STAGE, TOP, FPS = (1240, 740), 92, 10
BACK, INK = (31, 41, 55), (255, 255, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_JA = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CAPTIONS = {
    "en": ("1.  Take the inventory: everything is ticked", "2.  Start the backup",
           "3.  Browse your designs, even without Fusion"),
    "fr": ("1.  Faites l'inventaire : tout est coché", "2.  Lancez la sauvegarde",
           "3.  Parcourez vos designs, même sans Fusion"),
    "de": ("1.  Bestandsaufnahme starten: alles ist angehakt", "2.  Sicherung starten",
           "3.  Designs durchsehen, auch ohne Fusion"),
    "it": ("1.  Fai l'inventario: è tutto selezionato", "2.  Avvia il backup",
           "3.  Sfoglia i tuoi design, anche senza Fusion"),
    "es": ("1.  Haz el inventario: todo está marcado", "2.  Inicia la copia",
           "3.  Explora tus diseños, incluso sin Fusion"),
    "pt": ("1.  Faça o inventário: tudo está marcado", "2.  Inicie o backup",
           "3.  Navegue pelos seus designs, mesmo sem o Fusion"),
    "ja": ("1.  一覧を作成：すべてチェック済み", "2.  バックアップを開始",
           "3.  Fusion なしでもデザインを閲覧"),
}  # fmt: skip


def play(lang, tmp):
    """Runs an inventory and a backup; returns the snapshot and the states on the way."""
    os.environ["APPDATA"] = os.path.join(tmp, "appdata")
    fe.SETTINGS = os.path.join(tmp, "appdata", "FusionLifeboat", "s.json")
    fe.OLD_SETTINGS = os.path.join(tmp, "none.json")
    fe.fire_later = lambda delay, event_id: None
    fe.launch_monitor = lambda *a, **k: ""
    app = demo.demo_app()
    fe.adsk.core.Application.get = staticmethod(lambda: app)

    def export(doc, folder, name, keys, status=lambda s: None):
        os.makedirs(folder, exist_ok=True)
        for key in keys:
            if key == "dxf":
                os.makedirs(os.path.join(folder, "Sketches"), exist_ok=True)
                path = os.path.join(folder, "Sketches", "Sketch1.dxf")
            else:
                path = os.path.join(folder, f"{name}.{key}")
            with open(path, "w") as fh:
                fh.write("demo")
        return list(keys), []

    fe.export_document = export
    fe.lbarchive.check = lambda path: "ok"
    root = os.path.join(tmp, "backup")
    os.makedirs(root)
    engine = fe.Engine()
    engine.open_root(root)
    engine.save(hide_start_warning=True, language=lang)
    engine.apply_language()

    def clean(data):
        text = json.dumps(data).replace(json.dumps(root)[1:-1], "D:\\\\Fusion Backup")
        return json.loads(text)

    def state(eta=None):
        st = clean(engine.status())
        st["problems"] = []
        st["fusion"] = {"pid": 1, "edition": "production", "memory_mb": 3900, "private_mb": 4300}
        st["system"] = {"total_mb": 32768, "avail_mb": 17300, "commit_limit_mb": 50000,
                        "commit_used_mb": 21500}  # fmt: skip
        st.update(disk_free_gb=812.4, system_disk_free_gb=143.0, eta_text=eta)
        if st.get("current"):
            st["current"]["file"] = st["current"]["file"].replace("/", "\\")
        st["message"] = (engine.message or "").replace("/", "\\")
        # the fake Fusion has no cloud pictures and says so
        st["recent"] = [r for r in st.get("recent") or [] if r.get("tag") != "WARN"]
        for r in st["recent"]:
            r["what"] = str(r["what"]).replace("/", "\\")
        return st

    before = clean(engine.snapshot())
    before["status"] = state()
    scan, run = [], []
    engine.start_scan()
    while engine.mode == "scanning":
        engine.scan_started = time.time() - 8 - len(scan)
        scan.append(state())
        engine.on_tick()
    after = clean(engine.snapshot())
    after["status"] = state()
    engine.start_run()
    opening, publish = [], engine.publish

    def spy(throttle=False):
        if engine.current and engine.current.get("step") == "opening":
            opening.append(state())
        publish(throttle)

    engine.publish = spy
    while engine.mode == "running":
        engine.on_tick()
    total = len(opening)
    for i, st in enumerate(opening):
        left = max(1, round((total - i) * 7 / 60))
        st.update(phase="running", eta_text=f"{left} min", saved_hour=i)
        run.append(st)
    end = state()
    return before, scan, after, run, end, root


def add_previews(root, parts):
    for here, _dirs, _files in os.walk(root):
        picture = os.path.join(parts, os.path.basename(here) + ".png")
        if os.path.exists(picture):
            shutil.copy(picture, os.path.join(here, "preview.png"))
        elif here.endswith(" drawing"):
            sheet(os.path.join(parts, "Frame 250.png"), os.path.join(here, "preview.png"))


def sheet(part, path):
    im = Image.new("RGB", (512, 512), (244, 245, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((36, 96, 476, 416), fill="white", outline=(60, 65, 75), width=3)
    grey = Image.open(part).convert("L").resize((190, 190))
    grey = grey.point(lambda v: 255 if v > 235 else v)
    im.paste(grey.convert("RGB"), (260, 120))
    d.rectangle((70, 150, 220, 220), outline=(60, 65, 75), width=3)
    d.ellipse((95, 260, 195, 360), outline=(60, 65, 75), width=3)
    d.line((60, 310, 230, 310), fill=(200, 80, 60), width=1)
    d.line((145, 240, 145, 380), fill=(200, 80, 60), width=1)
    d.rectangle((316, 356, 476, 416), outline=(60, 65, 75), width=2)
    d.line((316, 386, 476, 386), fill=(60, 65, 75), width=2)
    im.save(path)


class Pages:
    """The panel and the window in Chrome."""

    def __init__(self, browser, lang):
        self.lang = lang
        self.panel = browser.new_page(viewport=size(PANEL), device_scale_factor=2)
        self.window = browser.new_page(viewport=size(WINDOW), device_scale_factor=2)
        self.strings = fe.lifeboat.i18n.catalog(lang)
        self.window.goto("file://" + os.path.join(ADDIN, "monitor", "FusionLifeboat-Viewer.html"))
        self.window.evaluate("d => host.language(d)", {"strings": self.strings, "code": lang})

    def open_panel(self, snap):
        self.panel.add_init_script(
            "window.adsk = {fusionSendData: (a) => a === 'ready' ? "
            + json.dumps(json.dumps(snap)) + " : '{}'};"
        )  # fmt: skip
        self.panel.goto("file://" + os.path.join(ADDIN, "palette.html"))
        self.panel.wait_for_timeout(500)
        self.panel.add_style_tag(content="* { transition: none !important; }")

    def panel_shot(self, action, data):
        self.panel.evaluate(
            "([a, d]) => window.fusionJavaScriptHandler.handle(a, JSON.stringify(d))",
            [action, data],
        )
        self.panel.wait_for_timeout(60)
        return shot(self.panel)

    def window_shot(self, st, ago=6):
        now = time.time()
        st = dict(
            st,
            heartbeat=now - 2,
            started=now - 420,
            last_saved=now - ago if st["finished"] else None,
        )
        if st.get("current"):
            st["current"]["since"] = now - 3
        self.window.evaluate(
            "d => { show('backup'); showBackup(d); }",
            {"status": st, "proc": {"cpu": 14, "rss_kb": 4.1e6}, "now": now},
        )
        return shot(self.window)

    def catalog(self, root):
        lines = []
        for here, _dirs, files in os.walk(root):
            for f in files:
                path = os.path.join(here, f)
                if ".fusion-lifeboat" not in path:
                    lines.append(f"{int(os.path.getmtime(path))}\t./{os.path.relpath(path, root)}")
        self.window.evaluate(
            "d => { show('catalog'); loadCatalog(d); }",
            {"found": True, "root": root, "text": "\n".join(lines)},
        )
        self.window.set_viewport_size(size(WIDE))
        self.window.wait_for_timeout(900)


def size(wh):
    return {"width": wh[0], "height": wh[1]}


def shot(page, **kw):
    path = tempfile.mktemp(suffix=".png")
    page.screenshot(path=path, **kw)
    im = Image.open(path).convert("RGB")
    im.load()
    os.remove(path)
    return im


def framed(im, width, height, title):
    """A window around a screenshot."""
    out = Image.new("RGB", (width, height + 28), (238, 240, 243))
    d = ImageDraw.Draw(out)
    d.text((12, 6), title, font=ImageFont.truetype(FONT, 13), fill=(70, 78, 92))
    d.text((width - 22, 5), "×", font=ImageFont.truetype(FONT, 15), fill=(120, 128, 140))
    out.paste(im.resize((width, height), Image.LANCZOS), (0, 28))
    return out


def stage(caption, panel=None, window=None, pointer=None, pressed=False, wide=None):
    im = Image.new("RGB", STAGE, BACK)
    d = ImageDraw.Draw(im)
    japanese = any(ord(c) > 0x3000 for c in caption)
    font = ImageFont.truetype(FONT_JA if japanese else FONT, 34)
    d.text((STAGE[0] / 2, 46), caption, font=font, fill=INK, anchor="mm")
    both = panel is not None and window is not None
    if panel is not None:
        im.paste(framed(panel, *PANEL, "Fusion Lifeboat"), (30 if both else 360, TOP - 6))
    if window is not None:
        im.paste(framed(window, *WINDOW, "Fusion Lifeboat"), (570 if both else 300, TOP - 6))
    if wide is not None:
        im.paste(framed(wide, *WIDE, "Fusion Lifeboat"), (120, TOP - 6))
    if pointer:
        x, y = pointer
        if pressed:
            d.ellipse((x - 20, y - 20, x + 20, y + 20), outline=(240, 125, 40), width=5)
        d.polygon([(x, y), (x, y + 26), (x + 7, y + 20), (x + 12, y + 31), (x + 17, y + 29),
                   (x + 12, y + 18), (x + 20, y + 18)], fill="white", outline="black")  # fmt: skip
    return im


def button(page, selector, left):
    box = page.locator(selector).bounding_box()
    return (left + box["x"] + box["width"] * 0.6, TOP + 22 + box["y"] + box["height"] * 0.6)


def movie(lang, parts, out, browser):
    tmp = tempfile.mkdtemp()
    before, scan, after, run, end, root = play(lang, tmp)
    add_previews(root, parts)
    one, two, three = CAPTIONS[lang]
    pages = Pages(browser, lang)
    pages.open_panel(before)
    frames = []  # (picture, how long in frames)

    def add(picture, seconds):
        frames.append((picture, max(1, round(seconds * FPS))))

    def glide(start, stop, **kw):
        for k in range(1, 7):
            f = k / 6 * (2 - k / 6)
            at = tuple(a + (b - a) * f for a, b in zip(start, stop, strict=True))
            add(stage(pointer=at, **kw), 0.1)

    # 1. the inventory
    im = shot(pages.panel)
    at = button(pages.panel, "#btnScan", 360)
    glide((1000, 640), at, caption=one, panel=im)
    add(stage(one, im, pointer=at, pressed=True), 0.3)
    for st in scan:
        add(stage(one, pages.panel_shot("progress", st), pointer=at), 0.15)
    pages.panel_shot("snapshot", after)
    pages.panel.get_by_role("button", name=pages.strings.get("Expand", "Expand")).click()
    im = pages.panel_shot("progress", after["status"])
    add(stage(one, im, pointer=at), 2.6)
    # 2. the backup
    start = button(pages.panel, "#btnStart", 360)
    glide(at, start, caption=two, panel=im)
    add(stage(two, im, pointer=start, pressed=True), 0.4)
    for st in run:
        add(stage(two, pages.panel_shot("progress", st), pages.window_shot(st)), 0.35)
    backup = pages.window_shot(run[len(run) // 2])
    add(stage(two, pages.panel_shot("progress", end), pages.window_shot(end)), 1.8)
    # 3. the catalog
    pages.catalog(root)
    catalog = im = shot(pages.window)
    add(stage(three, wide=im), 1.8)
    tile = pages.window.locator(".tile").filter(has_text="Hose reel").first
    box = tile.bounding_box()
    at = (120 + box["x"] + 70, TOP + 22 + box["y"] + 90)
    glide((1000, 680), at, caption=three, wide=im)
    tile.click()
    pages.window.evaluate(
        """root => { const i = document.getElementById("info");
                     i.textContent = i.textContent.split(root).join("D:/Fusion Backup"); }""",
        root,
    )
    im = shot(pages.window)
    add(stage(three, wide=im, pointer=at, pressed=True), 0.4)
    add(stage(three, wide=im, pointer=at), 2.6)

    folder = tempfile.mkdtemp()
    with open(os.path.join(folder, "list.txt"), "w") as fh:
        for i, (picture, n) in enumerate(frames):
            picture.save(os.path.join(folder, f"{i:04}.png"))
            fh.write(f"file '{i:04}.png'\nduration {n / FPS}\n")
        fh.write(f"file '{len(frames) - 1:04}.png'\n")
    gif = os.path.join(out, f"demo-{lang}.gif")
    graph = (
        "scale=1000:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=full[p];"
    )
    graph += "[b][p]paletteuse=dither=none:diff_mode=rectangle"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", os.path.join(folder, "list.txt"),
         "-filter_complex", graph, "-fps_mode", "vfr", gif], check=True)  # fmt: skip
    seconds = sum(n for _p, n in frames) / FPS
    print(gif, len(frames), "pictures", seconds, "s", os.path.getsize(gif) // 1024, "KB")
    return backup, catalog, [p for p, _ in frames]


def main(parts, out, langs):
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for lang in langs:
            backup, catalog, frames = movie(lang, parts, out, browser)
            if lang == "en":
                backup.save(os.path.join(out, "window-backup.png"))
                catalog.save(os.path.join(out, "window-catalog.png"))
            picks = [frames[i] for i in (0, len(frames) // 3, len(frames) * 2 // 3, -1)]
            check = Image.new("RGB", (STAGE[0], STAGE[1]))
            for i, im in enumerate(picks):
                half = im.resize((STAGE[0] // 2, STAGE[1] // 2))
                check.paste(half, (i % 2 * STAGE[0] // 2, i // 2 * STAGE[1] // 2))
            check.save(os.path.join(tempfile.gettempdir(), f"check-{lang}.png"))
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:] or ["en"])
