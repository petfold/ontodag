# OntoDAG on Swarm, in the browser

An organiser for your own things (BROWSER.md §17). Python (ontodag and
recordstore) runs under Pyodide.
- **Your store** is a local `.od` file, the format `odag` reads: saved
  back in place where the browser allows it (Chrome, Freedom from 0.8.8),
  downloaded where it doesn't (Brave, an older Freedom), and published to
  Swarm when you choose, as `odag -f swarm:NAME` does, under a key you
  keep in a file: through the node that served the page, or in Freedom
  Browser through Freedom's own node (its nightly of 2026-11-12 or
  later).
- **The vocabularies** (the packs, shipped beside the page as
  `packs.json`) are shown beside it in any combination. While you type,
  they suggest names with where each sits, core's also by its WordNet
  words.
- **A published store** can still be browsed read only, straight from
  Swarm, through Freedom Browser's `window.swarm` or a Swarm node or
  gateway over HTTP, nothing downloaded whole.

Design and measurements: `docs/plans/BROWSER.md` §10–§17.

Stable address (a feed manifest; every publish advances the feed, so it
always opens the current version): `bzz://eaaa79002b255222218984bc54a73131adcf720180f06542c1c8e176973a2a23/`. The publisher key is
`~/.ontodag/page-feeds/ontodag.key` on the publishing machine (never
committed); `ontodag/demo/freedom/page_feed.py` makes and moves the feed.

Names: `bzz://ontodag.gwei/` in Freedom Browser, `https://ontodag.gwei.domains/`
in any browser, and `http://localhost:1633/bzz/ontodag.eth/` with a local Bee
node such as Swarm Desktop, no gateway (all resolve the feed; `../DOMAINS.md`
beside the repos).

Published, behind the names since 2026-10-15 (feed update 10): the
organiser (BROWSER.md §17) built from the 0.34.0 release (registry 6.0;
Files… keeps when a photo was taken, and says it leaves out where until
Publish encrypts), with Publish (§16), the save help (§14.1), whole-blob
reads from a node or a gateway (§10.1), and the packs' cone summaries made
under registry 6.0 (`CONE_INDEXES`),
`bzz://9708569d867478601f790f99d474dd2e0b9ee3c3d7564f0050acb3411a386ea8/`
(Pyodide loaded from the shared folder `PYODIDE` in `runtime.js`; through a
node: `http://localhost:1633/bzz/9708569d867478601f790f99d474dd2e0b9ee3c3d7564f0050acb3411a386ea8/`, which is also where Publish
works; in any browser, through the public gateway,
serve `dist/` and add `?gateway=https://api.gateway.ethswarm.org`). The
versions before it were `bzz://edbd87134ba6975011916e93eba0a0cd4d96bb74a511f0fcba8617b9a256d177/` (update 9, the 0.33.1 release with whole-blob reads),
`bzz://480d23a724534f35ca59858fde3de3d47e906cdb105945d139db929d372db920/` (update 8),
`bzz://c9e24c73b8f1f0f304d7f7498131e679a106be93e03ec33ee46d185f0e279380/` (update 7),
`bzz://44bb7def0aad9712c282bf17de4757a33d95ac5becba59eb8866a32008393847/` (update 6) and
`bzz://22d1e16bebfd0afccdddb2060b5669f68c26b66c19d94cd58eb1d992bfc74d8a/` (update 5).

| file | what it is |
|---|---|
| `index.html`, `app.js` | the page: your store first (New, Open, Save; Add with suggestions, a category's page with above, below and about, Put under, Remove, Find), the vocabularies shown beside it (`ontodag.browser.Organiser`), Publish and Get from Swarm under a key file, and a published store browsed read only (by its pinned root: a category with what is above and below it, `get`, `below`) |
| `packs.json` | made by `build.py`, not kept here: every pack's canonical text, for the vocabularies (loading text is ten times quicker than building a pack in the page) |
| `publish.js` | writing your store (BROWSER.md §16): the key (`Key`, signing as Bee checks), the `Stage` Python's `StagedBlobs` writes into, `NodeWriter` (the node's batches, plain uploads, `/stewardship`, the feed found by probing and written with `POST /soc`), `FreedomWriter` (Freedom's own node through `window.swarm`: a blob as the chunks of its plain tree, the feed update as the single-owner chunk the page signed) and `uploadStaged` |
| `pycall.js` | how Python waits for Swarm: JSPI, or retrying where JSPI cannot suspend Python (Pyodide on iOS; BROWSER.md §15) |
| `localfile.js` | opening and saving a local file: in place where the browser allows it, by file input and download elsewhere |
| `savehelp.js` | where Save can only download (Brave, Freedom before 0.8.8, Firefox, Safari): a dialog naming the browser's ask-where-to-save setting, its address copied to paste, and in Brave the File System Access flag, offered only after a yes (BROWSER.md §14.1); `node test/test_savehelp.mjs` checks which help each browser gets |
| `runtime.js` | where a page loads Pyodide from: the shared folder, asked of Freedom, of the node that served the page or of the public gateway, or the page's own copy where the build bundled one. No link names it (`?gateway=` says only where stores are read): the runtime is a script in the page where a key file is opened. loopmarket's page uses this file too |
| `swarm.js` | the Swarm layer: `FreedomSwarm`, `HttpSwarm`, `ChunkReader` (whole blobs where the client hands them over, chunk trees joined otherwise, everything checked against its address, an IndexedDB cache), `treeChunks` (a blob's plain tree, for addresses and for writing chunk by chunk), `BlobStore` for Python |
| `vendor/noble-hashes/` | keccak-256 and the hashes secp256k1 needs (MIT), as `swarm.js` and `publish.js` import them |
| `vendor/noble-curves/` | secp256k1 (MIT, 1.9.7), for `publish.js` |
| `build.py` | assembles `dist/` (the page and wheels built from this checkout and recordstore's, about 0.5 MB); `--publish --batch ID` uploads it to a Bee node. Pyodide is not in it: the pages load it from its own folder on Swarm (`runtime.js`, `PYODIDE`), published once with `--pyodide-only`; `--bundle-pyodide` puts a copy in instead and says so in `wheels/manifest.json`, which is how the page knows to load it |
| `check.py` | runs `dist/` in Chromium against a Bee node and compares every answer with Python reading the same root: through a stand-in for Freedom's provider (default), the node over HTTP (`--url`), or a gateway (`--gateway`); then drives your own store through the page's buttons (new, put, save by download, open by file input, remove). `--bridge retry` forces reading by retrying; `--iphone` reports an iPhone's platform, so the page runs as on iOS. `--publish` (with `BEE_BATCH`) also publishes a store under a throwaway key and checks it against `odag` with the same key: read back natively, `odag` adds to it, the page folds that in, a fresh `odag` reads the union, and a new store gets it from Swarm |
| `freedom_check.cjs` | runs the published page in real Freedom Browser from a Freedom checkout (`node freedom_check.cjs REF [--connect]`) |
| `publish_index.py` | publishes packs' cone summaries (`ontodag.cones`) for the page to pin: a broad category in one record instead of a walk |
| `test/` | `swarm.js` checked against swarmfs's splitter: `python3 test/make_vectors.py > v.json && node test/test_swarm.mjs v.json`; with `BEE_BATCH`, `test/make_coded.py > c.json` adds trees the node erasure-coded at every level (`node test/test_swarm.mjs v.json c.json`). `publish.js` checked against swarmfs's signer and splitter: `node test/test_publish.mjs test/feed_vector.json v.json` (the vector made by `test/make_feed_vector.py`). The page in Freedom, reading whole blobs and publishing, against a stand-in for its provider written from Freedom's source (`test/freedom_standin.mjs`): `node test/test_freedom.mjs v.json test/feed_vector.json`; `runtime.js`: `node test/test_runtime.mjs` (the address under each way a page is reached, and that no link changes it) |

The page needs recordstore's `RecordStore.get_many` (unreleased until the
next recordstore release); `build.py` builds recordstore from its checkout.
