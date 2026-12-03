// Where a page loads its Python runtime from: an address fixed here, or the
// page's own copy where its build put one. Nothing a link carries reaches it.
// The runtime is a script and runs with the page's rights, in the page where
// a person opens their key file, so a link that named its site would let
// whoever wrote the link run their code there. loopmarket's page loads the
// same folder through this file (its browser/build.py copies it in).

// Pyodide 0.27.7 is published once, as its own folder on Swarm, and every
// page loads it from there: it is never stamped again with a page, and a
// browser caches it under one address for every page and version. Until its
// own folder is published, the copy inside the published ontodag page.
export const PYODIDE = "e0f26cbbcf0985f518fc6ffcdcad9d6ff121b1a5bd10deea6be430e83be7926a/pyodide";

// Whom a page that was not itself read from Swarm asks for that folder. Not
// the gateway a link names: ?gateway= says where stores and books are read,
// not where the page's code comes from.
export const GATEWAY = "https://api.gateway.ethswarm.org";

// `location` says where the page itself came from (its scheme, host and
// path); its query is never read. `bundled`: the build put a copy in the
// page's own folder and said so in wheels/manifest.json (build.py
// --bundle-pyodide), which only the page's publisher writes.
export function pyodideBase(location, bundled = false) {
  if (bundled) return new URL("pyodide/", location.href).href;
  if (location.protocol === "bzz:") return `bzz://${PYODIDE}/`;
  if (location.pathname.startsWith("/bzz/")) return `${location.origin}/bzz/${PYODIDE}/`;
  return `${GATEWAY}/bzz/${PYODIDE}/`;
}
