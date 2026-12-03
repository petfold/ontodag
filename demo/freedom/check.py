"""End-to-end check of the page, outside the suite (like
scripts/browser_check.py): Playwright's Chromium runs the page from
demo/freedom/dist/, browses a published pack read from a real Bee node,
and organises a store of its own.

    python3 demo/freedom/build.py && python3 demo/freedom/check.py

Two ways in, both checked against the same pack read natively in Python
(LazyOntoDAG over BeeBytesStore at the same root):

- **Freedom's path.** A stand-in for Freedom Browser's `window.swarm`
  (`readChunk`, `readSingleOwnerChunk`, `readFeedEntry`, with Freedom's
  result shapes and error reasons) is injected into the page; its calls are
  answered by Python from the node's HTTP API. The page takes it for
  Freedom and goes through `FreedomSwarm`.
- **Over HTTP** (`--url http://localhost:1633/bzz/REF/`, after
  `build.py --publish`): the page served by the node itself reads through
  `HttpSwarm` on its own origin.
- **Through a gateway** (`--gateway https://api.gateway.ethswarm.org`): the
  page served from dist/ reads every chunk from the gateway, which fetches
  from the network: the case of a browser with no Swarm of its own.

Each way also checks your own store (BROWSER.md §14, §17) through the
page's controls:
- New, Add, and a suggestion found by a WordNet word;
- Save (a download, compared with `ontodag.native` for the same writes)
  and the save help it brings;
- Open by the file input, Add, the vocabulary its names come from shown
  beside it, Find, and Remove.

Saving back in place through File System Access needs a native dialog, so
it is not checked here; the page falls back to the download where it is
refused.

Needs a Bee node with the pack's chunks (BEE_API, default localhost:1633)
and `playwright` with Chromium.
"""

import argparse
import asyncio
import base64
import functools
import http.server
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PYODIDE_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "demo", "pyodide", "node_modules", "pyodide")
API = os.environ.get("BEE_API", "http://localhost:1633").rstrip("/")
CORE = "720d44c649379c4508549200a344771a8fa29c64880744dc2372d9f57863ceb8"

FREEDOM_STANDIN = """
window.swarm = {
  isFreedomBrowser: true,
  async request({ method, params }) {
    const r = await window.__standin(method, params || {});
    if (r.error) { const e = new Error(r.error.message); e.code = r.error.code; e.data = r.error.data; throw e; }
    return r.result;
  },
  requestAccess() { return this.request({ method: 'swarm_requestAccess' }); },
  readChunk(p) { return this.request({ method: 'swarm_readChunk', params: p }); },
  readSingleOwnerChunk(p) { return this.request({ method: 'swarm_readSingleOwnerChunk', params: p }); },
  readFeedEntry(p) { return this.request({ method: 'swarm_readFeedEntry', params: p }); },
};
"""


def bee(path):
    try:
        with urllib.request.urlopen(f"{API}{path}", timeout=120) as res:
            return res.status, res.read(), res.headers
    except urllib.error.HTTPError as e:
        return e.code, b"", e.headers


def _span(raw):
    """A span as Freedom hands it over: a number, or for one past 2^53 (an
    erasure-coded chunk's level byte) a BigInt, here its decimal string,
    which BigInt() in swarm.js reads the same."""
    value = int.from_bytes(raw, "little")
    return value if value <= 2**53 - 1 else str(value)


def standin(calls, method, params):
    """Freedom's provider, answered from the node: the same results and the
    same error reasons (swarm-provider-ipc.js, chunk-service.js)."""
    calls[method] = calls.get(method, 0) + 1
    if method == "swarm_requestAccess":
        return {"result": {"connected": True}}
    if method == "swarm_readChunk":
        status, wire, _ = bee(f"/chunks/{params['reference']}")
        if status == 404:
            return {"error": {"code": -32602, "message": "Chunk not found", "data": {"reason": "chunk_not_found"}}}
        return {"result": {"data": base64.b64encode(wire[8:]).decode(), "encoding": "base64", "span": _span(wire[:8])}}
    return {"error": {"code": 4200, "message": f"{method} is not in this stand-in"}}


class _Quiet(http.server.SimpleHTTPRequestHandler):
    """dist/, as it will be published."""

    def log_message(self, *args):
        pass


#: The pinned runtime, whichever host the page asks for it (runtime.js).
PINNED = re.compile(r"/bzz/[0-9a-f]{64}/pyodide/([^/?#]+)$")
_TYPES = {".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json",
          ".zip": "application/zip"}


async def local_pyodide(route):
    """A page served here asks the public gateway for the shared Pyodide
    folder; answer from demo/pyodide's npm copy instead. The stand-in is
    the network's, as for Freedom's provider: the page under check is
    dist/ unchanged, and no link tells it where its runtime is."""
    path = os.path.join(PYODIDE_DIR, PINNED.search(route.request.url).group(1))
    if not os.path.isfile(path):
        return await route.fulfill(status=404, headers={"Access-Control-Allow-Origin": "*"})
    await route.fulfill(path=path, headers={"Access-Control-Allow-Origin": "*",
                                            "Content-Type": _TYPES.get(os.path.splitext(path)[1],
                                                                       "application/octet-stream")})


def serve(directory):
    handler = functools.partial(_Quiet, directory=directory)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def native(root, queries):
    """The same answers from Python, reading the same root from the node."""
    from recordstore import BeeBytesStore, RecordStore
    from ontodag.lazy import LazyOntoDAG
    dag = LazyOntoDAG(RecordStore.at(root, BeeBytesStore(API)))
    out = {}
    for name in queries["node"]:
        node = dag.nodes.get(name)
        out[("node", name)] = sorted(c.name for c in node.neighbors) if node else None
    for q in queries["get"]:
        found = sorted(i.name for i in dag.get(q.split()))
        out[("get", q)] = (len(found), found[:100])
    for a, b in queries["below"]:
        out[("below", a, b)] = dag.is_below(a, b)
    return out


#: What Pyodide reads to choose its JavaScript trampoline (and so no JSPI):
#: an iPhone's navigator.platform. `--iphone` reports it, so Chromium runs the
#: page as Freedom on iOS does.
IPHONE = "Object.defineProperty(Navigator.prototype, 'platform', { get: () => 'iPhone' })"


async def check_page(url, root, queries, freedom, gateway=None, index=None, mode=None, iphone=False, publish=None):
    from playwright.async_api import async_playwright
    calls = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        page.on("console", lambda m: m.type == "error" and print("  page console:", m.text))
        if iphone:
            await page.add_init_script(IPHONE)
        if freedom:
            async def answer(method, params):
                # concurrent, as Freedom's provider is: each call in a thread
                return await asyncio.to_thread(standin, calls, method, params)
            await page.expose_function("__standin", answer)
            await page.add_init_script(FREEDOM_STANDIN)
        started = time.time()
        local = url.startswith("http://127.0.0.1")
        if local:
            await page.route(PINNED, local_pyodide)
        await page.goto(f"{url}?root={root}" + (f"&gateway={gateway}" if gateway else "")
                        + (f"&index={index}" if index else "")
                        + (f"&bridge={mode}" if mode else "")
                        + (f"&node={API}" if publish and local else ""))
        ok = await page.evaluate("window.ontodagPage.ready")
        print(f"  page ready: {ok} after {time.time() - started:.1f} s; source: {await page.inner_text('#source')}")
        print(f"  bridge: {await page.evaluate('window.ontodagPage.bridge()')}")
        if not ok:
            print("  status:", await page.inner_text("#status"))
            await browser.close()
            return None, calls
        got = {}
        for name in queries["node"]:
            t = time.time()
            a = await page.evaluate("(n) => window.ontodagPage.call('node', n)", name)
            got[("node", name)] = sorted(n for n, _c in a["below"]) if a["found"] else None
            print(f"  node {name}: {len(a['below']) if a['found'] else 'absent'} below, {a['round_trips']} round trips so far, {time.time() - t:.2f} s")
        for q in queries["get"]:
            t = time.time()
            a = await page.evaluate("(q) => window.ontodagPage.call('get', q)", q)
            got[("get", q)] = (a["count"], sorted(a["names"]))
            print(f"  get {q}: {a['count']} found, {a['records']} records read so far, {time.time() - t:.2f} s")
        for a_, b_ in queries["below"]:
            a = await page.evaluate("([a, b]) => window.ontodagPage.call('below', a, b)", [a_, b_])
            got[("below", a_, b_)] = a["below"]
        stats = await page.evaluate("window.ontodagPage.stats()")
        print(f"  blobs and chunks fetched {stats['reads']} ({stats['bytes'] // 1024} KB), reused {stats['cached']}, "
              f"read chunk by chunk after a whole blob did not check out {stats.get('unchecked', 0)}")
        got["local"] = await check_local(page)
        got["local"] += await check_files(page)
        if publish:
            got["local"] += await check_publish(page, publish)
        await browser.close()
    return got, calls


async def check_save_help(page):
    """After a save that was a download, the page offers its help once
    (savehelp.js): the browser's download setting, and in Brave also the
    flag, whose steps show only after the person says yes."""
    problems = []
    try:
        await page.wait_for_selector("#savehelp[open]", timeout=5000)
    except Exception:
        return ["after a download, the save help did not open"]
    text = await page.inner_text("#savehelp")
    if "Ask where to save" not in text:
        problems.append(f"the save help says: {text[:160]!r}")
    await page.click("#savehelp button.primary")
    await page.wait_for_selector("#savehelp[open]", state="detached")
    if not await page.is_visible("#savehelpopen"):
        problems.append("no link to open the save help again")
    brave = await page.evaluate("""async () => {
        const m = await import("./savehelp.js");
        const help = window.ontodagPage.saveHelp, before = help.advise;
        help.advise = () => m.saveAdvice({ pickers: false, brave: true });
        help.open();
        const d = document.getElementById("savehelp");
        const steps = () => !d.querySelector("ol").classList.contains("hidden");
        const shownBefore = steps();
        [...d.querySelectorAll("button")].find((b) => b.textContent === "Yes, show me how").click();
        await new Promise((r) => setTimeout(r, 200));
        const out = { shownBefore, shownAfter: steps(), addresses: [...d.querySelectorAll("input.addr")].map((i) => i.value) };
        d.close();
        help.advise = before;
        return out;
    }""")
    if brave != {"shownBefore": False, "shownAfter": True,
                 "addresses": ["brave://settings/downloads", "brave://flags/#file-system-access-api"]}:
        problems.append(f"Brave's help: {brave!r}")
    print(f"  save help after a download, and Brave's two settings: {'ok' if not problems else problems}")
    return problems


async def add(page, what, under=""):
    """Add something through the page's Add panel; the page's answer."""
    await page.fill("#addwhat", what)
    await page.fill("#addunder", under)
    await page.click("#addbutton")
    await page.wait_for_function("document.getElementById('addresult').textContent !== ''")
    said = await page.inner_text("#addresult")
    await page.evaluate("document.getElementById('addresult').textContent = ''")
    return said


async def check_suggestions_above(page):
    """With little room below the field (a phone's keyboard open below
    it), the suggestions open above it, inside what is visible."""
    problems = []
    size = page.viewport_size
    await page.set_viewport_size({"width": 390, "height": 520})
    await page.evaluate("""() => {
        const f = document.getElementById("addunder");
        window.scrollBy(0, f.getBoundingClientRect().bottom - innerHeight + 4);
    }""")
    await page.click("#addunder")
    await page.type("#addunder", "photo")
    await page.wait_for_selector("#addunder ~ .suggest div")
    where = await page.evaluate("""() => {
        const box = document.querySelector("#addunder ~ .suggest"), r = box.getBoundingClientRect();
        return { above: box.classList.contains("above"), top: r.top, bottom: r.bottom, height: innerHeight };
    }""")
    if not where["above"] or where["top"] < 0 or where["bottom"] > where["height"]:
        problems.append(f"with the field at the bottom, the suggestions open at {where!r}")
    await page.fill("#addunder", "")
    await page.keyboard.press("Escape")
    await page.set_viewport_size(size)
    print(f"  suggestions above a field at the bottom of the screen: {'ok' if not problems else problems}")
    return problems


async def check_local(page):
    """Your own store through the page's controls (BROWSER.md §17): the
    problems found."""
    import tempfile
    from ontodag import OntoDAG, native
    problems = []
    page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
    # Downloads and the file input, as in Freedom and Brave.
    await page.evaluate("window.ontodagPage.files.pickers = false")

    # From browsing a pack (the checks start there) to a store of your own.
    await page.click("#browseback")
    await page.click("#startnew")
    await page.wait_for_selector("#addpanel:not(.hidden)")
    if "core" not in await page.evaluate("window.ontodagPage.shown()"):
        problems.append("core is not shown beside a new store")
    await add(page, "fruit")
    await add(page, "apple", "fruit")

    # A suggestion found by a WordNet word: "photo" offers core's photograph.
    await page.fill("#addunder", "")
    await page.type("#addunder", "photo")
    await page.wait_for_selector("#addunder ~ .suggest div")
    first = await page.inner_text("#addunder ~ .suggest div >> nth=0")
    if not first.startswith("photograph") or "photo" not in first:
        problems.append(f"typing photo first suggests {first!r}")
    await page.fill("#addunder", "")
    await page.keyboard.press("Escape")
    problems += await check_suggestions_above(page)

    # A store is saved untyped, as application/octet-stream: typed text/plain,
    # Freedom on Android saved store.od as store.od.txt.
    await page.evaluate("""() => {
        const make = URL.createObjectURL;
        URL.createObjectURL = (blob) => { window.lastBlobType = blob.type; return make(blob); };
    }""")
    async with page.expect_download() as info:
        await page.click("#localsave")
    saved_as = await page.evaluate("window.lastBlobType")
    if saved_as != "application/octet-stream":
        problems.append(f"the store was downloaded as {saved_as!r}, which Android names store.od.txt")
    saved = open(await (await info.value).path()).read()
    want = OntoDAG()
    want.put("fruit", [])
    want.put("apple", ["fruit"])
    if saved != native.dumps(want):
        problems.append(f"saved text differs from native.dumps: {saved!r}")
    state = await page.inner_text("#storestate")
    if not state.startswith("saved"):
        problems.append(f"after saving, the page says: {state!r}")
    problems += await check_save_help(page)

    with tempfile.NamedTemporaryFile("w", suffix=".od", delete=False) as fh:
        fh.write(saved)
    await page.click("#storemenubtn")
    async with page.expect_file_chooser() as chooser:
        await page.click("#menuopen")
    await (await chooser.value).set_files(fh.name)
    await page.wait_for_function("document.getElementById('storename').textContent.endsWith('.od')")
    if "core" not in await page.evaluate("window.ontodagPage.shown()"):
        problems.append("an opened store that uses core's names did not get core shown")
    await add(page, "pear", "fruit")
    await add(page, "food")
    await add(page, "produce", "food")
    said = await add(page, "plum", "fruit orchard")
    if "orchard" not in said:
        problems.append(f"a new category was not said: {said!r}")
    answer = await page.evaluate("window.ontodagPage.call('org_get', 'fruit')")
    if answer.get("mine") != ["apple", "pear", "plum"] or not answer.get("others"):
        problems.append(f"fruit with core shown: {answer!r}")
    await page.evaluate("window.ontodagPage.showCategory('pear')")
    await page.wait_for_selector("#removebutton")
    await page.click("#removebutton")
    await page.wait_for_function("document.getElementById('status').textContent.startsWith('Removed')")
    answer = await page.evaluate("window.ontodagPage.call('org_get', 'fruit')")
    if answer.get("mine") != ["apple", "plum"]:
        problems.append(f"fruit after removing pear: {answer!r}")
    if not (await page.inner_text("#storestate")).startswith("unsaved changes"):
        problems.append(f"after edits, the page says: {await page.inner_text('#storestate')!r}")

    # Core turned off stays off for the next store, in this browser.
    await page.click("#vocabbtn")
    await page.uncheck("input[data-pack=core]")
    await page.wait_for_function("!window.ontodagPage.shown().includes('core')")
    await page.click("#storemenubtn")
    await page.click("#menunew")
    await page.wait_for_selector("#addpanel:not(.hidden)")
    if "core" in await page.evaluate("window.ontodagPage.shown()"):
        problems.append("core came back for a new store after it was turned off")
    await page.click("#vocabbtn")
    await page.check("input[data-pack=core]")
    await page.wait_for_function("window.ontodagPage.shown().includes('core')")
    await page.click("#vocabbtn")
    os.unlink(fh.name)
    print(f"  your own store: new (core shown), add, a WordNet suggestion, save (download), open (file input), "
          f"add, find, remove, core turned off and remembered: {'ok' if not problems else problems}")
    return problems


async def check_files(page):
    """Your files (BROWSER.md §17): a folder listed by kind with its hidden
    and temporary files skipped, what is not yet filed filed under
    categories, an edit recognised and undone, and single files offered as
    a new version of a document of their name. The problems found."""
    import tempfile
    problems = []

    async def said(selector, starts):
        await page.wait_for_function(
            "([s, w]) => document.querySelector(s).textContent.startsWith(w)", arg=[selector, starts])
        return await page.inner_text(selector)

    async def file_ticked(under):
        await page.fill("#filesunder", under)
        await page.keyboard.press("Escape")
        await page.click("#filesfile")
        return await said("#filesresult", "Filed")

    with tempfile.TemporaryDirectory() as tmp:
        folder = os.path.join(tmp, "Holiday")
        for rel, data in (("IMG_1.jpg", b"one"), ("IMG_2.jpg", b"two"), ("trip.pdf", b"pdf"),
                          ("copy/IMG_1.jpg", b"one"), (".git/config", b"x"), ("notes.md~", b"t")):
            path = os.path.join(folder, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
        await page.click("#filestoggle")
        await page.set_input_files("#folderinput", folder)
        status = await said("#filesstatus", "Holiday:")
        want = "Holiday: 4 files (1 document, 3 image-file) · 3 not yet filed · 2 skipped (hidden or temporary)"
        if status != want:
            problems.append(f"the folder: {status!r}")
        for box in await page.query_selector_all("#fileswork input[data-sha]"):
            await box.check()
        done = await file_ticked("holiday photograph")
        if not done.startswith("Filed 3 files under holiday, photograph"):
            problems.append(f"filing the folder: {done!r}")
        # All three went under photograph, which core puts under image.
        found = (await page.evaluate("window.ontodagPage.call('org_get', 'holiday image')")).get("mine", [])
        if not {"IMG_1.jpg", "IMG_2.jpg", "trip.pdf"} <= set(found):
            problems.append(f"holiday image: {found!r}")
        status = await said("#filesstatus", "Holiday:")
        if "3 already filed · nothing left to file" not in status:
            problems.append(f"the folder after filing: {status!r}")

        # An edit: opening the folder again files the new content as a new
        # version of its document, with undo; undone, it waits in the list.
        with open(os.path.join(folder, "IMG_2.jpg"), "wb") as fh:
            fh.write(b"two, edited")
        await page.set_input_files("#folderinput", folder)
        attached = await said("#filesattached", "Filed as a new version")
        if "IMG_2.jpg" not in attached:
            problems.append(f"the edit: {attached!r}")
        await page.click("#filesattached button")
        await said("#filesresult", "Took back")
        offered = await page.inner_text("#fileswork select")
        if "a new version of IMG_2.jpg" not in offered:
            problems.append(f"after undo, the list offers: {offered!r}")

        # Single files: one filed, then a new content of it filed as its new version.
        notes = os.path.join(tmp, "notes.md")
        with open(notes, "wb") as fh:
            fh.write(b"n1")
        await page.set_input_files("#filesinput", notes)
        await said("#filesstatus", "1 file")
        await page.check("#fileswork input[data-sha]")
        await file_ticked("notes")
        with open(notes, "wb") as fh:
            fh.write(b"n2, edited")
        await page.set_input_files("#filesinput", notes)
        await said("#filesstatus", "1 file")
        await page.select_option("#fileswork select", "notes.md")
        await page.check("#fileswork input[data-sha]")
        done = await file_ticked("")
        if "1 as a new version of a document you had" not in done:
            problems.append(f"a new version of notes.md: {done!r}")
        below = (await page.evaluate("window.ontodagPage.call('org_get', 'notes.md')")).get("mine", [])
        if len([n for n in below if n.startswith("sha256:")]) != 2:
            problems.append(f"notes.md's versions: {below!r}")

        # A photo whose metadata says when and where it was taken (the test
        # fixture exiftool wrote): its version is filed under when; where
        # stays out of the page's store until Publish encrypts, and is said.
        photo = os.path.join(tmp, "IMG_2041.jpg")
        with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests", "fixtures", "capture", "rome.jpg"), "rb") as src, \
                open(photo, "wb") as fh:
            fh.write(src.read())
        await page.set_input_files("#filesinput", photo)
        await said("#filesstatus", "1 file")
        await page.check("#fileswork input[data-sha]")
        done = await file_ticked("holiday")
        if "Where 1 photo was taken is not kept yet" not in done:
            problems.append(f"filing a photo with a place: {done!r}")
        taken = (await page.evaluate(
            "window.ontodagPage.call('org_get', 'capture-time(2026-07-14T08:22:31Z)')")).get("mine", [])
        if not [n for n in taken if n.startswith("sha256:")]:
            problems.append(f"capture-time(2026-07-14T08:22:31Z): {taken!r}")
        placed = (await page.evaluate("window.ontodagPage.call('org_get', 'capture-geo(41..43,12..13)')"))
        if [n for n in placed.get("mine", []) if n.startswith("sha256:")]:
            problems.append(f"a place was kept: {placed!r}")
    print(f"  your files: a folder by kind (hidden and temporary skipped), filed, an edit undone, "
          f"single files as a new version, a photo's time kept and its place not: "
          f"{'ok' if not problems else problems}")
    return problems


async def _publish(page):
    """Press Publish; the root it published, or the page's complaint."""
    await page.click("#publish")
    await page.wait_for_function(
        "() => { const r = document.getElementById('swarmresult');"
        " return /^(Published|.* is already published)/.test(r.textContent) || r.classList.contains('warn'); }",
        timeout=600_000)
    text = await page.inner_text("#swarmresult")
    found = re.search(r"root ([0-9a-f]{64})", text)
    return (found.group(1) if found and not text.startswith("Not") else None), text


def _odag(home, secret, batch, *args):
    """`odag -f swarm:NAME ...` in its own home, with the page's key."""
    env = dict(os.environ, ONTODAG_HOME=home, BEE_API=API, BEE_BATCH=batch, BEE_SIGNER=secret)
    run = subprocess.run(["odag", *args], env=env, capture_output=True, text=True, timeout=600)
    if run.returncode:
        raise RuntimeError(f"odag {' '.join(args[2:])}: {run.stderr.strip()[-300:]}")
    return run.stdout


def _feed(name, owner, other_than=None, minutes=5):
    """The feed's newest root, read natively; waiting for one other than
    `other_than` (odag points its feed once the network has the commit)."""
    from recordstore import SwarmFeedPointer
    deadline = time.time() + 60 * minutes
    while True:
        root = SwarmFeedPointer(API, name, owner=owner).get()
        if root != other_than or time.time() > deadline:
            return root
        time.sleep(10)


def _native_text(root):
    from recordstore import BeeBytesStore, RecordStore
    from ontodag import native
    from ontodag.eager import EagerOntoDAG
    return native.dumps(EagerOntoDAG(RecordStore.at(root, BeeBytesStore(API))))


async def check_publish(page, batch):
    """Your own store published through the node (BROWSER.md §16), and the
    same store written by odag with the same key: the problems found.

    A throwaway key (never printed) in a key file, opened by the page; a
    store published under a fresh name; read back natively (feed and
    store); then odag, in its own home with that key, adds to it; the
    page, not told, adds too and publishes, folding odag's change in; a
    fresh odag home reads the union from the feed; and the page, starting
    a new store, gets it from Swarm."""
    import secrets
    import tempfile
    from swarmfs.signer import Signer
    problems = []
    if not await page.evaluate("window.ontodagPage.writing()"):
        return [f"the page has no node to publish through: {await page.inner_text('#swarmnote')}"]
    secret = "0x" + secrets.token_hex(32)
    owner = Signer(secret).address_hex
    name = f"check-publish-{secrets.token_hex(4)}"
    with tempfile.TemporaryDirectory() as tmp:
        keyfile = os.path.join(tmp, "key.txt")
        with open(keyfile, "w") as fh:
            fh.write(secret + "\n")

        async def new_store():
            await page.click("#storemenubtn")
            await page.click("#menunew")
            await page.wait_for_selector("#addpanel:not(.hidden)")

        await new_store()
        await add(page, "fruit")
        await add(page, "apple", "fruit")
        await page.click("#storemenubtn")
        await page.click("#menupublish")
        await page.wait_for_selector("#pubpanel:not(.hidden)")
        async with page.expect_file_chooser() as chooser:
            await page.click("#keyopen")
        await (await chooser.value).set_files(keyfile)
        await page.wait_for_function("document.getElementById('keystate').textContent.startsWith('Key 0x')")
        if await page.evaluate("window.ontodagPage.owner()") != owner:
            problems.append("the page read another address from the key file")
        await page.fill("#swarmname", name)
        await page.select_option("#swarmbatch", batch)

        t = time.time()
        first, said = await _publish(page)
        print(f"  publish {name}: {said[:90]}… ({time.time() - t:.0f} s)")
        if not first:
            return problems + [f"publishing failed: {said}"]
        page_text = (await page.evaluate("window.ontodagPage.call('local_text')"))["text"]
        if await asyncio.to_thread(_feed, name, owner) != first:
            problems.append("the feed, read natively, does not name the published root")
        if await asyncio.to_thread(_native_text, first) != page_text:
            problems.append("the published store, read natively, differs from the page's")

        t = time.time()
        await asyncio.to_thread(_odag, os.path.join(tmp, "laptop"), secret, batch, "-f", f"swarm:{name}", "put", "pear", "fruit")
        second = await asyncio.to_thread(_feed, name, owner, first)
        print(f"  odag put pear with the same key: feed {second[:12]}… ({time.time() - t:.0f} s)")
        if second == first:
            return problems + ["odag's change never reached the feed"]

        await add(page, "plum", "fruit")
        t = time.time()
        third, said = await _publish(page)
        print(f"  publish again: {said[:120]}… ({time.time() - t:.0f} s)")
        if not third or "folded in" not in said or "pear" not in said:
            problems.append(f"publishing onto odag's change did not fold it in: {said}")
        if third and await asyncio.to_thread(_feed, name, owner) != third:
            problems.append("the feed does not name the folded root")

        t = time.time()
        got = (await asyncio.to_thread(_odag, os.path.join(tmp, "fresh"), secret, batch,
                                       "-f", f"swarm:{name}", "get", "fruit")).split()
        print(f"  odag in a fresh home: get fruit: {' '.join(got)} ({time.time() - t:.0f} s)")
        if sorted(got) != ["apple", "pear", "plum"]:
            problems.append(f"odag read {got} from the feed, not apple, pear and plum")

        await new_store()
        await page.click("#fetch")
        await page.wait_for_function("document.getElementById('swarmresult').textContent.startsWith('From ')"
                                     " || document.getElementById('swarmresult').classList.contains('warn')",
                                     timeout=300_000)
        fetched = (await page.evaluate("window.ontodagPage.call('local_text')"))["text"]
        if third and fetched != await asyncio.to_thread(_native_text, third):
            problems.append(f"a new store got from Swarm differs: {await page.inner_text('#swarmresult')}")
    print(f"  publishing: page, odag with the same key, page again, fresh odag, get from Swarm: "
          f"{'ok' if not problems else problems}")
    return problems


def compare(got, want):
    bad = len(got.get("local") or [])
    for key, value in want.items():
        if got.get(key) != value:
            bad += 1
            print(f"  MISMATCH {key}: page {got.get(key)!r}, native {value!r}")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=CORE)
    ap.add_argument("--url", help="the page as a node serves it (http://localhost:1633/bzz/REF/)")
    ap.add_argument("--gateway", help="read every chunk through this gateway")
    ap.add_argument("--index", help="the page's ?index= (none: walk every cone)")
    ap.add_argument("--bridge", choices=("jspi", "retry"),
                    help="how Python waits for Swarm (default: the page decides); "
                         "retry is what Pyodide on iOS needs")
    ap.add_argument("--iphone", action="store_true",
                    help="report an iPhone's platform, as Freedom on iOS does (Pyodide then takes its "
                         "JavaScript trampoline, and the page must read by retrying)")
    ap.add_argument("--publish", action="store_true",
                    help="also publish your own store through the node and check it against odag "
                         "(writes a few chunks with BEE_BATCH or --batch)")
    ap.add_argument("--batch", default=os.environ.get("BEE_BATCH"))
    args = ap.parse_args()
    publish = None
    if args.publish:
        if not args.batch:
            sys.exit("--publish writes to Swarm: name the batch with --batch ID or BEE_BATCH")
        publish = args.batch
    queries = {"node": ["fruit", "food", "apple", "piano-lesson", "durian-not-a-category"],
               "get": ["fruit", "berry", "fruit produce", "lesson", "physical-object", "event food"],
               "below": [("apple", "food"), ("apple", "tool"), ("piano-lesson", "teaching")]}
    want = native(args.root, queries)
    bad = 0
    if args.url:
        print(f"over HTTP: {args.url}")
        got, _ = asyncio.run(check_page(args.url, args.root, queries, freedom=False, mode=args.bridge, iphone=args.iphone,
                                        publish=publish))
        bad += 1 if got is None else compare(got, want)
    elif args.gateway:
        server = serve(os.path.join(HERE, "dist"))
        url = f"http://127.0.0.1:{server.server_port}/index.html"
        print(f"through the gateway {args.gateway}: {url}")
        got, _ = asyncio.run(check_page(url, args.root, queries, freedom=False, gateway=args.gateway, mode=args.bridge,
                                        iphone=args.iphone, publish=publish))
        bad += 1 if got is None else compare(got, want)
        server.shutdown()
    else:
        server = serve(os.path.join(HERE, "dist"))
        url = f"http://127.0.0.1:{server.server_port}/index.html"
        print(f"Freedom's path (stand-in window.swarm over {API}): {url}")
        got, calls = asyncio.run(check_page(url, args.root, queries, freedom=True, index=args.index, mode=args.bridge,
                                               iphone=args.iphone, publish=publish))
        print(f"  window.swarm calls: {calls}")
        bad += 1 if got is None else compare(got, want)
        server.shutdown()
    print("all answers match the native reader" if not bad else f"{bad} mismatches")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
