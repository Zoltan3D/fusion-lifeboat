/*
  Fusion Lifeboat Viewer for macOS (read only)
  SPDX-License-Identifier: GPL-3.0-or-later
  Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
  Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.

  The macOS counterpart of FusionLifeboat-Viewer.ps1: a window with the Backup and Catalog
  tabs, in its own process, so it keeps running while Fusion is frozen or gone. It uses only
  what every Mac has: osascript runs this file, the window shows FusionLifeboat-Viewer.html.

    osascript -l JavaScript FusionLifeboat-Viewer.js <folder of this file> [<backup>] [backup|catalog]

  This file only does what a web page cannot: read status.json, list the backup, look at the
  Fusion process, open the Finder. Everything shown is in the page. It never changes Fusion
  or your files.

  How they talk: the page puts its requests into its title as JSON, read here a few times per
  second; answers go back as calls to host.*() in the page. No callbacks are needed, which
  osascript does not handle reliably.
*/
ObjC.import("Cocoa");
ObjC.import("WebKit");

const fm = $.NSFileManager.defaultManager;
const UTF8 = 4;
const TURN_MS = 150, TICK_MS = 1000;
const LINKS = { site: "https://zoltan3d.fr" };

function str(ns) { return ns === undefined || ns === null || ns.isNil() ? null : ObjC.unwrap(ns); }
function readText(path) {
  return str($.NSString.stringWithContentsOfFileEncodingError($(path), UTF8, null));
}
function writeText(path, text) {
  $(text).writeToFileAtomicallyEncodingError($(path), true, UTF8, null);
}
function readJson(path) {
  const text = readText(path);
  if (!text) return null;
  try { return JSON.parse(text); } catch (e) { return null; }
}
function exists(path) { return !!path && !!fm.fileExistsAtPath($(path)); }

function task(path, args) {
  const t = $.NSTask.alloc.init;
  t.launchPath = $(path);
  t.arguments = $(args);
  t.standardError = $.NSFileHandle.fileHandleWithNullDevice;
  return t;
}
// Runs a short program and returns what it prints. No shell: arguments stay arguments.
function output(path, args) {
  const t = task(path, args);
  const pipe = $.NSPipe.pipe;
  t.standardOutput = pipe;
  t.launch;
  const data = pipe.fileHandleForReading.readDataToEndOfFile;
  return str($.NSString.alloc.initWithDataEncoding(data, UTF8)) || "";
}
function start(path, args) { task(path, args).launch; }

function supportFolder() {
  return str($("~/Library/Application Support/FusionLifeboat").stringByExpandingTildeInPath);
}

function findRoot(here, given) {
  if (given) return given.length > 1 ? given.replace(/\/+$/, "") : given;
  const inside = here.match(/^(.*)\/\.fusion-lifeboat\/viewer$/);
  if (inside) return inside[1];
  const pointer = readJson(supportFolder() + "/current.json");
  return pointer && pointer.root ? pointer.root : null;
}

function buildMenu(app) {
  const bar = $.NSMenu.alloc.init;
  const add = (title, items) => {
    const holder = $.NSMenuItem.alloc.init;
    const menu = $.NSMenu.alloc.initWithTitle($(title));
    for (const [name, action, key] of items)
      menu.addItemWithTitleActionKeyEquivalent($(name), action, $(key));
    holder.submenu = menu;
    bar.addItem(holder);
  };
  add("Fusion Lifeboat", [["Hide", "hide:", "h"], ["Quit", "terminate:", "q"]]);
  add("Edit", [["Cut", "cut:", "x"], ["Copy", "copy:", "c"], ["Paste", "paste:", "v"],
    ["Select All", "selectAll:", "a"]]);
  add("Window", [["Minimize", "performMiniaturize:", "m"], ["Close", "performClose:", "w"]]);
  app.mainMenu = bar;
}

function run(argv) {
  const here = argv[0];
  const root = findRoot(here, argv[1] || "");
  const tab = argv[2] || "backup";
  // For the automatic test only (scripts/mac_smoke.py): quit after this many seconds, leaving
  // the page's report in this file.
  const env = $.NSProcessInfo.processInfo.environment;
  const testFile = str(env.objectForKey("LIFEBOAT_TEST_FILE")) || "";
  const testSeconds = testFile ? Number(str(env.objectForKey("LIFEBOAT_TEST_SECONDS")) || 10) : 0;

  const app = $.NSApplication.sharedApplication;
  app.setActivationPolicy($.NSApplicationActivationPolicyRegular);
  buildMenu(app);

  const screen = $.NSScreen.mainScreen.visibleFrame.size;
  const fitted = (w, h) => [Math.min(w, screen.width - 40), Math.min(h, screen.height - 60)];
  const catalogSize = tab === "catalog";
  const first = catalogSize ? fitted(1040, 720) : fitted(620, 640);
  const frame = $.NSMakeRect(80, 80, first[0], first[1]);
  const style = $.NSWindowStyleMaskTitled | $.NSWindowStyleMaskClosable |
    $.NSWindowStyleMaskMiniaturizable | $.NSWindowStyleMaskResizable;
  const win = $.NSWindow.alloc.initWithContentRectStyleMaskBackingDefer(
    frame, style, $.NSBackingStoreBuffered, false);
  win.releasedWhenClosed = false;
  win.title = $("Fusion Lifeboat");
  win.minSize = $.NSMakeSize(460, 420);

  const web = $.WKWebView.alloc.initWithFrameConfiguration(
    frame, $.WKWebViewConfiguration.alloc.init);
  win.contentView = web;
  web.loadFileURLAllowingReadAccessToURL(
    $.NSURL.fileURLWithPath($(here + "/FusionLifeboat-Viewer.html")),
    $.NSURL.fileURLWithPath($("/")));  // the previews can be on any disk
  win.center;
  win.makeKeyAndOrderFront(null);
  app.activateIgnoringOtherApps(true);

  // The add-in reads this file to know a window is already open and not start a second one.
  const support = supportFolder();
  const pid = $.NSProcessInfo.processInfo.processIdentifier;
  const pidFile = support + "/monitor.pid";
  fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError($(support), true, $(), null);
  writeText(pidFile, String(pid));

  const cpus = Number($.NSProcessInfo.processInfo.activeProcessorCount);
  const send = (name, value) => {
    web.evaluateJavaScriptCompletionHandler($("host." + name + "(" + JSON.stringify(value) + ")"),
      () => {});  // a real function: osascript crashes when WebKit answers to null
  };

  function insideRoot(path) {
    return !!root && typeof path === "string" && !path.split("/").includes("..") &&
      (path === root || path.startsWith(root === "/" ? "/" : root + "/")) && exists(path);
  }

  // The list comes from find, in its own process and file, so a big or slow disk never
  // blocks the window.
  let scan = null;
  function startScan() {
    if (scan) return;
    if (!root || !exists(root)) { send("scanned", { root: root, found: false, text: "" }); return; }
    const file = str($.NSTemporaryDirectory()) + "fusion-lifeboat-" + pid + ".txt";
    const wanted = "-iname '*.f3d' -o -iname '*.f3z' -o -iname '*.f2d' -o -iname '*.step' " +
      "-o -iname '*.stp' -o -iname '*.pdf' -o -iname '*.dwg' -o -iname '*.dxf' -o -name preview.png";
    const t = task("/bin/sh", ["-c",
      // relative paths: macOS may spell the accents of the backup's own path differently
      "cd \"$1\" && find . -mindepth 1 \\( -name '.*' -o -name '$RECYCLE.BIN' \\) -prune -o " +
      "-type f \\( " + wanted + " \\) -exec stat -f '%m%t%N' {} + > \"$2\"", "sh", root, file]);
    t.launch;
    scan = { task: t, file: file };
  }
  function pollScan() {
    if (!scan || scan.task.isRunning) return;
    const text = readText(scan.file) || "";
    fm.removeItemAtPathError($(scan.file), null);
    scan = null;
    send("scanned", { root: root, found: true, text: text });
  }

  let sentStatus = null;
  function tick() {
    const text = root ? readText(root + "/.fusion-lifeboat/status.json") : null;
    let status = null;
    try { status = text ? JSON.parse(text) : null; } catch (e) { return; }
    let proc = null;
    const fusion = status && status.fusion ? parseInt(status.fusion.pid, 10) : 0;
    if (fusion > 0) {
      const m = output("/bin/ps", ["-o", "%cpu=,rss=", "-p", String(fusion)]).trim()
        .replace(/,/g, ".").match(/^([\d.]+)\s+(\d+)/);
      if (m) proc = { cpu: Math.round(Number(m[1]) / cpus), rss_kb: Number(m[2]) };
    }
    sentStatus = text !== null;
    send("tick", { status: status, proc: proc, now: Date.now() / 1000 });
  }

  function handle(cmd) {
    if (cmd.do === "hello") {
      const settings = readJson(support + "/settings.json");
      const langs = $.NSLocale.preferredLanguages;
      send("init", {
        root: root, tab: tab, settings: settings,
        status: root ? readJson(root + "/.fusion-lifeboat/status.json") : null,
        system: langs.count > 0 ? str(langs.objectAtIndex(0)) : "en",
      });
    } else if (cmd.do === "language" && /^[a-z]{2}$/.test(cmd.code)) {
      let found = {}, mac = {};
      for (const dir of [here + "/i18n", here + "/../i18n"]) {
        if (!exists(dir + "/mac.json")) continue;
        found = readJson(dir + "/" + cmd.code + ".json") || {};
        mac = (readJson(dir + "/mac.json") || {})[cmd.code] || {};
        break;
      }
      send("language", { code: cmd.code, strings: Object.assign({}, found, mac) });
    } else if (cmd.do === "scan") {
      startScan();
    } else if (cmd.do === "open" && insideRoot(cmd.path)) {
      start("/usr/bin/open", [cmd.path]);
    } else if (cmd.do === "copy" && typeof cmd.text === "string") {
      const board = $.NSPasteboard.generalPasteboard;
      board.clearContents;
      board.setStringForType($(cmd.text), $.NSPasteboardTypeString);
    } else if (cmd.do === "link" && LINKS[cmd.name]) {
      start("/usr/bin/open", [LINKS[cmd.name]]);
    } else if (cmd.do === "top") {
      win.level = cmd.on ? 3 : 0;  // NSFloatingWindowLevel, NSNormalWindowLevel
    } else if (cmd.do === "grow") {
      const size = win.frame.size;
      const want = fitted(1040, 720);
      if (size.width < want[0] || size.height < want[1]) {
        win.setContentSize($.NSMakeSize(want[0], want[1]));
        win.center;
      }
    }
  }

  let last = 0;
  let title = "";
  function pollPage() {
    const text = str(web.title) || "";
    if (!text || text[0] !== "{") return;
    let msg = null;
    try { msg = JSON.parse(text); } catch (e) { return; }
    if (msg.title && msg.title !== title) { title = msg.title; win.title = $(title); }
    const todo = (msg.cmds || []).filter((c) => c.id > last);
    if (!todo.length) return;
    last = todo[todo.length - 1].id;
    todo.forEach(handle);
    send("done", last);
  }

  const began = Date.now();
  let nextTick = 0;
  function turn() {
    const now = Date.now();
    pollPage();
    pollScan();
    if (last > 0 && now >= nextTick) { nextTick = now + TICK_MS; tick(); }
    const tested = testSeconds && now - began > testSeconds * 1000;
    if (tested)
      writeText(testFile, JSON.stringify({ last: last, status: sentStatus, title: title,
        page: str(web.title) }));
    if (tested || !(win.isVisible || win.isMiniaturized || app.isHidden)) {
      if (readText(pidFile) === String(pid)) fm.removeItemAtPathError($(pidFile), null);
      app.terminate(null);
    }
  }
  // An error that leaves a method called by macOS ends the whole process: log it instead.
  ObjC.registerSubclass({
    name: "FusionLifeboatTimer",
    methods: {
      "turn:": {
        types: ["void", ["id"]],
        implementation: () => { try { turn(); } catch (e) { console.log("error: " + e); } },
      },
    },
  });
  const timer = $.NSTimer.timerWithTimeIntervalTargetSelectorUserInfoRepeats(
    TURN_MS / 1000, $.FusionLifeboatTimer.alloc.init, "turn:", null, true);
  $.NSRunLoop.currentRunLoop.addTimerForMode(timer, $.NSRunLoopCommonModes);
  app.run;
}
