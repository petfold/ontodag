// node demo/freedom/test/test_runtime.mjs
// runtime.js: where a page loads its Python runtime from. Wherever the page
// itself came from and whatever its link carries, that is the pinned folder,
// or the page's own copy where the build put one. The pages (this one's
// app.js; loopmarket's, given as an argument) take the address from here and
// read no ?pyodide= themselves.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { GATEWAY, PYODIDE, pyodideBase } from "../runtime.js";

let failures = 0;
const check = (ok, what) => { console.log(`${ok ? "ok  " : "FAIL"} ${what}`); if (!ok) failures++; };

// A link that names another site every way a link has named one.
const other = "https://other.example";
const link = `?pyodide=${encodeURIComponent(`${other}/`)}&gateway=${encodeURIComponent(other)}&root=${"ab".repeat(32)}`;
const at = (page) => new URL(page + link);

const cases = [
  ["in Freedom, the pinned folder over bzz", at(`bzz://${"cd".repeat(32)}/`), false, `bzz://${PYODIDE}/`],
  ["through a node, the pinned folder from the node that served the page",
    at("http://localhost:1633/bzz/ontodag.eth/"), false, `http://localhost:1633/bzz/${PYODIDE}/`],
  ["from a web address, the pinned folder from the public gateway",
    at("https://mirror.example/page/index.html"), false, `${GATEWAY}/bzz/${PYODIDE}/`],
  ["where the build bundled one, the copy in the page's own folder",
    at("https://mirror.example/page/index.html"), true, "https://mirror.example/page/pyodide/"],
  ["bundled and read through a node, the same",
    at(`http://localhost:1633/bzz/${"cd".repeat(32)}/`), true, `http://localhost:1633/bzz/${"cd".repeat(32)}/pyodide/`],
];
for (const [what, location, bundled, expected] of cases) {
  const base = pyodideBase(location, bundled);
  check(base === expected, `${what}: ${base}`);
  check(!base.includes("other.example"), "  and not the site the link names");
}
check(/^[0-9a-f]{64}\/pyodide$/.test(PYODIDE), "the pinned folder is a Swarm reference and a path in it");

for (const path of [fileURLToPath(new URL("../app.js", import.meta.url)), ...process.argv.slice(2)]) {
  const app = readFileSync(path, "utf8");
  check(/pyodideBase\(location\b/.test(app), `${path} takes the address from runtime.js`);
  check(!/get\(\s*["']pyodide["']\s*\)/.test(app), "  and reads no ?pyodide=");
}

if (failures) { console.log(`${failures} failed`); process.exit(1); }
console.log("all passed");
