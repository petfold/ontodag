"""The page's Swarm layer, run under node. swarm.js against chunk trees
made by swarmfs's splitter: addresses, trees from 0 to 600 KB, a tampered
or missing chunk refused, one read per chunk. publish.js against swarmfs's
signer: a feed update signed byte for byte the same. Both through a
stand-in for Freedom Browser's provider: whole blobs read in one call, and
a store published through Freedom's own node. savehelp.js: which
browser setting it offers where a page saves only by downloading. Without
swarmfs, make_vectors.py's splitter on pycryptodome (the `act` extra, so
CI) makes them, checked against swarmfs's where both are present. Skips
without node, or with neither splitter."""

import importlib.util
import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(os.path.dirname(HERE), "demo", "freedom")


@unittest.skipUnless(shutil.which("node"), "needs node")
@unittest.skipUnless(importlib.util.find_spec("swarmfs") or importlib.util.find_spec("Crypto"),
                     "needs swarmfs or pycryptodome for the splitter")
class TestSwarmJs(unittest.TestCase):
    def test_swarm_js_joins_and_checks_chunk_trees(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vectors = os.path.join(d, "vectors.json")
            with open(vectors, "w") as fh:
                subprocess.run([sys.executable, os.path.join(PAGE, "test", "make_vectors.py")],
                               check=True, stdout=fh)
            run = subprocess.run(["node", os.path.join(PAGE, "test", "test_swarm.mjs"), vectors],
                                 capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertNotIn("FAIL", run.stdout)
        self.assertIn("tampered leaf refused", run.stdout)


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestPublishJs(unittest.TestCase):
    """The page's writing half (demo/freedom/publish.js): a feed update
    signed in the page is byte for byte the one swarmfs signs (the vector in
    test/feed_vector.json), and blobs are addressed as the splitter does."""

    def run_node(self, *args):
        run = subprocess.run(["node", os.path.join(PAGE, "test", "test_publish.mjs"), *args],
                             capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertNotIn("FAIL", run.stdout)
        return run.stdout

    def test_a_feed_update_signed_in_the_page_is_swarmfs_s(self):
        out = self.run_node(os.path.join(PAGE, "test", "feed_vector.json"))
        self.assertIn("byte for byte libsecp256k1's", out)

    @unittest.skipUnless(importlib.util.find_spec("swarmfs") or importlib.util.find_spec("Crypto"),
                         "needs swarmfs or pycryptodome for the splitter")
    def test_blobs_are_addressed_as_the_splitter_does(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vectors = os.path.join(d, "vectors.json")
            with open(vectors, "w") as fh:
                subprocess.run([sys.executable, os.path.join(PAGE, "test", "make_vectors.py")],
                               check=True, stdout=fh)
            out = self.run_node(os.path.join(PAGE, "test", "feed_vector.json"), vectors)
        self.assertIn("address of a 600000-byte blob", out)

    @unittest.skipUnless(importlib.util.find_spec("coincurve") and importlib.util.find_spec("swarmfs"),
                         "needs swarmfs with coincurve to sign the vector again")
    def test_the_vector_is_what_swarmfs_signs(self):
        import json
        run = subprocess.run([sys.executable, os.path.join(PAGE, "test", "make_feed_vector.py")],
                             capture_output=True, text=True, check=True)
        with open(os.path.join(PAGE, "test", "feed_vector.json")) as fh:
            self.assertEqual(json.loads(run.stdout), json.load(fh))


@unittest.skipUnless(shutil.which("node"), "needs node")
@unittest.skipUnless(importlib.util.find_spec("swarmfs") or importlib.util.find_spec("Crypto"),
                     "needs swarmfs or pycryptodome for the splitter")
class TestFreedomJs(unittest.TestCase):
    """The page in Freedom Browser (demo/freedom/test/test_freedom.mjs),
    against a stand-in for its window.swarm written from Freedom's source
    (test/freedom_standin.mjs): what the page publishes through Freedom's
    node is the splitter's chunks and the feed update swarmfs signs, and
    whole blobs are read in one call each, checked."""

    def test_the_page_reads_and_publishes_through_freedom(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            vectors = os.path.join(d, "vectors.json")
            with open(vectors, "w") as fh:
                subprocess.run([sys.executable, os.path.join(PAGE, "test", "make_vectors.py")],
                               check=True, stdout=fh)
            run = subprocess.run(["node", os.path.join(PAGE, "test", "test_freedom.mjs"), vectors,
                                  os.path.join(PAGE, "test", "feed_vector.json")],
                                 capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertNotIn("FAIL", run.stdout)
        self.assertIn("a 600000-byte blob published through Freedom is the splitter's 150 chunks", run.stdout)
        self.assertIn("Freedom hands over whole blobs", run.stdout)
        self.assertIn("a feed update another key signed is refused", run.stdout)


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestLocalFileJs(unittest.TestCase):
    def test_files_open_and_save_as_each_browser_allows(self):
        run = subprocess.run(["node", os.path.join(PAGE, "test", "test_localfile.mjs")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("all passed", run.stdout)


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestRuntimeJs(unittest.TestCase):
    """Where the page loads its Python runtime from (demo/freedom/runtime.js).
    A link named the site: `?pyodide=URL` anywhere, and `?gateway=URL` on a
    page served from a web address, so whoever wrote a link ran their script
    in the page where a person opens a key file (loopmarket's review of
    2026-11-13, BR-4; its question 62, decided by Peter 2026-12-03)."""

    def test_no_link_names_the_runtime_s_address(self):
        run = subprocess.run(["node", os.path.join(PAGE, "test", "test_runtime.mjs")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("all passed", run.stdout)

    def test_the_page_asks_no_site_a_link_names_for_its_runtime(self):
        """The page itself, in Chromium: served from a web address and as a
        node serves it, each opened by a link that names another site. That
        site is never asked, and the page asks for the pinned folder."""
        try:
            from playwright.sync_api import Error, sync_playwright
        except ImportError:
            self.skipTest("needs playwright")
        import functools
        import http.server
        import json
        import re
        import tempfile
        import threading
        sys.path.insert(0, PAGE)
        try:
            from build import PAGE_FILES
        finally:
            sys.path.remove(PAGE)
        asked = []

        class Other(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                asked.append(self.path)
                self.send_response(404)
                self.end_headers()

        class Page(http.server.SimpleHTTPRequestHandler):
            """The folder at / and, as a node serves a reference, under /bzz/REF/."""
            def log_message(self, *args):
                pass

            def translate_path(self, path):
                return super().translate_path(re.sub(r"^/bzz/[0-9a-f]{64}/", "/", path))

        def serve(handler):
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.addCleanup(server.shutdown)
            return f"http://127.0.0.1:{server.server_port}"

        with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
            for f in PAGE_FILES:
                shutil.copy(os.path.join(PAGE, f), d)
            shutil.copytree(os.path.join(PAGE, "vendor"), os.path.join(d, "vendor"))
            os.makedirs(os.path.join(d, "wheels"))
            with open(os.path.join(d, "wheels", "manifest.json"), "w") as fh:
                json.dump({"wheels": []}, fh)
            here, other = serve(functools.partial(Page, directory=d)), serve(Other)
            try:
                browser = p.chromium.launch()
            except Error:
                self.skipTest("needs playwright's Chromium (playwright install chromium)")
            link = f"?pyodide={other}/&gateway={other}"
            for page_url in (f"{here}/index.html", f"{here}/bzz/{'cd' * 32}/index.html"):
                del asked[:]
                wanted = []

                def route(r):
                    # nothing leaves this machine: what the page asks elsewhere is refused
                    if r.request.url.startswith("http://127.0.0.1"):
                        r.continue_()
                    else:
                        r.abort()
                page = browser.new_page()
                page.on("request", lambda r: wanted.append(r.url))
                page.route("**/*", route)
                page.goto(page_url + link)
                page.wait_for_function("document.getElementById('status').textContent.startsWith('Could not start')")
                self.assertEqual(asked, [], f"{page_url}: the site the link names was asked")
                runtime = [u for u in wanted if u.endswith("/pyodide.js")]
                self.assertTrue(runtime and all(re.search(r"/bzz/[0-9a-f]{64}/pyodide/pyodide\.js$", u)
                                                and not u.startswith(other) for u in runtime), runtime)
                page.close()
            browser.close()


@unittest.skipUnless(shutil.which("node"), "needs node")
class TestSaveHelpJs(unittest.TestCase):
    def test_the_help_fits_the_browser(self):
        run = subprocess.run(["node", os.path.join(PAGE, "test", "test_savehelp.mjs")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("all passed", run.stdout)
