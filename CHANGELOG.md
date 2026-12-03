# Changelog

All notable changes to this project are documented here. The format is based
on [Keep a Changelog](https://keepachangelog.com/); versions follow
[Semantic Versioning](https://semver.org/) (0.x: minor bumps may change
behavior; the **unit registry** carries its own MAJOR.MINOR compatibility
contract, noted per release).

Back-filled 2026-08-01 from the release history. Versions 0.8.0 and 0.9.0
were completed and tagged in the code but never reached PyPI (the tag-driven
publish workflow was bypassed and the manual uploads never ran); their
features first shipped to users in 0.10.0. They are kept as entries because
the version numbers appear in commit history and docs.

## [Unreleased]

### Added

- **The page publishes your store through Freedom Browser** (BROWSER.md
  §16). Freedom's nightly of 2026-11-12 takes a single-owner chunk the
  page signed (`swarm_publishSingleOwnerChunk`, asked for as
  freedom-browser#647), so the key file that owns a store's feed through
  a node owns it in Freedom too. The page's `FreedomWriter` sends each
  blob as the chunks of its plain tree and the feed update as the chunk it
  signed; Freedom's node pays, chooses the batch and asks the person.
  Checked against a stand-in written from Freedom's source and against
  bee-js, with which Freedom verifies; not yet run in a real Freedom.

### Changed

- **In Freedom the pages read whole blobs** (`swarm_readData`, in Freedom
  since 0.8.8; BROWSER.md §10.1): one read of the site's budget per blob,
  checked by recomputing its address, as from a node or a gateway. A
  Freedom without the call, or a blob larger than a site may read in a
  minute, is read chunk by chunk as before.
- **In Freedom the page saves back to your file** (question 48, BROWSER.md
  §14.1): the file pickers are on by default there now that Freedom 0.8.8
  is released. An older Freedom refuses them once and downloads from then
  on, as before.

### Fixed

- **No link names where the page loads its Python runtime from**
  (loopmarket's review of 2026-11-13, BR-4; its question 62, decided by
  Peter 2026-12-03 for both pages). The page took `?pyodide=URL` and
  loaded Pyodide from there, and served from a web address it took the
  runtime from `?gateway=URL` too: a link was enough to run its writer's
  script in the page where a person opens a key file. The address is
  fixed in `demo/freedom/runtime.js` and follows only where the page
  itself came from: Freedom, the node that served it, or the public
  gateway. `?gateway=` still says where stores are read. A page built
  with `--bundle-pyodide` loads its own copy, which its manifest names.
- **Suggestions stay when the field is back in focus.** The page hid the
  suggestions 150 ms after a field lost the focus, also when the person
  was back in it and typing by then: after Add, a quick return to the
  field showed nothing until another key was pressed.

The pages behind `ontodag.gwei` and `ontodag.eth` get these with their
next feed update.

## [0.35.1] — 2026-11-12

Filing costs about a third of what it did. No stored form, answer or
interface changes, and every root stays where it was. Contract 0.7,
registry 6.0, prelude 5, surface 0.2, core 14.

### Changed

- **Filing an ordinary item costs about a third of what it did.** A put of
  a new item under three categories, over core and the ten domain packs,
  took 0.88 ms and takes 0.25 ms; the suite runs half a minute faster. The
  stored form and every answer are the same. Each edge used to ask every
  declared role in turn whether it named the node (the packs declare
  fifty), and climbed twice to learn that nothing was below a leaf just
  made. The argument index now answers the first on a resident graph, and
  nothing asks the second; a leaf that no term names goes through no role
  upkeep at all. A walk no longer fills the memo with the plain names it
  passes. Checked by running the old code beside the new on every call the
  suite makes (about 620,000 calls of the search for moved terms, 1.2
  million checks of self-containment, 786,000 leaves), and pinned by counts
  in `tests/test_hops.py`.
- **A candidate `get` probes is climbed from once.** The one climb looks
  for every category still in the query; before, each was an `is_below`
  question of its own. A term in the query is still asked by itself. The
  answers are the same (every probe of the suite answered both ways, and
  12,000 random queries in all three planner modes); queries of two or
  three broad terms run 5 to 10% faster, since most of their time is the
  walks and climbs themselves.

## [0.35.0] — 2026-10-25

Core v14, and record stores that keep no record of a derived term. In core
a plain name now means its everyday sense, and several parents mean AND:
4,753 categories in fourteen branches, with the ten domain packs rebuilt
over it. Every store's root moves; its knowledge id names its canonical
text, which is form 2. Needs recordstore 0.25. Contract 0.7, registry 6.0,
prelude 5, surface 0.2, core 14.

### Changed

- **Core v14: the everyday-sense review** (Peter, ontodag-core's
  docs/REVIEW_V14.md, 2026-10-16 to 2026-10-25). Every core item was re-read:
  - a plain name means its everyday, most frequent sense, and the others
    are qualified (`woodworking-plane`, `web-feed`) or left to a pack;
  - several parents mean AND, so each must hold of the child;
  - `concept` is dropped and `quantity` merged into `amount`; `amount`,
    `relation` and `part` are top branches now, fourteen in all;
  - duplicates are merged (`seashore` into `coast`, `purchase-price` into
    `price`), and 37 everyday words move from the packs into core
    (`market`, `goods`, `salary`, `editor`).

  Core goes from 4,986 categories to 4,753. A rename or a retraction does
  not propagate by merge, so a store that adopted v13 keeps v13's names
  until it adopts afresh; every golden root moves, the union's (core and
  all ten, 11,642 categories) and the Swarm roots with them.
- **The domain packs over core v14**: physics 6, mathematics 4,
  chemistry 4, biology 4, medicine 8, ai 6, economics 8, computing 6,
  geography 7 and space 6, about 6,700 categories together. A pack may
  carry an entry for a core name where it refines it with a parent of its
  own; merged with core, core's edge is implied. `mathematical-object` is
  the mathematics pack's own top-level name, written parentless as core
  writes its branches and not borrowed; the packs that borrow it name
  `mathematics` in `USES`, and `unplaced_borrowings` no longer offers a
  sibling for a name that already sits where the sibling puts it.
  `butcher` belongs to ontodag-core's occupations pack, which does not ship
  yet, so economics carries it (`butcher ⊑ merchant, worker`) rather than
  leave it at the top.
- **The other words for core's names follow its current senses**
  (`core_words`): each name's WordNet synset is now the one core's build
  records for it, so a re-sensed name no longer offers its old sense's
  words, and `pressure`, which the prelude declares, has none.
- **recordstore 0.25 is the floor** (base, `store` and `swarm`), for the
  prefix proofs below.
- **Record stores keep no record of a derived term** (Peter, 2026-10-22):
  a term whose only parent is its anchor, with no metadata and no payload
  (`in(alps)` under `in`, `mass(5kg)` under `mass`), is named only in the
  `up` of the records filed under it. Its anchor's record leaves it out of
  `down` and counts such terms (`"terms": n`, only when there are any).
  `EagerOntoDAG` derives them on hydration, `sync` and `merge_delta`
  materialize one a peer's record names, and `ontodag.migrate` replays
  them under their anchors. Family pins keep their records (schema, a
  handful). **Every store's root moves** (the records changed); the
  knowledge id does not.
- **The lazy reader loads the whole store for a term**: the first time a
  walk reaches a term-shaped name with no record, or needs the children of
  a record that counts terms, `LazyOntoDAG` reads every record and derives
  the terms, then answers from memory. Plain-name queries and plain
  `SparseOntoDAG` writes stay lazy; the declaration walks (`_heads`,
  `_dimension_of`, `_escapes`) read a head's record without its terms
  (`_schema_node`).
- **`is_below` certificates for such answers carry the whole store**
  (certificate version 2): a recordstore prefix proof of every record
  (`prove_prefix("")`, recordstore 0.25), since no per-key proofs show that
  no other record is filed under a term. A walk that touches no derived
  term keeps version 1. An older recordstore cannot prove or check one
  (`certificates.NeedsPrefixProofs`).
- **Canonical `.od` text no longer writes a term's line when the line says
  only where the term is anchored** (canonical form 2): `'in(alps)' in`,
  `'about(address)' about`, `'mass(5kg)' mass`, `'linear-dimension(area)'
  linear-dimension`. A load derives each from the lines that file
  something under it. A term keeps its line when it says more: a second
  parent, metadata, or nothing filed under it; unit declarations always
  keep theirs. The marker gains a fourth field, the form (`#:canonical
  <registry> <sha256> 2`); form-1 files (three fields, 0.30.x) are still
  trusted and built as written, and a release that knows only form 1 reads
  a form-2 file as a merge of its lines, which derives the same terms. The
  store is unchanged: equal knowledge, equal root; knowledge ids move,
  since they name the text. Core loses 45 lines, the prelude 9, and a
  geography store one line per place something is filed `in()`. A
  hand-written or older file's family pin met only as a parent
  (`x 'linear-dimension(area)'`) now loads under its kind node, where
  before it went to the top level.
- **`POST /dag/pack` adopts as `odag pack` does**: through `packs.apply`, so
  a domain pack brings `core` along when the store lacks it, instead of
  leaving core's names as unfiled top-level stubs. The answer names, under
  `uses`, the sibling packs whose borrowed names are still unfiled.

### Added

- **Knowledge ids** (`ontodag.knowledge`, PACKS.md §15): the Swarm (BMT)
  reference of a store's canonical `.od` text. Equal knowledge has one id
  whatever keeps it (a file, `rs:`, `swarm:`) and however it was built;
  the root still names how a store keeps it (its trie, by its backend's
  hash). `odag status` prints `knowledge = …` (with the `swarm` extra);
  `odag publish` uploads the text and prints the id, refusing an
  encrypted store and saying when the node does not yet report the
  content retrievable; `merge`, `merge --diff` and `import` take
  `knowledge:ID`, checking the fetched bytes against the id before
  reading them. Golden knowledge ids pin three shipped packs.
- **Soft dependencies between domain packs**: `packs.uses(name)` (a
  module's `USES`, which ontodag-core's regen writes, else derived from
  `BORROWED`) and `packs.unplaced_borrowings(dag, name)`. `odag pack NAME`
  prints a note to stderr naming each sibling whose names are still unfiled
  (`odag pack computing` files them). It is offered and never adopted: core
  is the only dependency that ships as closure.

## [0.34.0] — 2026-10-15

When and where your photos were taken, and a role's rectangle written as
`geo` writes it. A photo's or a video's version is filed under what its
own metadata says (question 49's step 1), and every version under
`modification-time(…)`. A role of `geo` takes its rectangle bare,
`from(48.85..48.87,2.28..2.32)` (question 50): registry 6.0, a major,
kept so when re-put (an older reader refuses a newer store or offer by
its major); `python3 -m ontodag.migrate STORE` moves a store. Contract
0.7, prelude 5, surface 0.2. Removing `folders.time_value` makes this a
minor, so ontodag-fs's ceiling rises with it.

### Added

- **When and where a photo or a video was taken** (BROWSER.md §17,
  questions 49 and 50): `ontodag.capture` reads it from the file's own
  metadata, standard library only (EXIF in JPEG, TIFF and raw formats,
  PNG, WebP, HEIC and AVIF; MP4's and MOV's own). `odag file`, `odag
  folder` and the page file a photo's version under `capture-time(…)`
  and `capture-geo(…)`, so `get capture-time(2026-07)
  capture-geo(41.8..42,12.4..12.6)` finds July's photos from Rome. The
  organiser's heads (`modification-time`, `capture`, `capture-time`,
  `capture-geo`, and `capture-in` for a place you say) are declared the
  first time a store files a file. Into a `swarm:` store the place goes
  only with `--places`; the page keeps places out of its store until
  Publish encrypts.

- **The page files your files** (BROWSER.md §17): Files…, with Open a
  folder… and Add files…, on `ontodag.folders` as `odag folder` and `odag
  file` are (`Organiser.files_plan`, `files_look`, `files_file`,
  `files_undo`). A folder is read, never written:
  - its files are listed by kind, hidden and temporary ones skipped, and
    hashed in the page;
  - what is not yet filed is ticked and filed under categories, each file
    a document with its content as a version;
  - an edited file is filed as a new version of its document, with undo;
  - single files are offered as a new version of a document of their
    name.

### Changed

- **A version is filed under `modification-time(…)`**, not `time(…)`, so
  a photo's capture time can sit beside it; `odag get
  modification-time(2026-10)` finds what changed in October. Versions
  filed before keep their `time(…)`.
- **Registry 6.0: a role of a rectangle head takes its rectangle bare**
  (question 50, decided by Peter 2026-10-15; DIMENSIONS.md §23), as a role
  of time takes its time: `from(48.85..48.87,2.28..2.32)`, stored so.
  `from(geo(48.85..48.87,2.28..2.32))` is still taken, as the same value,
  and stored bare. A word in a role of `geo` names a filed place, as
  before; one that is neither a filed place nor a rectangle is refused.
  - **Migrate step:** `python3 -m ontodag.migrate STORE.od`, or `rs:PATH`
    or `swarm:NAME`; the replay spells every role's rectangle bare. Until
    then a store reads as it was stored, in every residency, and `odag
    status` lists what it holds the old way (`old_spellings()`); a native
    file from before is re-spelled as it loads.
  - **`python3 -m ontodag.migrate rs:PATH`** (or `swarm:NAME`) migrates a
    store `odag` opens in place, as one new state on its history, the way
    `odag import` writes a file, so `odag undo` goes back; before, a
    record store took `migrate_record_store` in a program.
  - **A major:** an older ontodag takes a new store's bare rectangles for
    opaque names, and loopmarket refuses an offer whose registry major
    differs from the one it runs. Cone summaries and certificates made
    under registry 5 are not used by this release.
- **A lazy or sparse reader walks a stored node by the name it is stored
  under** when its name in the current spelling is not stored, as the
  eager reader does. Without it, on a store written under registry 5, a
  query found `from(geo(46.2..46.8,17..19))` and missed what was filed under
  it.
- **Saving back to an opened file asks once with the save dialog where the
  browser refuses to write it.** Freedom 0.8.8 grants read on a file opened
  in the open dialog and write only on one picked in the save dialog (#671).
  The page then asks where to save, named after the opened file, and writes
  in place from then on, instead of giving up on file pickers and
  downloading. Tried in Freedom's nightly; the pickers stay off by default
  in Freedom until 0.8.8 is released (`?pickers=1` turns them on).
- **The pages read whole blobs from a node or a gateway** (`GET /bytes`),
  one request each, checked by recomputing the blob's address with Swarm's
  own rules, so the node does the joining and its recovery from parity and
  root copies. A blob that does not check out, such as a tree the node
  erasure-coded, is read chunk by chunk as before. In Freedom, which offers
  only chunk reads, the page still joins trees itself (BROWSER.md §10.1).

## [0.33.1] — 2026-10-15

### Changed

- **Every upload names its redundancy level** (question 47, decided by
  Peter 2026-10-15): level 1 for a blob up to 4 KB, so Bee also writes
  two copies of it and its reference is unchanged, level 0 above, so a
  reference is always the one Swarm's own rules give. The page's writer
  sent 0 for everything; `odag`'s `swarm:` stores and the packs (through
  swarmfs) and `loop` (through recordstore) sent none and got Bee's
  default. Built in swarmfs 0.15.0 and recordstore 0.24.0, this release's
  floors (`recordstore>=0.24.0`; `swarmfs[feeds]>=0.15.0` in `[swarm]`),
  and in the page. With them a `swarm:` store can also hold a blob over
  4 KB: before, swarmfs refused the node's coded reference for it.

### Fixed

- **The page's writer outlasts a light node's 500s for a missing feed
  update.** Probing for the next free index, Publish (and loopmarket's
  page, which copies `publish.js`) gave up after five tries in about 8 s,
  while the node answered 500 for an update nobody had written, at once
  while it remembered the failed retrieval, before its 404. It now asks
  with `SwarmFeedPointer`'s budget (15 tries, about a minute), and a 500
  that never ends is still an error, never read as "none". Found
  withdrawing an offer from loopmarket's page in a fresh session.

## [0.33.0] — 2026-10-14

Your own things, organised where they are (BROWSER.md §17, questions 37
to 46, decided by Peter 2026-10-11 to 2026-10-14).
- **`odag folder` and `odag file`** file your files, single ones or a
  folder's, as documents named by the files, with each content they have
  had below them as a version (`sha256:…`), recognising an edit by name.
- **Suggestions while typing** come from the packs, and from core's
  WordNet words (`ontodag.suggest`, `ontodag.core_words`).
- **The browser page** is an organiser for your own store, with the packs
  shown beside it. It publishes your store through your own node under a
  key you keep in a file, and reads by retrying on iPhones.

recordstore 0.23.0 is the floor (`get_many`, and an unreachable trie node
read as unavailable rather than absent).

### Fixed

- **Suggestions open above the field when the keyboard covers the screen
  below it.** Freedom on Android scrolls a field to just above the
  keyboard, so the list opened out of sight. Found by Peter.
- **A store is downloaded as `application/octet-stream`.** Typed
  `text/plain`, Freedom on Android saved `store.od` as `store.od.txt`.
  The file is still plain text: a computer opens it as before, and on
  Android a text editor opens it through "Open with". Found by Peter.
- **The page shows what you put into your own store even while a pack is
  open.** It looked the new name up in the pack being browsed, said it was
  not in the store, and left the store menu saying "your own store".
  Found by Peter in Brave.
- **`LazyOntoDAG`: a node whose read failed is read again.** `_expand`
  marked a node expanded before reading its record, so after a failed
  read (an unreachable blob) the next query took the edgeless stub for a
  node with nothing below it. The record is now read first.
- **The browser pages work on iPhones** (BROWSER.md §15). On iOS Pyodide
  calls function pointers through a JavaScript trampoline, and JSPI cannot
  suspend Python across it ("JavaScript frames found between
  WebAssembly.Suspending and WebAssembly.promising"). There the pages now
  read by retrying (`ontodag.browser.RETRY`, `NeedBlobs`, `RetryingPage`,
  the page's `pycall.js`): Python reads only blobs already fetched, a call
  that needs more names them, and the page fetches them and runs the call
  again on a fresh reader, with the same network round trips. The page
  chooses the mode from Pyodide's own trampoline choice, never by trying a
  suspension (a failed one is fatal). `check.py --iphone` runs the page as
  an iPhone does.

### Added

- **`odag folder` and `odag file`** (BROWSER.md §17, on `ontodag.folders`).
  - **`folder DIR`** looks at a folder, read only: how many files by kind,
    filed and not yet filed, and each new version of a document filed,
    which it files and says. `--unfiled` lists the files not filed yet,
    `--find TERM...` joins the folder's kinds to your store
    (`holiday image-file`), and `--hash-over SIZE` leaves large files
    unread. The folder's hashes are kept in odag's home.
  - **`file PATH... --under CATEGORY...`** files single files or a
    folder's into your store. A new content named as a document you have
    waits for `--version-of DOC` or `--separate`.
  - **Answers on a screen** fold a document's versions into its line,
    `reading-list.md (2 versions)`; a pipe or `--raw` gets every name
    (question 46).
- **`ontodag.folders`: your files, organised where they are** (BROWSER.md
  §17, questions 40 to 45; the Python core, with `odag` commands and the
  page to follow). A folder is read, never written. Each file's content is
  hashed (a `HashCache` spares re-reading what did not change) and tagged
  by its kind in a layer that is never stored. Filing a file, from a
  folder or on its own, makes a document named by the file, with each
  content it has had below it as `sha256:<hex>` under its modification
  time. Copies are one version, an edit is recognised by name, and an edit
  together with a rename is left to the person.
- **The page is an organiser for your own store** (BROWSER.md §17,
  Peter's direction of 2026-10-13).
  - **Layout:** it opens on your store, with the packs behind a
    Vocabularies menu, shown beside your store in any combination. Answers
    read your store and the vocabularies shown together; writes go to your
    store alone (`ontodag.browser.Organiser`).
  - **Taking a vocabulary's names:** one enters your store as a name only
    (question 39). Core is shown beside your store from the start (turned
    off, it stays off in that browser); any other vocabulary is shown as
    soon as your store uses its names.
  - **Suggestions:** Add, Put and Find suggest names as you type
    (`ontodag.suggest`): yours first, then the vocabularies', each with
    where it sits, and core's categories also by their other words from
    WordNet (`ontodag.core_words`, generated in ontodag-core). "photo"
    finds `photograph`. The words are a finding aid, never names.
  - **Contact details** go under `about(person)` and a class (question
    44), the prelude coming with the first typed value.
  - **Browsing on Swarm:** a published store can still be browsed, read
    only.
  - **`packs.json`:** the page ships every pack's canonical text beside
    itself (340 KB), since loading text is ten times quicker than building
    a pack in the page.
  - **`NOTICE`:** it carries WordNet's licence, which the core pack
    already needed.
- **The page helps you save where you want** (`demo/freedom/savehelp.js`,
  BROWSER.md §14.1). Where a browser lets the page save only by
  downloading (Brave, Freedom, Firefox, Safari), the first download of a
  visit opens a dialog naming the setting that turns each download into a
  save dialog. It copies the setting's address to paste into a new tab,
  since a page can neither change a browser's settings nor open its
  settings pages. In Brave it also offers the flag that turns on File
  System Access, which applies to every site, and shows its steps only
  after you say yes. A link beside Save opens the dialog again.
- **The browser page publishes your own store** (BROWSER.md §16), as
  `odag -f swarm:NAME` does: a random key in a file you keep owns the
  store's feed (`0x` and 64 hex digits, the value `odag` takes as
  `bee_signer`), and the node that served the page pays from the batch
  you choose. In Python, `LocalStore.publish` commits the store onto the
  root it descends from, or folds the feed in first when it moved on, as
  `odag`'s save folds a moved head. `LocalStore.fetch` brings a published
  store in. `StagedBlobs` hands what a commit writes to the page, which
  addresses it itself, so writing needs no bridge. `needing` keeps a store
  unchanged until a retry-mode call has every blob it reads. In the page,
  `publish.js` uploads the blobs plain, checks each is retrievable, then
  writes the feed update, which is signed in the page byte for byte as
  swarmfs signs it.
- **`LazyOntoDAG(..., prefetch=True)`**: with a record store that reads
  many records at once (`get_many`, recordstore 0.23), a walk goes
  breadth-first and reads each level's records in one batch: one round
  trip per level of the graph instead of one per node (a 258-node cone,
  266 round trips down to 9). The answers are the same; without
  `prefetch` nothing changes (BROWSER.md §4b).
- **A read-only page for Freedom Browser** (`demo/freedom/`, BROWSER.md
  §8, §10): Pyodide runs ontodag and recordstore, and the page reads a
  published pack from Swarm through Freedom's `window.swarm`, or a node or
  gateway over HTTP. Chunk trees are joined and every chunk is checked
  against its address in the page (`swarm.js`). Python's synchronous
  store calls wait on the page's Swarm reads through JSPI
  (`pyodide.ffi.run_sync`). Everything loads from one Swarm upload
  (`build.py --publish`). `check.py` runs it in Chromium against a real
  node and compares every answer with Python reading the same root;
  `freedom_check.cjs` runs it in real Freedom Browser (connected, a
  category with 35 children in 1.0 s; a second visit reads nothing, its
  chunks kept in IndexedDB).
- **Your own store in the page, in a local file** (`ontodag.browser.LocalStore`,
  BROWSER.md §14): New or Open file, Put, Remove, the prelude, browsing and
  `get`, and Save, as an `.od` file in the format `odag` reads; nothing goes
  to Swarm. Save writes back to the file where the browser allows it
  (File System Access, Chrome), and downloads it where it does not
  (Freedom refuses the access, Brave has no pickers). `check.py` drives it
  through the page's buttons.
- **The page's scripts are named by content hash** (`build.py`'s
  `fingerprint`), so a name's gateway that caches scripts but not the page
  never serves a new page with old scripts.
- **Published cone summaries for the page** (`demo/freedom/publish_index.py`,
  `open_published(..., index_root=)`): core's index is on Swarm, and the page
  opens it beside the pack. `get physical-object` (2,509 found) then reads
  no records instead of 2,443, and the session's chunk reads drop from
  6,753 to 414. The index is a cache: one for another root, or one the page
  cannot fetch, is ignored and the cone is walked.
- **The page reads erasure-coded trees**, which Bee 2.8 writes by default
  for `/bytes` without a level (`swarm.js`, the data references of each
  coded chunk, after bee's own tables), checked against trees the node
  coded at every level.
- **`ontodag.browser`**: `open_published(root, js_store)` (a lazy reader
  over the page's blob store), `PageReader` (the page's questions,
  answered as JSON), `JsBytesStore.get_many`, and `BlobUnreachable`: a
  blob the page could not fetch, or one whose chunks do not match their
  addresses, is an `OSError`, never a `KeyError`. So a reader fails loudly
  instead of taking a category for absent.

## [0.32.0] — 2026-10-11

Places, signed values and relative times, the three spellings loopmarket's
launch waited on (questions 29–33, decided by Peter 2026-10-11): `geo` is
a rectangle head with exact bounds and a square around a point,
`geo(48.8584,2.2945+-500m)`, which retires geohash cells (registry 5.0, a
major: `python3 -m ontodag.migrate STORE` moves a store); a head declared
a position takes negative values (`altitude(-430m)`); and `today`, `now`
and `+7d` are read in `time(...)` where a person or an agent types,
never by the core or a replay. Contract 0.7, prelude 5, surface 0.2.
Removing `old_cell_spellings()` and the geohash helpers makes this a
minor, so ontodag-fs's ceiling rises with it.

### Relative times where someone types (question 31); surface 0.2

- `now`, `today`, `tomorrow` and offsets from now in duration units
  (`+7d`, `-90min`, `+1wk`) are taken inside `time(...)` and its roles by
  the `odag` command, the agent tool and the web console, and by
  `ontodag.surface.elaborate(term, dag, now=...)`, and turned into absolute
  UTC at once: `today` is the UTC day, an instant closing a range is the
  second before it, `..` stays an open end. `odag` says on stderr what it
  stored; the agent tool's canonical echo carries the dates.
- The clock is the machine's; the new `now` setting (`--now`,
  `ONTODAG_NOW`, `odag set now`) fixes it, and is checked when set.
- The core and every replay never read a relative time: `put` from Python,
  merges, loads and ingest refuse one, naming where it is read.
- `surface.absolute`, `surface.relative_calendar` and `surface.has_relative`
  are the pieces; `SURFACE_VERSION` is 0.2.

### Contract 0.7, registry 5.0, prelude 5

- **`geo` is a rectangle head** (questions 29, 30 and 33, decided by Peter
  2026-10-11; DIMENSIONS.md §22, CONTRACT.md amendment 0.7). A value is a
  latitude range and a longitude range in degrees with exact decimal
  bounds, `geo(48.85..48.87,2.28..2.30)`, in a new kind,
  `rectangle-dimension`. A position, `geo(48.8584,2.2945)`, is the
  rectangle its written precision covers; `geo(48.8584,2.2945±500m)` (`+-`
  in ASCII, any length unit) is the square 500 m either way, turned into
  bounds once by a fixed Decimal rule and rounded outwards to millionths of
  a degree. A rectangle may cross the 180th meridian (`170..-170`); one
  spanning half the circle of longitude or more without spanning it all
  is refused when written and may be queried. Another body is another head
  of the kind. A named place stays an ordinary category (`in(paris)`).
- **Geohash cells are gone**, so this is a registry **major**: every
  stored geo name changes. **Migrate step (G8):** `python3 -m
  ontodag.migrate STORE.od` (or `migrate_record_store`) turns each cell
  into its exact rectangle, in `geo(...)` values and in role terms, nested
  (`from(geo(u2e4))`) or bare (`from(u2e4)`, as before 4.4), and declares
  `geo` under the new kind; `odag status` says when a store needs it, and
  until then a store reads geo as the prefix head it declares. loopmarket's
  placed offers get new ids through the same replay. The prefix kind stays,
  for codes that nest by prefix; no prelude head uses it.
- **In a role of `geo` a bare word names a place** and nothing else (the
  bare-cell reading of registry 4.4 and `old_cell_spellings()` are gone):
  a write or a query naming no filed place is refused, and a stored term
  naming none, which only a replay leaves, reads as an opaque name.
- A rectangle head's values are found through an index of the smallest cell
  of a fixed grid that holds each (never a name), so a query checks about
  as many values as it finds; roles of a rectangle head use it too.
- `odag` renders a rectangle whose axes are written precisions as the
  position (`geo(48.8584,2.2945)`), which elaborates back to it.
- G7's two records are taken again under the new major; the golden roots of
  the prelude, the packs (sha256 and Swarm) and their union are re-pinned.

### Registry 4.5

- **A position on an axis can be negative** (question 32, decided by
  Peter 2026-10-11; DIMENSIONS.md §22). A linear head filed under the new
  marker `signed-dimension` (`altitude ⊑ signed-dimension`, made on first
  use like a family node) takes negative values: `altitude(-430m)`,
  `altitude(-11km..-10km)`. Any other head is a magnitude and refuses a new
  negative value, typed or written, with the declaration named; a merge, a
  sync or a load never refuses one, and what a name means never depends on
  the marker (a negative value parses everywhere). An open lower end is
  still 0, so `..-120m` is refused as an empty range. Counts and sizes
  refuse negatives themselves, and a kelvin value below zero is refused in
  any spelling. No stored name changes, so there is no migrate step; a
  reader before 4.5 refuses the new names. `odag put` makes the marker as
  it makes a family node.

### Fixed

- A query or a value with an open end of time (`time(..2027)`,
  `time(2026-10-01..)`) raised `TypeError` once the store held a time
  value, since 0.30.0: the interval index stood in for an open end with a
  float infinity, which does not compare with a timestamp. It now uses a
  bound below or above every other.

## [0.31.0] — 2026-10-10

### Contract 0.6, registry 4.4

- **A merge files an item at the meet of its values, as `put` does**
  (review question 12, decided with Peter, 2026-10-10; CONTRACT.md
  amendment 0.6, DIMENSIONS.md §9). `put` files an item given
  `mass(..5kg)` and `mass(2kg..)` under `mass(2kg..5kg)`; a merge of
  Alice's store holding the first with Bob's holding the second stored the
  crate under both, so one piece of knowledge had two roots (a G1 break
  since 0.26.2). A merge, a sync (eager and sparse) and loading a file
  whose canonical mark does not vouch for it now fold the same way. A
  merge never refuses, so values that cannot all hold (`mass(..5kg)` and
  `mass(6kg..)`) stay as they came: G5 states that exception, and
  `contradictions()` and `odag status` list such items. **Migrate step
  (G8):** a native file written before 4.4 folds as it loads (its mark
  names 4.3); a record store (`rs:`, `swarm:`) folds when replayed by
  `ontodag.migrate`. `CONTRACT_VERSION` is `"0.6"`, `REGISTRY_VERSION`
  `"4.4"`.
- **In a role of geo a bare word is a place, and a cell is written by its
  own name, `from(geo(u2e4x))`** (review question 14, decided with Peter,
  2026-10-10; CONTRACT.md G9 case 2, DIMENSIONS.md §14). A role read any
  word it could not find as a cell, so one writer's `put parcel
  from(sydney)` filed the parcel in a block of southern Turkey (`sydney`
  is spelled with geohash letters, as are 14 of 481 time-zone city names),
  `from(nyc)` in the Southern Ocean, and a mistyped `from(ljubljna)`
  somewhere other than Rome, with no word. A write naming a word
  that is no filed place is now refused with a teaching error (file the
  place under its cell, or write the cell), and so is a `geo(...)` cell
  outside the geohash alphabet (`geo(london)`), on every surface:
  `put`, `move`, `ingest` (once its stream is in), the web API and the
  agent surface (at `propose_put`). A cell term stores nothing else and
  orders as the bare value did. No answer is lost (G7): a term stored
  before 4.4 (`from(u2e4x)`) reads as the cell while no place has that
  name, and a query may still ask by a bare word; `old_cell_spellings()`
  and `odag status` list stored ones; a write or a merge that brings the
  new spelling of a cell the store holds the old way re-files the old
  term under it, so one cell keeps one name. A time role keeps bare
  values (`when(2026-08-15)`). **Migrate step (G8):** `ontodag.migrate`
  respells every stored cell whose word is a geohash; one that is not
  (`from(london)`) has no cell to name and reads as before. Consumers
  writing role cells (loopmarket) spell them the new way, so ontodag 0.31
  and the consumer release that respells go together.

- **A value is kept only while something is filed under it** (review
  question 24, decided with Peter, 2026-10-10: A; CONTRACT.md amendment
  0.6 item 5, DIMENSIONS.md §9), or while it is filed under an ordinary
  category. Each fold kept the meet it made ("a value once named stays",
  since 0.26.2), so `1kg..6kg`, `3kg..9kg` and `2kg..5kg` filed one at a
  time left an empty `mass(3kg..6kg)` in one order and nothing in
  another, and merges in different groupings did the same: equal
  knowledge, two roots. Now a fold, a move, a removal, a merge, a sync
  and a load forget a value they leave empty, so any order and any
  grouping store one root, and `x` under `mass(..5kg)` and `mass(2kg..)`
  is the same store as `x` under `mass(2kg..5kg)`. A value put under its
  head alone (`put 'mass(3kg)' mass`) is refused as a write with no
  effect, unless something already uses it; `ingest` no longer creates a
  stream's terms ahead of their items. A value now reads as below its
  head whether or not its node exists (`is_below("mass(..5kg)", "mass")`
  was false without the node), so forgetting one takes no `is_below`
  away; such a value can leave a `get` answer it was listed in, and G2
  and G7 say so. Peter allowed this one change to take answers from
  older stores without a contract major (no store is in real use yet).
  `sharing.losses` lists a group's `shared-with(...)` term once nothing
  is shared with the group any more, since the term goes with it.
  **Migrate step (G8):** a native file written before 4.4 drops its
  unused values as it loads; `ontodag.migrate` drops them from a record
  store.

### Contract 0.5

- **G8, signalled spellings** (decided with Peter, 2026-10-09;
  CONTRACT.md §3, amendment record §8). A valid name's canonical spelling,
  and what a given set of filings stores (so its root), change only
  together with `REGISTRY_VERSION`'s minor, and the CHANGELOG entry of such
  a release names the `ontodag.migrate` step. Before, 0.30.6 and 0.30.7
  changed both within registry 4.3, so two stores holding the same
  knowledge could differ by version with nothing in any version number to
  say so. Enforced by `TestG8SignalledSpellings` over
  `tests/fixtures/g8-spellings.json` (fixed filings, spellings over every
  kind, the stored form), which 0.30.5 and 0.30.6 would have failed.
  `CONTRACT_VERSION` is `"0.5"`; G7 still governs answers, and consumers
  still compare majors for those.
- **G9, replays are order-free; single writes are checked as they come**
  (review question 3, same day). A replay — merge, sync, load, ingest —
  reaches the same store from the same filings in any order. A single
  write is checked against the store as it is, and the cases where order
  then matters are stated: what it names must exist first, a role term's
  place must already be in its dimension, and of two contradicting writes
  the later is refused. Held to by `TestG9WritesAndReplays`.

### Fixed (G9)

- **`odag ingest` was not order-free**, though documented so: it applied
  each line as a single write, so a role term and its place (`parcel`
  under `from(home)`, `home` under `geo(u09t)`) were refused in either
  order. It now reads the whole stream, creates every missing name first,
  and files every line under the leniency a merge uses, then makes the
  re-spellings that deferral leaves; six orders of a mixed stream give one
  store. A line that cannot be filed refuses the whole stream, naming the
  line, and nothing is saved. Such a refusal was also reported as "not a
  projection entry", a format error; it now says the line cannot be filed
  and why.
- **…and it kept what it promised to refuse.** The leniency it shares with
  a merge also switched off the guards against something inside itself
  (`tokyo` under `in(tokyo)`), a rule (a relation term filed under
  anything but its head), a unit pin over values and two unit families
  under one head; and a role term whose parameter names a category outside
  its dimension was accepted in one line order and refused in the other.
  The leniency is now two: order, which every replay has, and totality,
  which a merge, a sync and a load have; `ingest` takes only the first,
  and checks role parameters once its whole stream is in. Each case is
  refused in every order.
- **A refused command left its work in memory.** At the `odag` prompt, in
  batch mode, or for a program calling `dispatch`, what a refused `ingest`
  (or a `merge` stopped by a cycle) had done before the refusal was saved
  by the next command. A refused command that changed the store in memory
  now discards it (`Session.discard`), and the next command reads the
  store as it was saved.

### Changed

- **`deepcopy` copies the descendant counts instead of recounting them.**
  The source's counts are exact (I5) and the copy has the same edges; the
  recount walked every node's cone, up to the square of the store, and was
  most of a copy's time: the core pack (5,030 nodes) copied in 92 ms, now
  30 ms. loopmarket's matching index copies the catalogue every solver
  step, and its G3 measurement found the copy to be most of the 85 ms a
  small step pays for having no threshold.
- **A typed value is parsed once, however often it is compared.** A
  parameter's denotation depends on its spelling alone under the built-in
  units, so the calendar, linear, count and size parsers keep what they
  parsed (bounded caches); with graph-declared units the vocabulary
  matters too and nothing is cached. A containment check took 80 us for
  `time(...)` terms, mostly `strptime`, and 45 us for `mass(...)`; it now
  takes 11.5 and 6.8 us. And `is_below` asked a pair it has answered at
  this version answers before canonicalizing the names again, and a name
  met again is not parsed again (both memoized against the graph's
  version, outside replays, never while a guard tripped). Found by
  loopmarket: retiring its v1/v2 offers moved circulator's benchmark to
  `time(...)` and `geo(...)` terms: its matching asked `is_below` 234,743
  times for 160 offers, mostly repeats, and at 400 offers took 19.6 s
  where the old fields took 0.74 s; it now takes 5.4 s.
- **`settings.read_config(path)` and `settings.write_config(cfg, path)`**
  read and write another file in odag's `key = value` format, owner-only
  as before, so loopmarket's config beside odag's stops being a copy of
  the reader and writer (the review's item 10, the settings half: the
  machinery comes from ontodag's public layer). Without `path`, odag's
  config, as before.
- **`OntoDAG` declares what it keeps, and indexes every new node through
  one hook** (review question 11, decided with Peter, 2026-10-10). Twenty
  caches and operation flags used to appear on first use (`getattr(self,
  "_args", None)` at 48 places), so a subclass could not see what it had
  to keep current, and the sparse writer once skipped the index its new
  terms needed. They are declared in `_declare_state` now, the derived
  ones dropped together by `_drop_derived`, and the base class's
  `add_node` calls `_on_node_added`, where `OntoDAG` indexes: a subclass
  that adds nodes through the base `add_node` feeds the indexes without
  knowing they exist. No answer or root changes. A new kind must now
  retire complexity elsewhere (DIMENSIONS.md §13).
- **`from ontodag import *` brings exactly `CONTRACT_VERSION`, `DAG`, `Item`
  and `OntoDAG`** (an `__all__`, added when CI gained a linter, review
  question 9). It also brought the submodules `dag` and `dimensions`, and
  since `ontodag.open` arrived, `open`, which shadowed the builtin.
  `ontodag.open` itself is unchanged.
- **A native store loads in a fraction of the time, and a hand-edited one
  loads as what it says** (review question 4, decided with Peter,
  2026-10-09). `odag` marks every `.od` file it writes with a second line,
  `#:canonical <registry version> <sha256 of the rest>`. A file whose mark
  holds is built straight from its lines: for the 11,900 categories of
  core and every domain pack, 0.47 s where every `odag` command on such a
  store used to spend 9.1 s re-reducing it. Any other file — edited by
  hand, written before the mark, or under another registry version — is
  read as a merge of its lines would be (2.4 s on the same store): each
  name spelled as this registry spells it, a value anchored under its
  head, so a hand-written `x mass(5000g)` is `x` under `mass(5kg)`, where
  `get mass(5kg)` finds it. Before, it loaded as a second name for 5 kg
  outside `mass`'s values: `is_below` said yes and `get` missed it.
  Nothing is migrated on load: an older release's store opens as it was
  (G7) and a store a merge made opens again (G9);
  `python3 -m ontodag.migrate STORE.od` writes the current stored form. A
  release before this one reads a marked file as before (it skips `#`
  lines). The cost: two git branches that both change a store now always
  conflict on the mark (keep both sides' other lines, delete the markers
  and the mark). A file with git's conflict markers in it is refused,
  naming the line; before, they were read as categories named `<<<<<<<`
  and `HEAD`.
- **A category a term names can no longer be removed out from under it**
  (decided with Peter, 2026-10-09; DIMENSIONS.md §14). Before, `remove
  paris` left `in(paris)` and `about(paris)` behind naming nothing: the
  Louvre silently stopped being in France, and a share naming a removed
  contact came back by itself when the contact was added again. Only role
  terms were guarded. Now `remove` and `remove --cone` refuse, naming the
  terms and how much is filed under each, unless the terms go too: named
  in the same command, or all of them with **`--with-terms`**
  (`with_terms=True`, REST `with_terms=1`). Everything is checked before
  anything moves.
- **A removed term is contracted into the terms just above it**, as
  `remove` contracts any category: with `paris` a city in France,
  `in(paris)` becomes `in(city)` and `in(france)`, `about(paris)` becomes
  `about(city)` and `about(france)`, and `in(museum-district paris)`
  becomes `in(city museum-district)` and `in(france)`. The result is the
  store filed that way directly. Removing a term on its own follows the
  same rule; it used to move what was under it only to terms that
  happened to exist already, so the outcome depended on unrelated
  filings, and often on to the bare head (`about`). A **share never
  widens**: one naming a removed person or group ends, and adding them
  back brings nothing back.
- MCP's `propose_remove` refuses a named category at the proposal.
- **The settings, the store backends and the session left the CLI
  module** for `ontodag.settings` and `ontodag.stores`; `ontodag.__main__`
  is 2,362 lines instead of 3,235, and opening a store no longer imports
  the command line. The flag layer is one dict per process: under
  `python3 -m ontodag`, the CLI module ran a second time whenever the web
  app imported it, with a flag layer of its own. Test code that patched
  `ontodag.__main__._make_backend` or set `_SYNC_TIMEOUT` there now does
  so in `ontodag.stores`, where they are read.

### Removed

- **Querying by an uploaded file** (review question 6, decided with Peter,
  2026-10-09): the classic page's query "Import File" input, the routes
  `/dag/query/import` and `/dag/query/dag/image` behind it, and the two
  methods only they used, `OntoDAG.get_by_dag` and
  `prune_to_common_descendants`. They matched the file's categories by
  name, so a typed value dropped out of the query: a file naming `Japan`
  and `mass(..5kg)` answered everything filed in Japan, a 200 kg piano
  included, where `get Japan mass(..5kg)` answers the crate alone. The
  query box, `/dag/query` and its picture answer the same question
  correctly. Nothing else called them (loopmarket, ontodag-fs and
  categor.io were checked), and no test did. `intersection_dag` stays.
  Two public methods go, so this belongs in a minor release (0.31.0, with
  ontodag-fs's `<0.31.0` ceiling raised).
- **`browser_check.py` is no longer in the package.** The Playwright check
  of the web page needs a browser and a running server, and every install
  carried it as a module that could not even be imported without
  Playwright. It is `scripts/browser_check.py` now, beside the release
  smoke test, which fails if a development script ships again. That check
  failed at once: setuptools never removes from `build/lib` what the
  source tree no longer has, so a wheel built locally over an old `build/`
  still carried the moved file. The smoke test now builds from a clean
  `build/` (the publish workflow always did, from a fresh checkout).

### Added

- **`ontodag.open(spec=None, as_of=None)` and `ontodag.settings`: a program
  opens a store the way `odag` does** (review question 5, decided with
  Peter, 2026-10-09). loopmarket's `loop` and ontodag-fs's `odag-fs` did
  this through private names in `ontodag.__main__` (`_resolve_store`,
  `_normalize_spec`, `_make_backend`, `_read_config`, `_write_config`,
  `_SETTINGS`, `_OVERRIDES`, `Session`), which could change in any release
  with no version number saying so. `ontodag.open` returns a `Store`
  (`ontodag.stores`; what `odag` calls its session): `dag`, loaded on first
  use, `view()` with the overlays, `save(message=None)`, `spec`, `as_of`,
  `describe()`, `discard()`. `ontodag.settings` is the settings table and
  its one rule: `SETTINGS`, `configured(key, flag=None)`, `OVERRIDES` (the
  flag layer), `read_config`/`write_config`,
  `resolve_store`/`normalize_spec`/`overlay_specs`,
  `home_dir`/`config_path`/`default_store_path`. The private names stay in
  `ontodag.__main__` as aliases of the same objects, so released versions
  of both projects keep working.
- **`OntoDAG.parse_term(name)`, `canonical(name)` and `parents_of(name)`**,
  for what code outside the core read through private methods:
  `parse_term` gives `Term(head, kind, canonical)` for a typed value, else
  `None` (ontodag-fs resolved typed-value paths with `_parse_parametric`);
  `canonical` is the spelling a name is filed under (the MCP server called
  `_canonical_name` sixteen times); `parents_of` is a name's own
  categories, sorted, root excluded. The MCP server, the web app, the CLI,
  `surface`, `sharing` and `certificates` now use them.
- **`odag rename OLD NEW`** (`OntoDAG.rename`), for a name that was the
  mistake: what is filed under the category, its own placement and every
  term naming it follow (`in(pairs)` → `in(paris)`), and when NEW already
  exists the two become one category. Metadata and a persisted payload
  travel. Refuses terms, values, dimension heads and registry nodes.
  `--dry-run` prints the re-spellings.
- `OntoDAG.remove_many(names, with_terms=False)`, `removal_plan(...)` (pure:
  what would go and where each term's items would move),
  `cone_terms_plan(...)`, and `clear()`, which `import` uses to empty a
  store before merging what it imports.

### Fixed

- **The web app's move missed the contested set for a typed category**
  (review §3.1). `PATCH /dag/node` compared the names it was given with
  the store's, so `"to": ["time(2026)"]`, stored under its canonical
  spelling, reported nothing contested where `odag move` reported the
  item left in both states. The route now reads names as the store spells
  them, as the CLI does.
- **A query missed an item a merge filed under two values of one head**,
  though `is_below` found it (fixed by question 12's fold). After merging
  Alice's crate under `mass(..5kg)` with Bob's under `mass(2kg..)`, `get
  mass(2kg..5kg)` and even `get mass(1kg..6kg)` answered nothing, while
  `is_below("crate", "mass(2kg..5kg)")` was true.
- **A merge could make a store whose reads raise** (review question 13,
  decided with Peter, 2026-10-10). Alice files a parcel under
  `from(nyc)` in a store with no category `nyc`, so `nyc` is a geohash
  cell; Bob has a category `nyc` under `city`. A single writer is refused
  either second write, but a merge takes both, and afterwards every read
  and write that met the term raised "names a category outside the 'geo'
  dimension": `is_below(parcel, from(ny))`, `get from(ny)`, even `put box
  from(nycz2)`. A category outside a role's dimension is no parameter of
  it, so a stored term reads as the value it was written as and every
  answer Alice's store gave survives the merge (G2). A new write, and a
  term typed in a query, are still refused the clash. `name_clashes()`
  and `odag status` list such terms; `rename` ends one, and renaming or
  removing the category leaves the term alone, since it never named it.
- **A node under a term-shaped category was a dimension head or not,
  depending on history.** In `z` under `x(y)` under `mass`, the walk up
  from `z` passed through `x(y)` and found `mass`, while the walk down
  from the kinds (`_heads`) stops at any term-shaped name; and an edge to
  a term-shaped name leaves the caches alone. So `is_term("z(3kg)")` was
  False if the question had been asked before the edge from `mass` to
  `x(y)`, and True if not, and `put w z(3kg)` was refused in one history
  and filed in the other. A term-shaped name (a kind node apart) now ends
  the walk both ways (review §3.1, found by its test suggestion 1).
- **An empty relation term raised deep inside queries.** `shared-with( )`
  canonicalized to `shared-with()`, which the term reader does not read
  as a term, and every walk that met it raised a `TypeError`. A term of a
  relation or graph kind with no constraint is now refused when written,
  with the fix named.
- **The web API answered 500 to requests it could not read.** A JSON body
  that was a list or a string, a list field that was a string (read
  letter by letter), a `depth` that was no number, a console command
  that left the page's own query naming what it removed, and a refusal
  nothing caught: each is now a 400 with the reason, the console's answer
  keeping the command's output. Found by the review's hostile-input
  tests, as were the two below.
- **`odag-mcp` called a request's `params` a dict without checking.** A
  list there raised out of the handler; a tool's `arguments` that were
  not an object, or an `as_of` that was not a string, were internal
  errors. They are now a JSON-RPC error and tool errors that say what
  each field takes.
- **A broad `about` query cost time in proportion to the place hierarchy,
  not to its answer** (review question 8, decided with Peter, 2026-10-09).
  `get about(france)` lists what is filed about anything in France; to
  find it, the walk asked every `about` term it reached for the terms
  inside it, so `about(louvre)` was checked against `about(france)` and
  again against `about(paris)`. A chain of 160 nested places, a document
  about each, took 2.2 s for 319 answers (now 27 ms). A walk now leaves a
  term unasked once it holds every term of its head inside it: after the
  head itself, or after a term whose hops listed them all. And the `in`
  walk that finds a place's contents stops once it is too big to use,
  instead of finishing first: 16,000 villages nothing was about made a
  query about France take 61 ms (now 1.4 ms). `get about(p0)` on a random
  hierarchy of 12,800 places: 1.9 s → 0.24 s, same answers. The empty
  query and `get about` (the head) gain the same way: 2.3 s → 66 ms and
  1.8 s → 5 ms.
- **The query planner trusted a stored term's count as the size of its
  answer.** The count covers what reaches the term by stored edges, not
  by computed links: `about(p0)` with one document filed directly under
  it has a count of 1 and an answer of 1,968 names. So `get about(p0)
  review` walked all of `about(p0)` before looking at three reviews (1.9
  s; now 4 ms), and the same held for `in(...)` (`get in(p0) museum`, 912
  → 24 ms) and value ranges (`get mass(..5kg) fragile`, 139 → 2.3 ms). A
  term not stored at all was listed in full just to learn its size. Such
  terms are now sized by walking them only as far as they could matter,
  and checked per candidate when another term is smaller.
- **A term nested hundreds of levels deep** (review question 7, decided
  with Peter, 2026-10-09). Reading a term recursed once per level, so
  `in(in(…(a)…))` 700 levels deep ended in a RecursionError: `odag`
  printed a traceback instead of its one-line error, `odag-mcp` exited
  (no answer, and none for the requests after it), and the web app
  answered 500, after seven seconds of work at 10,000 levels. A new term
  now nests at most 32 levels (`dimensions.MAX_NESTING`), checked in one
  pass before it is read: the refusal is a one-line error everywhere and
  takes milliseconds. Real names use two levels
  (`transport(mass(..5kg))`), and a name already in a store is never read
  again, so no stored name is affected.
- **`odag-mcp` no longer exits on an unexpected error.** It survived only
  refusals and I/O errors; any other exception in a tool, or a line that
  was not a JSON object, ended the server and the agent's session with
  it. A bug in a tool now comes back as an error result naming it
  (logged as `internal_error`, with its trace), anything else as a
  JSON-RPC error, and the server keeps serving.
- **The web app's query picture answered 500 for any malformed term**
  (`/dag/query/image?cat=mass(3zz)`); it now answers 400 with the message
  `/dag/query` gives.
- **`ontodag.migrate` could not migrate a store using a pack's units**:
  its replay filed a value before the declaration of its unit whenever the
  value's name sorted first (`price(...)` before `unit-family(BTC)`), and
  stopped at "unknown unit". Nor a store a merge had made: the replay ran
  an author's guards, and stopped at "cannot sit under both". Both replays
  of a native store now take unit declarations first and each term after
  the heads its spelling depends on, and are total, as a merge is.
- **A native (`.od`) store holding a role term that names a place could
  not be opened again** (since role heads arrived in 0.25.0). After `put
  parcel 'from(my_home)'` every later command on that store failed with
  "'my_home' names a category outside the 'geo' dimension": the loader
  replays the file's lines in name order, so the term's edge landed before
  the one placing `my_home` in `geo`, and the role check refused it
  mid-load. The loader now replays as a merge does (`_lenient_roles`),
  then makes the re-spellings such a replay defers. `rs:` and `swarm:`
  stores were not affected: they hydrate verbatim.

### Tests

- **Written before the review's decided changes, to guard them**
  (question 23): G7's second record (`tests/fixtures/make_g7b.py`), taken
  under contract 0.5 / registry 4.3 with graph-kind and relation
  compounds, role terms naming cells and places, and an item a merge left
  under two overlapping values; what `migrate` writes for one legacy
  store, byte for byte (`make_migrate.py`); the lazy reader's and the
  sparse writer's caches dropped at random points, and certificates
  proved from random worlds, against the eager store
  (`test_crosskind.py`); whole-store reading, committing and hydrating,
  flat per record from 1,000 to 10,000 records (`test_scale.py`); seeded
  hostile input to native files, `odag-mcp` and the web API
  (`test_hostile.py`); and `odag web` started as a process and asked over
  HTTP. `ONTODAG_SLOW_TESTS=1` runs five times as many worlds and cases,
  and 5,000 against 50,000 records.

## [0.30.8] — 2026-10-09

Found and fixed during the 2026-10-09 review (docs/plans/REVIEW_2026-10.md).

### Dependencies

- **`recordstore>=0.22.2`** (base, `store` and `swarm`): 0.22.1 committed a
  store of more than about 11,000 records in quadratic time (over ten
  minutes for the 11,900 categories of core plus the ten domain packs;
  0.22.2 takes 1.1 s).

### Fixed

- **Removing a category an `about` compound names broke the store** (a
  released bug, since the enclosing kind arrived): after `put x
  about(c1 c4)` and `remove c4` (or `remove --cone`), any write that moved
  `c1` and any query walking `about(...)` raised, because the `in(c1 c4)`
  the enclosing rule derives no longer parsed. The sparse writer, which
  never loaded the term, accepted the same writes. A derived `in(...)`
  naming a removed category now has nothing inside it. The term itself
  stays, naming a category that no longer exists, as it already did for
  `in`, `shared-with` and the graph kind; whether removal should refuse,
  cascade or leave it is an open question (review §8).
- **The sparse writer committed a different root from the eager one** once
  an earlier put had built its argument index: the terms it created later
  (and stubs it registered later) were never indexed, so re-reduction and
  re-spelling missed them. One seam, `_index_name`, now indexes every name
  however it becomes known.
- **`ontodag.migrate` dropped what nodes carry**: native `#:meta` lines and
  a record's `meta` and `payload`. Both now travel with the replay.
- **A sparse writer's first put fetched every value of every declared
  head** (37 records with no values, 1,237 with 1,200): the walk that finds
  the heads resolved each child before skipping values by name.
- **`Item("a") == None` raised AttributeError** (and so did `"a" in
  {Item("a")}`); an Item is now simply unequal to things without a name.
- `merge_delta(other_root, bytes_store=...)` with an empty store silently
  used its own (an empty `MemoryBytesStore` is falsy).
- `native.loads` raises `ValueError` naming the line for every malformed
  line, as documented: a `#:meta` line whose JSON was not an object
  escaped as `TypeError`, and an unbalanced quote named no line.

### Changed

- Filing an edge no longer walks the child's cone a second time: the
  plain-DAG cycle check is skipped when `OntoDAG.add_edge` has already asked
  the question upward (149 → 125 ms filing a 20,000-item category).
- `prune_to_common_descendants` logs instead of printing, and drops an
  unused variable; `odag history`'s loop variable no longer shadows
  `importlib.metadata.version` (both found by pyflakes).

### Tests

- `tests/test_crosskind.py`: every kind at once (values, a role, graph-kind
  compounds, the three relations with compounds, a narrower relation): one
  root in every order and merge, a lazy reader answering like the eager
  store, the sparse writer committing the eager writer's root, dropping
  every derived cache at random points changing no answer, and writes
  mixed with removals and moves agreeing across the eager store, the eager
  store with dropped caches and the sparse writer (the test that found the
  `about` bug above).
- `odag`'s batch mode (commands on stdin) is tested for the first time;
  re-spelling is tested in the direction a peer brings the fact;
  migration keeps metadata and payloads; a sparse writer's fetch budget
  with declared dimensions.
- `experiments/review_2026_10_perf.py` re-runs the review's performance
  probes (start-up, the eleven-pack union, persistence, filing, relation
  and graph-kind terms).

## [0.30.7] — 2026-10-09

### Fixed

- **A relation term with several constraints keeps its current spelling**
  (`in`, `about`, `shared-with`; DIMENSIONS.md §16). Such a term means ONE
  thing meeting all its constraints (`shared-with(manager sales-employee)`
  is for the people who are both), so unlike the graph kind's it is stored
  whole. But a plan shared with `shared-with(employee sales-employee)`
  before the org chart said sales employees are employees kept that name:
  a second name for `shared-with(sales-employee)`'s audience, and a
  different root from a store that knew the chart first, where the same
  spelling was refused. Now, when a fact makes one of a stored term's
  constraints redundant, what is filed under it moves to its current
  spelling and the old name is dropped; merges and syncs do the same for
  the compounds either side brought. Both stores, and their merge either
  way round, share one root. A term naming a re-filed one follows it
  (Peter's option 1, over keeping relation compounds out of stored form,
  which would lose "the people who are both").
- **A claim about a compound graph-kind term is recorded per part** (the
  agent surface's `put`, whose echo now lists the parts). 0.30.6 stored
  such a term as its parts but recorded the claim under the compound's
  spelling, which changes once the graph relates its constraints, so a
  review stopped finding it. `review`, `endorse` and `retract` on a
  compound name its parts.

### Changed

- **A redundant constraint in a relation term is dropped, not refused**,
  as for the graph kind since 0.30.6.
- The price of keeping the spelling current: a stored relation term's
  name can change, though only from a redundant spelling to its current
  one, never to another class. Whatever refers to the node by name sees it
  move (an ontodag-fs directory; the node's key in a key plan, replaced on
  the next publish), and a provenance claim recorded under the old spelling
  is not found under the new one. The old spelling still answers queries.
- The guide said the prelude did not declare `in`, `about` and
  `shared-with`; prelude v4 (0.30.0) does.

## [0.30.6] — 2026-10-08

### Fixed

- **The graph kind's stored form no longer depends on the order facts
  arrive in** (DIMENSIONS.md §15). A removal job tagged "piano" and
  "heavy item" was folded into one stored term, `transport(heavy-item
  piano)`, in a store that learned "pianos are heavy" after the job was
  posted, and filed under `transport(piano)` in one that knew it first:
  the same knowledge under two roots, a third root for their merge, and
  two names for one class in the first store (rule I1). A term with
  several constraints is now never stored. It is filed as one term per
  constraint, every named part materialized, and reduction keeps the
  finer ones, then or when a later fact relates them: both stores and
  their merge now share one root. A graph-kind term nested as a
  constraint splits too. Queries answer a compound as the conjunction of
  its parts, so every compound query answers as before (Peter's choice,
  over renaming stored compounds as the graph grows).
- **Graph-kind terms are re-reduced when a constraint moves.** A job under
  the type `piano-move ⊑ transport(piano)` and tagged
  `transport(heavy-item)` kept the redundant tag if pianos were found
  heavy afterwards.
- **`get` on a fully loaded store missed things filed under graph-kind
  terms in two shapes** (since 0.30.0's hop index; a lazy reader, which
  scans, and `is_below` always answered right). A value named only inside
  a term is not a node, so `get transport(mass(..8kg))` answered nothing
  for what was filed under `transport(mass(..5kg))`; values named as
  constraints now have an index per head. And a graph-kind term nesting
  a graph-ordered term was reached by no hop; such heads now scan.
- **A compound query walks its narrow part and probes the broad one.**
  Answered as its parts, `get transport(c0 mass(..30kg))` would otherwise
  find every term inside `mass(..30kg)` (ranges nest, each inside the
  next) to intersect with a few answers; and the planner's check for one
  query term above another climbed the same chain. Measured on offers
  filed under such terms (one category, one mass range each): 1.8, 11 and
  37 ms at 400, 1,600 and 6,400 offers (0.30.5: 0.9, 62 and 554 ms, and it
  missed answers in the shapes above); filing stays flat, about 1.2 ms per
  put (0.30.5: 0.8 ms; an item now has one edge per constraint).

### Changed

- **A redundant constraint in a graph-kind term is dropped, not
  refused**: `transport(bicycle small-item)` is spelled
  `transport(bicycle)` once bicycles are small items. Refusing made a
  write's acceptance depend on whether the graph already related the
  constraints. The relation kinds (`in`, `about`, `shared-with`) still
  refuse it, since their compounds are stored as written.
- Stores written before keep their compound nodes: they load verbatim
  and answer the same questions, and `ontodag.migrate` replays them into
  parts. No shipped pack uses the graph kind, so no golden root moved.

## [0.30.5] — 2026-10-08

### Changed

- **The `swarm` extra needs recordstore 0.22.1**, whose `diff()` loads
  ahead level by level instead of one trie node per round trip (a 200-key
  diff of a 5,000-record store: 1,731 rounds -> 9; a published pack's
  v12 -> v13 diff read cold from Bee: 33.0 s -> 3.9 s). Saving onto a
  head another writer moved folds it in through that diff
  (`merge_delta`), so the fold reads a peer's changes in a few rounds.
  swarmfs stays at 0.13 or later: nothing here uses 0.14's additions.

## [0.30.4] — 2026-10-08

### Changed

- **Nothing in the Swarm path uses swarm-bee any more.** Provenance
  records sign through `swarmfs.signer` (libsecp256k1 through coincurve;
  it was the `swarm-bee` package), and recordstore 0.22's feed pointer
  does the same. The signature and address strings are byte-identical, so
  records signed before verify unchanged (a frozen swarm-bee-signed record
  is in the tests), and `verify_record` needs no compiled dependency
  (recovery falls back to pure Python, which handles no secret).
  swarm-bee's last release was 2026-05-20.
- **The `swarm` extra needs recordstore 0.22 and swarmfs[feeds] 0.13**, and
  no longer pulls `requests`, swarm-bee, eth-keys or pydantic. `odag swarm`
  checks for swarmfs and coincurve.

## [0.30.3] — 2026-10-08

### Changed

- **A fresh `swarm:` replica reads the published store through its own
  local store**, in swarmfs 0.12's read-through mode, instead of through
  recordstore's `BeeBytesStore`. One HTTP client, the one that already
  pushes, confirms and heals, now also bootstraps: 32 blobs at a time, each
  hash-verified, none kept except through the replay that makes them this
  replica's own. Canonical addressing still verifies the clone (the replay
  must commit to the published root). An older swarmfs is named with the
  pip command rather than worked around. Live-checked: a store rebuilt from
  an empty home through its signed feed on a Bee 2.8.2 node.
- **The `swarm` extra needs recordstore 0.21.1 and swarmfs 0.12.0.**
  swarmfs is named directly because ontodag now uses one of its features
  itself. The two releases bring: blobs the network lost after accepting
  them are uploaded again (Bee can count a chunk delivered when it was not:
  36,589 of 372,313 pushes on 2026-10-07); confirmation checks run 32 at a
  time instead of one at a time (each takes ~1.2 s on a light node, which is
  why a large publish never met the 60 s sync wait); uploads and network
  reads run 32 at a time. Every one of those numbers was measured, not
  guessed (swarmfs `scripts/concurrency_sweep.py`).
- The User Guide and the missing-dependency message say what each Swarm
  dependency is for: ontodag itself no longer uses `requests`.

## [0.30.2] — 2026-10-07

### Changed

- **Core v13: a group is not an agent** (Peter's ruling, docs/CORE.md).
  Since its first consensus build core had `group ⊑ agent`: WordNet's
  general `group` had been aligned to SUMO's `Group`, a group of agents,
  so 187 concepts (`species`, `sequence`, `matrix`, `row` …) counted as
  agents, and v11's `gene ⊑ sequence` made a gene one. `group` is now the
  eleventh top branch; `organization`, `legislature`, `executive`, `jury`
  and `movement` keep `agent` in their own right; `democracy`, `monarchy`
  and `republic` move under `system`, `engagement` under `meeting`; `gene`
  is also a `natural-object`. A retraction does not propagate by merge, so
  this is a new core version, and every golden root moves.
- **Vaccine** (core v13, medicine pack v7). It was missing everywhere:
  `vaccine ⊑ medication` (core's medication treats *or prevents*) and
  `vaccination ⊑ medical-care` enter core; the medicine pack's four
  vaccines gain the hinge, beside `live-attenuated-vaccine`,
  `inactivated-vaccine`, `subunit-vaccine`, `mrna-vaccine` and `toxoid`.

## [0.30.1] — 2026-10-07

### Added

- **Contract 0.4: G7, monotone versions** (docs/CONTRACT.md §3, amendment
  0.4). Within one major contract version and one major registry version,
  a newer ontodag never takes away an answer about a fixed store: true
  `is_below` answers stay true, `get` answers only grow. A change that
  would remove one is a major bump (1.0 for the contract). This is what
  lets a consumer compare majors only, as loopmarket does. Held to by
  `TestG7MonotoneVersions`: a fixed store over every kind
  (`tests/fixtures/g7.od`, generated by `tests/fixtures/make_g7.py`) with
  the 215 `is_below` and 14 `get` answers it gave under contract 0.3 and
  registry 4.3, which must stay answers.

### Fixed

- **A store loaded from a file could miss values in `get`** (since 0.30.0,
  found by G7's fixture on its first run). The per-head value index that
  makes filing and queries output-sensitive was kept up to date when a
  value node was created, not when its anchor edge arrived; a load creates
  every node before filing any, so an index built mid-load lacked values.
  In a native store with a role head under a prefix dimension (`from`
  under `geo`, as loopmarket files), `get geo(u2e)` answered nothing after
  a load while `is_below` still answered true. The index now follows the
  head's star edges. Pinned by `TestALoadedStoreAnswersAsItDidLive`
  (`tests/test_hops.py`), which compares the loaded fixture with the scan.

## [0.30.0] — 2026-10-07

### Removed

- **`ontodag.act`'s key graph: `KeyGraph`, `Resolver`, `align`,
  `audience_key`, `node_id`, `AccessDenied`** (breaking; act-categories
  Phase 1, 0.19–0.29). `ontodag.keyplan` (below) derives the same tokens
  from the store, so there is one way to say who may read what: where
  you file things. This also retires `KeyGraph.revoke`'s known gap (it
  never rotated document leaves, so a child filed under one after a
  revocation was derivable by the revoked reader: 417 of 5,866 random
  edits in the spike). `ontodag.act` keeps the primitives: Bee-ACT grantee
  entries (`act_keys`, `stream_transform`), format-2 tokens (`wrap`,
  `unwrap`, `key_check`), the curve (`public_key`, `shared_x`, with the
  pure-Python fallback) and `store_key_for`. User Guide §9.3.

### Added

- **Family pins: a head states its unit family in its kind**
  (DIMENSIONS.md §21; ROLES.md §8 item 21). `mass ⊑
  linear-dimension(mass)` pins `mass` to the mass family: values and query
  terms of another family are refused, and `get 'linear-dimension(mass)'`
  lists the heads that hold mass. Filing under a family node creates it
  under its kind. A head with no pin keeps the first-value rule.

- **`ontodag.keyplan`: what a store shares, enforced by keys**
  (experimental; docs/plans/SHARING_ON_SWARM.md §4, Phase 1). It needs
  the `act` extra.
  - `Publisher(store, author_key).publish(dag, principals, content=)`
    keeps a record store equal to the store's *key plan*, following the
    sharing model (`shared-with(person)`, above):
    - a Bee-ACT-shaped grantee entry per principal, opening the key of
      its audience term `shared-with(principal)`;
    - a token per edge of the combined order below the audience terms
      (`plan()`; the computed hops between audience terms, such as
      `shared-with(employee)` below `shared-with(alice)`, and between
      typed values included);
    - a sealed record per shared node, holding its name and a data key
      for its content.
  - `Reader(store, key, author_public_key).receive()` walks it with one
    personal key and returns exactly the reader's reach, with exactly the
    edges inside it.
  - Node ids are keyed with an author secret, so a guessed name can't be
    tested against the published shape.
  - Every node has a rotating derivation key and per-version data keys,
    so a rotation never re-encrypts content.
  - Removal rotates lazily. A node someone lost gets a new key only
    before something new is wrapped under it (a new token or a changed
    record), then upward to a fixpoint. `eager=True` rotates everything
    stale at once.
  - Checked by tests/test_keyplan.py, including a random-store property
    test with membership moves and re-filed names: a reader that kept
    every key it ever held opens only record versions it was once
    entitled to. Deliberate mutations (no fixpoint; record changes
    ignored; a re-filed name keeping its key; no rollback) each fail it.
    An attacker XOR-ing one edge's tokens across two roots learns nothing.
  - A share brings only what is below it, plus its content: records name
    no parents, typed values included, and how a reader orders what it
    receives is its own business.
  - A name that leaves the store loses its key, so filed again it gets a
    fresh one instead of the key a revoked reader kept.
  - `publish` is all or nothing: a failed commit restores the private
    state, so it never records a rotation or revocation the store did not
    get. Publish again before changing anything else.
  - Over a `RecordStore`, `Reader` reads each level of the walk with
    `workers` threads (16 by default, one under Pyodide, which has no
    threads), each on its own snapshot of the committed root over one
    shared blob cache.
  - Layout: a node's record is at `kp/n/<id>`, and its tokens are filed
    under it at `kp/n/<id>/t/<child>`. One prefix read returns both, and a
    cold read of 130 names needs 242 fetch calls, down from 369.
    `record_key`, `token_record_key` and `tokens(store)` name the places.
  - `Reader.receive(public=True)` adds what the author shares with
    `everyone` (filed under `shared-with(everyone)`).
  - `ontodag.act` falls back to a pure-Python secp256k1 where coincurve
    can't install, so the key plan runs under Pyodide
    (`demo/pyodide/keyplan.mjs`). The fallback isn't constant-time:
    coincurve is preferred wherever it installs.
  - `experiments/keyplan_spike.py` compares four rotation rules on the
    same random edits. It shows that the retired `KeyGraph.revoke`'s rule
    (rotate only nodes with outgoing tokens) exposes new keys once such a
    node gains a child. It runs against 0.29, where `KeyGraph` exists.

- **The transitive kind** (`transitive-dimension`, registry 4.3;
  DIMENSIONS.md §16; step 3.2 of docs/plans/ROLES.md §9). A head declared
  under it names a relation that chains. `in` is the first; a store
  declares it with `odag put transitive-dimension dimension` and
  `odag put in transitive-dimension`.
  - `tokyo ⊑ in(japan)` puts whatever is `in(tokyo)` inside `in(japan)`,
    so `get city in(japan)` lists Japan's cities.
  - `in(in(louvre))` is the smaller class: things in some part of the
    Louvre, which leaves out something filed in the Louvre directly.
  - `in` is for places and parts. Membership goes under kinds
    (`alice ⊑ sales-employee ⊑ employee`), because membership chained
    with location would put each member wherever the department is.
  - Parameters are graph constraints, as for the graph kind.
  - Strict: `put`, `reclassify` and `add_edge` refuse anything that would
    put a thing inside itself (`japan ⊑ in(japan)`, or round a chain),
    and refuse before creating anything.
  - Several terms of one head on one item stay separate (Zermatt can be
    `in(switzerland)` and `in(alps)`), and `meet` names an intersection only
    when one term contains the other.
  - A merge that unions contradictory facts (x in y in one store, y in x
    in the other) stays total and keeps both as data: reduction no
    longer prunes on a cycle, which had orphaned a node.
  - Containment is walked iteratively, so a chain of 3,000 places
    answers in 0.15 s; the first version recursed once per level and ran
    out of stack at about 200.
  - Tested against an independent oracle on random worlds
    (`tests/test_transitive.py`).
- **The enclosing kind** (`enclosing-dimension`, registry 4.3;
  DIMENSIONS.md §17; step 3.3). A head declared under it, such as
  `about`, `from` or `to`, follows containment without chaining: once
  Tokyo is in Japan, `about(tokyo)` is inside `about(japan)`, so a photo
  about Tokyo is about Japan. It follows the transitive head `in` when a
  store declares it, and only that one. Like the transitive kind,
  several terms of one head on one item stay separate (a photo about
  Mars and about Earth keeps both).
- **The reversed kind** (`reversed-dimension`, registry 4.3;
  DIMENSIONS.md §18; step 3.4). A head declared under it, such as `shared-with`,
  orders its terms against the graph: what is shared with a group is shared with each
  member, so once Alice is a sales employee,
  `shared-with(sales-employee) ⊑ shared-with(alice)`, and whatever Alice may see is the
  one cone `get shared-with(alice)`. It follows kinds only, never `in`, so a
  location fact never grants access. A parameter may be a conjunction
  (`shared-with(manager sales-employee)` is for the people who are both). Several
  audiences on one item stay separate.
- **Narrower relations** (contract 0.3; DIMENSIONS.md §20; step 3.5). A
  head of a relation kind filed under another head of the same kind
  names a narrower relation: with `departure` under `from`, every
  `departure(x)` is a `from(x)`, so `get from(lhr)` finds what departs
  from Heathrow, and `editor` under `shared-with` gives whatever is
  `editor(employee)` to every employee. A broader term is never inside a
  narrower one. A late declaration re-reduces what it moves and is
  refused when it would put something inside itself. Value roles and the
  graph kind keep their meaning. `CONTRACT_VERSION` is `"0.3"`
  (CONTRACT.md §5.1, amendment record §8); the conformance suite gained
  `TestNarrowerRelations`.
- **USER_GUIDE §4.9, "In, about, for"**: filing by the one meaning, with
  executed examples of the three relation kinds and the two refusals.
- **HOW_IT_WORKS.md §1, "What an arrow means"**: every name is a class
  of items, and an arrow is inclusion; kinds, qualities and entities;
  relations to entities as terms (step 3.1 of ROLES.md §9).

### Changed

- **Prelude v4** (breaking; ROLES.md §8 items 15, 17, 21). The prelude's
  mass head is **`mass`**, and there is no `weight` head: weight is a
  force, and a surface layer may map the everyday word. Every unit-bearing
  head is pinned to its unit family (`mass ⊑ linear-dimension(mass)`, and
  likewise `length`, `duration`, `area`, `volume`, `speed`, `pressure`,
  `temperature`, `energy`). The prelude now carries all nine kind nodes
  and the relations `in` (transitive), `about` (enclosing) and
  `shared-with` (reversed); `from` and `to` stay out. Golden root
  `ad8b1a09…`. A store on prelude v3 keeps its `weight` head as its own,
  unpinned. To move it to `mass`, rename the word in a native export and
  import it: `odag export old.od`, then `sed 's/\bweight\b/mass/g'
  old.od > new.od`, then `odag -f new.od prelude` (the pin makes the old
  kind edge redundant).
- **Core v12** (breaking; docs/CORE.md). Core v10 and v11 from
  ontodag-core (the digital layer; the review pass, 4,984 categories) and
  step 7's decisions: US spelling (`mollusk`, `analog`), the British
  sense pairs given names (`center-point`, `air-current`,
  `broadcast-program` …), `civilization` the historical society and
  `floor` a level of a building, `dialogue` dropped, parts filed by
  relation (`egg-white ⊑ in(egg)`), core's lump-of-matter `mass` renamed
  `body-of-matter`, and core declaring the unit heads `force`, `current`
  and `frequency` (pinned; `force` is the physics quantity). Every domain
  pack's version goes up by one (economics' crypto terms filed by
  relation: `beacon-chain ⊑ in(ethereum)`, `hash-rate ⊑
  about(cryptocurrency-mining)`; the physics and chemistry heads pinned).
  Every golden root moves, once.

- **What a store shares is the cone of `shared-with(person)`**
  (ROLES.md §8 items 18 and 20; **breaking**). `sharing.reach`,
  `landing` and `losses`, `odag shared-with` and `get`/`count --as` read
  a person's reach as everything below `shared-with(person)`, a term of
  the reversed kind, so what is shared with a group (`shared-with(sales-
  employee)`) reaches every member through the computed order. Until now
  it was the cone of the person's own name, with groups filed below their
  members, which ran membership and sharing together (a group and a
  member could not be filed both ways). A store using the old model shares
  nothing under the new one; move each share from `person` to
  `shared-with(person)`. categor.io is being migrated.
- **Filing and querying no longer slow down as dimensions grow**
  (DIMENSIONS.md §19; ROLES.md §9 step 4a). A computed hop was found by
  scanning its head's whole star, so every put touching a term cost time
  in proportion to the terms of that head, and bulk loads were
  quadratic, in every kind. Hops are now found from the term itself:
  interval and prefix values through sorted per-head indexes, the kinds
  the graph orders and role terms by walking near their arguments and
  looking terms up by name. Writes ask `is_below` questions instead of
  enumerating ancestries. Per put with 200, 800 and 3,200 terms:
  `weight` 0.8, 0.8 and 0.9 ms (0.28.0: 31 ms at 200, 156 ms at 800);
  `in` 0.6 ms and `shared-with` 0.3 ms throughout; loopmarket-shaped offers
  1.8 ms from 300 to 2,400. Queries cost in proportion to their answers:
  `get from(rome)` takes 115 ms for 1,200 results where it took 100
  s. Lazy readers keep scanning (a name lookup costs them a fetch), as
  does the dominance kind.
- **A term of any kind the graph orders goes only under its head**
  (graph, transitive, enclosing, reversed). Filing `in(japan)` under
  `japanese` would state a rule (whatever is in Japan is Japanese), which
  contract 0.2 keeps out, and random worlds with such edges went
  exponential. `put`, `reclassify` and `add_edge` refuse it with a
  teaching error before creating anything; merges stay total. For the
  graph kind this withdraws something 0.26.0 accepted (loopmarket never
  used it; its suite passes unchanged); the other three kinds are new.
- **Contract 0.2** (docs/CONTRACT.md, amended 2026-10-06). It states what
  an arrow means: every name is a class of items, and `x ⊑ y` says every
  item in x is in y (§2). It admits relations to entities as dimension
  terms over nodes, ordered by a fixed set of kinds in code, as the one
  scoped exception to "no further expressiveness" (§5.1). And it adds the
  writer's obligation that goes with them, O6: file by that meaning, with
  `in` for places and parts and membership under kinds.
  `ontodag.CONTRACT_VERSION` is `"0.2"`, and MCP answers carry it; a
  consumer that compares major versions, as loopmarket does, sees no
  change. The conformance suite gained `TestDimensionsOverNodes`.
- **`is_below`, graph-ordered containment and the canonical spelling of
  graph-ordered terms are memoized** against the graph's shape, using a
  version counter that every node and edge change bumps. An answer
  computed while a re-entrancy guard tripped is never memoized, since
  it may be provisional. The transitive rule needed the memo: without
  it, a query over fifteen nodes took seconds.
- **`is_below` searches only paths that can matter.** A bound that is a
  term is tested by containment against the subject's same-dimension
  ancestors directly. A term's computed links are walked only when some
  term of its dimension is filed under something besides the
  dimension's head. Answers are unchanged (the full suite and the
  oracle agree); the search no longer asks where every term it passes
  sits.

### Fixed

- **`merge` crashed when two stores' values of one head were in different
  unit families** (a store whose `weight` held newtons merged into one
  whose `weight` held kilograms). Merge now completes, the same in either
  order, and comparing the two values afterwards is refused.

- **Moving an item up to an ancestor of its parent no longer unfiles
  it** (since 0.16.0). `odag move x --from b --to a`, with `b` under `a`,
  asserted `a → x` first; that edge was redundant beside `x ⊑ b ⊑ a` and
  was skipped, and retracting `b` then left `x` under nothing but the
  root, with everything below it. `reclassify` now asserts again any
  destination the item is no longer below after the retraction. Found
  while rewriting the sharing tests (moving a person out of a group).
- **A query over a virtual value no longer re-walks nested values.**
  `get weight(..10000kg)`, where the values it contains nest (a range
  inside a range), walked each contained value's cone separately, so
  every value inside was walked again by each value around it: 754 ms
  for 100 nested ranges. The planner and `_virtual_cone` now make one
  walk with a shared visited set (30 ms), and the lazy reader honours
  that set without caching the partial walk as a cone. What remains
  superlinear for deep nesting is the interval index listing every value
  inside a range as its hops (2.9 s for 1,600 ranges each inside the
  last); points, the usual shape, are not affected.
- **A head the graph orders, declared under another head, no longer
  guards the nodes its terms name** (since 0.26.0). With `courier`
  declared under the graph-kind head `transport`, `courier(bicycle)` was
  taken for a role term (DIMENSIONS.md §14), so `remove bicycle` and
  moving `bicycle` were refused with a message about the `transport`
  dimension. They now behave as under `transport(bicycle)`. The same
  applied to the new kinds over nodes (`departure` under `from`).
- **`odag put` explains a term-shaped parent that is no term.** With
  `smell` filed under a node of the store's own (`my-kind ⊑ dimension`),
  `odag put rose 'smell(sweet)'` said to create `smell(sweet)` first,
  which would have made a plain name that looks like a term. It now says
  that `my-kind` is not a kind, lists the kinds, and names the node to
  file under one (for a role, the dimension it takes its values from). A
  plain head gets both routes, and a head that doesn't exist keeps the
  usual message, since a plain name may contain parentheses.
- **`is_below`'s meet fallback no longer recurses.** For a subject
  under several values of one head, it computed the subject's full
  bounds, walking every combined ancestor of every head and recursing
  through the same fallback: a nine-node graph-kind store with
  self-referential conjunctions took 30 s to fill. It now takes the meet
  of the values its own walk met: 0.02 s.
- **A chain of places 200 deep raised `RecursionError`**, and filing one
  place at a time was quadratic; both fixed (a chain of 3,000 answers in
  0.15 s; filing costs 0.22 ms per place at any depth).
- **A stored graph-kind term no longer breaks queries once its
  constraints become related** (since 0.26.0). Every parse re-checked a
  stored term for redundant constraints, so after
  `courier ⊑ transport(bicycle fragile)` and then `bicycle ⊑ fragile`,
  every query touching it raised. Those checks also ran inside walks and
  recursed, making some graph-kind worlds exponential with no unusual
  edge at all. A present name now parses as it was stored.
- **An edge that would close a loop through a computed link is refused.**
  The cycle check ran before the edge existed, so it could not see a
  computed link the edge itself creates: with `transport(vehicle)` filed
  under a name below `transport(bicycle)`, filing `bicycle` under
  `vehicle` made three names one class. Possible for graph-kind terms
  since 0.26.0 (now refused outright, above) and role terms since 0.25.0,
  whenever a term was filed outside its head. `add_edge` now checks after
  placing the edge, and on a loop removes it and refuses, so nothing
  moves. Free when no term is filed outside its head.

### Known issue

- **The graph kind's folding** (since 0.26.0) makes stored form depend on
  filing order when constraints become related later, and changes the
  meaning of relations that aren't single-valued: `about(mars)` and
  `about(earth)` fold into `about(earth mars)`. Recorded in
  DIMENSIONS.md §16; not changed here. (Fixed in 0.30.6: compound terms
  are stored as their parts.)
- **The graph kind is not re-reduced when a constraint moves** (since
  0.26.0, found 2026-10-06). `courier-x` filed under
  `transport(small-item)` and under `bike-courier ⊑ transport(bicycle)`
  keeps both edges if `bicycle ⊑ small-item` is filed afterwards, and
  only the second if it was filed first: the same knowledge stored two
  ways, against G1. The fix is the re-reduction the relation kinds
  already use (DIMENSIONS.md §16); it changes graph-kind stored form, so
  it waits for loopmarket, with the folding above. (Fixed in 0.30.6.)
- **An edge that moves a whole region or group pays for what it
  moves** (moving Japan into Asia moves everything in Japan): in
  proportion to the region, not to the store. Lazy readers and the
  sparse writer still find hops by scanning a head's star, which costs
  them the fetches they would make anyway (DIMENSIONS.md §19).

## [0.29.0] — 2026-10-06

A security fix for `ontodag.act`. Its token format changes, and key graphs
in the old format are refused, which is why this is a minor release rather
than a patch.

### Security

- **`ontodag.act` revocation could be undone from public data** (format
  1, in 0.19.0–0.28.0). A token was the child's key XORed with a
  keystream made from the parent's key and the child's id. When a
  category was rotated, by `revoke` for instance, every token into it
  from a parent that kept its key was re-minted with the same keystream.
  So the old and new tokens XORed to the old and new keys' XOR, and
  anyone who kept the old key, which is exactly the person just revoked,
  could compute the new one from the public store and read everything
  filed under it afterwards. The ordinary case was enough: two people in
  one category, one of them revoked.
  - Format 2 puts a public check value of the child's key at the front
    of each token and binds the keystream to it, so two keys never share
    a keystream. Tokens are 64 bytes instead of 32.
  - `unwrap` now verifies the check and raises `ValueError` on a wrong
    key, where it used to return garbage.
  - `Resolver` and `KeyGraph` refuse a format-1 key graph with a reason:
    publish it again into a new store.
  - No sister project uses `ontodag.act`. Found in the review of the
    `swarm-sharing` branch, whose tests had modeled only an attacker who
    unwraps. The new tests (`TestARotationCannotBeUndone` in
    `tests/test_act.py`) fail on format 1.

### Known issue

- **`KeyGraph.revoke` leaves document leaves unrotated**, by design,
  since their content is encrypted under their keys. Anything linked
  under such a leaf afterwards can be derived by the revoked person. The
  docstring and guide §9.3 say what to do: rotate the leaf and
  re-encrypt its content first. A key graph that keeps a rotating key
  apart from content keys is planned (docs/plans/ROLES.md §9).

### Added

- **`ontodag.act` runs without coincurve.** Where coincurve can't
  install (Pyodide has no wheel for it), a secp256k1 written in plain
  Python stands in for `public_key` and `shared_x`. It gives the same
  bytes as coincurve and as Bee's own vectors, the 31-byte x-coordinate
  included, and refuses the same invalid keys. It is slower and not
  constant-time, so coincurve is used wherever it is installed;
  elsewhere `pip install ontodag pycryptodome` is enough. Ported from
  the unmerged `swarm-sharing` branch.

### Fixed

- **Stale command counts.** The User Guide (§1.1) and the web app's
  comments said the browser console runs 13 of 27 commands; it runs 16
  of the CLI's 31. `browser_check.py` now reads the counts from
  `/dag/commands` instead of hard-coding them.

### Filed

- **Consumer asks from the credentials, cover and options plan**
  (2026-09-25; loopmarket's and factbond's
  `credentials-cover-and-options.md`): an **identifier kind** with a
  consumer (`ROADMAP.md` filed needs; `DIMENSIONS.md` §13, the first
  parked kind whose workload arrived; registry 4.3, kind node outside
  the prelude); the **ordinal kind's** tripwire tripped by a second
  vertical (`EVOLUTION.md` §3); the graph kind's silent-want rule
  accepted by the consumer, no ask. Vocabulary asks go to ontodag-core
  (`docs/ASKS.md` there).

## [0.28.0] — 2026-09-24

### Added

- **What a store shares, and with whom** (docs/plans/SHARING.md, step 1 of
  its build order). The rule: a reader sees what is filed below their
  name in *this* store, never in a merge of stores. `ontodag.sharing`
  gives `reach(dag, principals, exclude=())` (the combined order, so
  membership is `is_below`; a down-set that keeps the store's reduction),
  `landing` (what is filed directly under each principal) and
  `losses(before, after, principals)` (what an edit would stop each one
  seeing). The CLI gains `odag shared-with PRINCIPAL…` and `--as
  PRINCIPAL` on `get` and `count`, which read the primary store alone,
  never overlays. The caller names the principals; how a store should
  mark them is the record's open question Q1. Standard library only.
  Scenarios ported from categor.io, whose server-side rule this is
  (`tests/test_sharing.py`). The web console runs `shared-with` too
  (reads only), now 16 commands.

## [0.27.0] — 2026-09-24

### Added

For programs that embed OntoDAG — found while building categor.io, a
website over it, which had been reaching into private code for each of
these (`tests/test_embedding.py`):

- **`ontodag.native`: the `.od` format as text.** `dumps(dag)` and
  `loads(text, source=…)`, plus `load(path)`/`save(dag, path)`; the reader
  and writer `odag` has always used, moved out of the CLI module unchanged
  (the old `_load_native`/`_save_native`/`_META_LINE` names in
  `ontodag.__main__` remain, as the same functions). Standard library only.
- **`OntoDAG.is_term(name)`**: is a name a typed value of a declared
  dimension (created on first use), or an ordinary name that must exist?
  A malformed value of a declared head raises `put`'s error.
- **`packs.pack_members(name)` and `packs.pack_top(name)`**: a pack's names
  (the set `describe` counts) and its top categories, read from the entry
  list — the same as building `pack_dag(name)` and looking, without
  building it (pinned against the built DAG for every pack).
- **Command effects.** `ontodag.__main__.COMMAND_EFFECTS` declares what each
  command touches — `reads`, `writes`, `versions`, `files`, `network`,
  `settings` — and `effects(argv)` sharpens it by the line's flags (`-o`,
  `pack --show`). A command without a declaration fails the suite. The web
  app's console list is now derived from it (unchanged: exactly the
  commands that only read or write a store).

### Fixed

- **A name shaped like markup broke the picture.** Graphviz reads a label
  written `<…>` as an HTML-like label, and the web app labels a node with
  no descendants by its bare name, so a node named `<b>bold</b>` made
  `/dag/picture` fail with a `dot` syntax error. Labels are now passed as
  text (`graphviz.nohtml`).

## [0.26.3] — 2026-09-19

### Added

- **Economics pack v6: the assets a deposit is held in.** `dai`, `xdai`
  and `usdc` under `stablecoin`, `bzz` and `xbzz` under `crypto-token`
  (with `xdai` noted as Gnosis Chain's native coin, the gas token Swarm
  settles in). loopmarket's v5 record names the asset category a giver's
  bond is deposited in and the categories a wanter accepts as
  compensation; those names are now the shared catalogue's, so a bond in
  xDAI and an acceptance of any `stablecoin` meet by the graph. Pack
  roots re-pinned under both addressings in `tests/test_packs.py`; the
  other packs and core are unchanged.

## [0.26.2] — 2026-09-14

### Fixed

- **An item under two values of one head was invisible to the query that
  named them.** `put(x, ["weight(..8kg)", "weight(5kg..)"])` then
  `get(["weight(..8kg)", "weight(5kg..)"])` returned nothing: the planner
  met the two terms into a virtual `weight(5kg..8kg)` whose cone holds the
  present values inside it, and `x` was below neither. Found while
  building the graph kind; every kind had it. Three changes, one rule:
  **canonical placement** (DIMENSIONS.md §9) — `put` and `reclassify`
  file such an item under the meet (`weight(5kg..8kg)`, or the union of
  constraints for the graph kind), the named values still materialized so
  stored form stays history-free; the planner intersects same-head cones
  instead of substituting their meet (disjoint terms still short-circuit);
  and `is_below` against a virtual bound also asks the meet of the
  subject's same-head ancestors, so a legacy or edge-built two-parent item
  is found where it is. Tests in `tests/test_dimensions_dag.py`
  (`TestPutGuards`) and `tests/test_graph_kind.py`.

## [0.26.1] — 2026-09-14

### Changed

- **`category-dimension` → `graph-dimension`** (Peter: everything in
  OntoDAG is a category). A kind names how a head's values are ordered;
  this one orders them by the graph, so that is its name. Renamed hours
  after 0.26.0, before any store declared it; `KIND_GRAPH`, space tag
  `graph`. USER_GUIDE and DIMENSIONS.md §15 now say what a kind is and
  why the sixth is the odd one out.

## [0.26.0] — 2026-09-13

Issue #19, from loopmarket the same evening: the argument of an operator
is a set of constraints on the graph, and the graph should order it.

### Added

- **The graph kind** (`graph-dimension`, registry **4.2**;
  `docs/DIMENSIONS.md` §15). A head declared under it — `odag put
  graph-dimension dimension`, `odag put transport graph-dimension`;
  the kind is not in the prelude, so no pack root moves — takes as its
  parameter a
  conjunction of constraints on the graph itself: category names and
  terms of other dimensions, `transport(small-item weight(..8kg))`.
  Canonical form: each constraint canonical, deduplicated, sorted; a
  constraint the graph does not know fails closed, a redundant one
  (`transport(bicycle small-item)` with `bicycle ⊑ small-item`) is
  refused, like a whole-dimension parameter. Order by the graph:
  `H(X…) ⊑ H(A…)` iff every `A` is above some `X`, so
  `transport(bicycle weight(5kg)) ⊑ transport(small-item weight(..8kg))`
  and moves when the graph does. Meet = union of constraints, reduced;
  never empty. `H(A B)` and `H(A) H(B)` are one query. `split_term`
  accepts balanced nesting inside a parameter (the flat kinds still read
  a nested parameter as opaque); `dimensions.constraints(param)` splits
  one. Tests: `tests/test_graph_kind.py`.


Three loopmarket asks landed in one day (#15, #16, #14) and one of them
was withdrawn the same night, when its consumer's author asked why overlap
was relevant at all: ontodag is intersection, a want is the wider cone and
a give the narrower one, and every query term is a containment term.
Design record: `docs/DIMENSIONS.md` §8 and §14.

### Added

- **Role heads take the base dimension's nodes as parameters**
  (issue #15, `docs/DIMENSIONS.md` §14). A head declared under another
  head (`from` under `geo`, `when` under `time`) is a *role* of that
  dimension; `from(my_home)` names the place filed under a cell,
  `from(rome)` the region filed above cells, `where(my_home_4th)` a
  floor under a building. Stored as spelled; ordered by the graph
  (`from(x) ⊑ from(y)` iff `x ⊑ y` under `geo`) in `is_below`, `get`,
  reduction, the lazy reader and certificates alike. A parameter naming a
  present node outside the dimension is refused rather than read as a
  literal; only role heads look names up, so a category that happens to
  be called `u2e4` never becomes the cell. Stored form stays canonical
  when a place is filed or a region grows after the terms naming it
  (`_reduce_roles_touching`; tested against direct filing, across put
  orders as eager roots, under merge in both directions, sparse = eager).
  Guards: a role-named node cannot be removed, cone-deleted or moved out
  of its dimension while the term stands; creating a category whose name
  a role term already carries as a literal must land it in the dimension.

- **`overlaps(a, b)` and `meet(a, b)`** (issue #16) — the pairwise Boolean
  face of `get_overlapping`, either side a typed term or a named
  place/region (values by arithmetic, nodes by the graph, upper×upper
  excluded), and the intersection of two same-head terms as one canonical
  term with the store's declared units (`None` when provably empty; a meet
  no single term can name raises). On every surface: `odag overlaps A B`
  (exit 0/1) and `odag meet A B` (nothing + exit 1 when empty),
  `GET /dag/overlaps`, `GET /dag/meet`, MCP tools `overlaps` and `meet`.
  `is_below(a, b) or is_below(b, a)` implies `overlaps(a, b)`.

- **`items_only`** (issue #14's second ask): `get(terms, items_only=True)`
  drops parametric values and anything with something filed under it —
  DIMENSIONS.md §8's "items-only is a presentation flag", made real;
  `get_any` passes it through. Everywhere: `odag get/count --items-only`,
  `/dag/query?items_only=1`, MCP `query` `items_only`.

### Removed

- **Overlap terms in `get`** (issue #14's first ask, shipped and withdrawn
  within the day — `docs/DIMENSIONS.md` §8). `get` is containment, and
  every query term is a containment term: a want's place and time are
  terms like its categories, and the gives in the answer fit within all
  of them (Peter: a want is the wider cone, a give the narrower). The
  `overlapping=` argument of `get`/`get_any`, the CLI's `--overlapping`,
  REST's `overlapping=` and the MCP `query` argument are gone (REST and
  MCP answer a request for them with a pointer to `terms`/`cat`).
  `get_overlapping`, `overlaps` and `meet` stay as a consumer's candidate
  question and pairwise arithmetic, not as a query mode.

### Changed

- **The dimension itself is refused as a role parameter** (issue #17,
  `docs/DIMENSIONS.md` §14): `from(geo)` would mean "from anywhere", and
  there is nothing to say — a want that does not name `from` does not
  constrain it — so the term is refused with that reason rather than
  carried as a redundant edge. A base head's own parameters stay values.
- **`_dimension_of` is cached per DAG** (issue #18): the declaration walk
  from a head to its kind was recomputed for every star member on every
  containment or overlap decision — 44,131 calls in six `get`s on a
  names-heavy graph. Dropped exactly when `_heads` is (an edge from a
  kind node or a head to a plain node; a node ceasing to exist); filing
  items and values keeps it. Absent names are not cached; an ambiguous
  declaration still raises at every use.
- **Values are leaves of the declaration walk**: a node filed under a
  parametric value is no longer a dimension head, so `shop(1)` under
  `geo(u2e4x)` is an opaque atom (it used to parse as a prefix term).
- **`get_overlapping` walks asserted edges below each overlapping
  anchor**, finer values being anchors in their own right. It used to
  follow computed hops too and so returned items under a finer value that
  provably does not overlap (`weight(0.9kg)` under `weight(0.8kg..1.5kg)`
  against `weight(1kg..)`). Completeness for possibility (G6) is kept.

## [0.24.0] — 2026-09-10

### Added

- **core v9: services, CPC's goods half, and the sense list decided.** Three
  layers, because v7 and v8 were built in ontodag-core and never released.
  **v7** gave `service` its economic sense (WordNet 00577525, "budget
  separately for goods and services" — core had carried the *act of help*
  sense with `credit-card` its only child) and a layer beneath it, witnessed
  by the UN Central Product Classification 2.1 and Wikidata: 4,220 categories.
  **v8** ran the CPC's goods sections (2,713 codes) over the goods layer as a
  second witness and a coverage check; as a witness it came back a negative —
  of the 105 Google-Product-Taxonomy-only edges the CPC corroborated **none** —
  but the coverage half added **374** everyday goods and materials (footwear,
  garment, spice, poultry, hand-tool, kitchenware, valve, ink, ore,
  natural-gas, cement, plywood): 4,594 categories. **v9** settled the sense
  questions the goods work had accumulated: sixteen bare words move to their
  everyday sense — `battery` the electric one (`assault-and-battery` keeps the
  assault), `bag` the flexible container (`traveling-bag`), `lead` the metal,
  `bearing` the machine part, `stone` the material, `table`, `case`, `pool`,
  `pepper`, `potato`, `television` likewise — with `gas` left as the state of
  matter and `commodity` accepted under `physical-object`, refused under
  `artifact`. **Core is 4,614 categories, nothing lost.** ontodag-core's
  `docs/UPPER.md` §11-§13 records every decision; `docs/CORE.md` the summary.

### Changed

- **Every pack root moves, so a pinned root must be re-pinned.** A domain
  pack's adoption root is core + pack, so core v9 shifts all ten as well as
  core's own, under both sha256 and Swarm (BMT) addressing. The union of core
  and all ten is now **11,410 categories, 12,877 edges**, sha256 root
  `871bdde8…` — reproduced in reversed merge order as an independent witness,
  and by ontodag-core's `tools/integrate.py`. Adoption itself is unchanged:
  idempotent, order-free, previewable with `--diff`.
- **The ten domain packs are regenerated over core v9** and each bumps one
  version: physics v4, mathematics v2, chemistry v2, biology v2, medicine v5,
  ai v4, economics v5, computing v4, geography v5, space v4. Names core
  reclaimed leave the packs; a pack never takes an everyday word.
- **`Development Status :: 4 - Beta`**, up from `3 - Alpha`.

### Fixed

- **The docs can no longer drift from the pack.** `CORE_VERSION` is
  hand-bumped by design — the generator preserves whatever the module says,
  since a rename never propagates by merge — and nothing tied the label to the
  content, so v9's list had been sitting under a `v6` label with the docs
  still quoting v6's 4,137 categories. `tests/test_reference.py` now pins
  `core` in REFERENCE.md's version line alongside contract, registry, prelude
  and surface, and asserts that CORE.md, USER_GUIDE.md and REFERENCE.md state
  core's current size. `docs/CORE.md`'s header had been stale since v6.

## [0.23.0] — 2026-09-03

### Added

- **core v6: the everyday goods layer.** 1,207 new categories — the things
  people buy and sell: toaster, jeans, duvet, aspirin, stroller, wine glass,
  brake pad — selected by the Google Product Taxonomy (5,595 retail nodes,
  used as a *witness* for coverage and edge truth, never imported: its labels
  are singularised, its union bins split into kinds, its same-label nodes
  merged into multi-parent nodes) and defined by WordNet, so a marketplace
  offer can name its kind precisely (loopmarket's question). Every
  single-witness edge on the new concepts was read (about 1,050; some 130
  rejected — GPT files by department, WordNet's `wheeled vehicle ⊑
  container` and `antibiotic`-style chains recur). Core is 4,137 categories.
  The retail compounds WordNet has no noun for (about 6,000: "guitar stand",
  "X accessories") are deliberately left for a later layer.
- Twenty-nine names moved from the domain packs into core (thermometer,
  aspirin, laptop, barometer, scalpel, cargo …); the packs regenerated
  (physics v3, medicine v4, economics v4, computing v3, geography v4). Golden
  roots re-pinned for every pack, since a pack's root is core + pack.

### Fixed

- Core's `grinder`, `station`, `trail` and `shot` had been renamed away by
  a name-reservation rule in ontodag-core's aligner when the goods layer
  arrived; the rule is corrected and the names are back. `trouser` is
  `trousers`.

## [0.22.1] — 2026-09-03

### Changed

- **Domain packs v3** for `medicine`, `ai`, `economics` and `geography`: the
  duplicate list from ontodag-core's `crosspack.py` resolved with Peter's
  rule — of two synonyms keep the first. Dropped: `rate-of-exchange`,
  `lunacy`, `line-of-credit`, `export`, `leverage`, `android-robot`,
  `clinical-neurology`, `abarticulation`, `futures-exchange`. Geography's
  water spring is `natural-spring` (`outflow` read as finance). Twelve other
  pairs were Wikidata merging two distinct WordNet concepts onto one item;
  both names stay. Released as a patch the same day because a rename or a
  drop never propagates by merge. Core is unchanged (v5). Golden roots
  re-pinned for the four packs and the union.

## [0.22.0] — 2026-09-03

### Changed

- **core v5: the planet.** `exoplanet ⊑ planet` exposed that core's `planet`
  was WordNet's solar-system sense; it is now the generic body orbiting a
  star, and the freed sense enters as `major-planet ⊑ planet` (2,930
  categories; `docs/CORE.md`). The space pack's `planetary-body` collapses
  into `planet`.
- **Domain packs v2** for `medicine`, `ai`, `economics`, `computing`,
  `geography`, `space` and `physics`: the second reading of every
  single-source edge in the six packs that had had one — 108 of 3,649
  rejected and re-ruled (3.0%): WordNet's `antibiotic ⊑ antibacterial`
  chain had filed the antifungals and anticancer antibiotics as
  antibacterials, its `account` chain filed accounting *methods* as
  records, Wikidata filed search algorithms under information retrieval and
  input/output devices under user interface, cloud genera under each other,
  zoonoses under animal disease; two sense mismatches (`stock`,
  `ocean-swell`) and two live questions (`convertible-bond ⊑ derivative`,
  `race-condition ⊑ security-vulnerability`) went too; eight concepts
  dropped (`motto`, `cove`, `sand-bar`, `summer-camp`, the burrows, the
  calculi). ontodag-core `docs/UPPER.md` §9 is the record; golden roots
  re-pinned for both addressings; `mathematics`, `chemistry` and `biology`
  are unchanged (v1).

## [0.21.0] — 2026-09-03

### Added

- **The ten domain packs ship in the wheel**: `odag pack physics`,
  `mathematics`, `chemistry`, `biology`, `medicine`, `ai`, `economics`,
  `computing`, `geography`, `space` — 6,793 categories over core, built by
  consensus over WordNet and Wikidata with hand rulings in ontodag-core
  under core's policy (hinges in core, contents in packs, no everyday word
  taken by a pack; economics without macroeconomics, geography without
  countries, space without numbers). Each applies `core` first
  (`packs.presumes_core`), as core applies the prelude. A name a pack hangs
  things from that belongs to a *sibling* pack (geography's GIS formats
  under computing's `file-format`) is entered parentless, so the pack
  adopts alone — the borrowed name sits at top level until the sibling is
  adopted and is filed by that merge; `odag pack` counts and the
  missing-parent hint exclude such names. Golden roots pinned per pack under
  both addressings, plus the **union**: core and all ten, in any order,
  9,793 categories, root `759ebb5a…` — reproduced from the shipped modules
  and by ontodag-core's `tools/integrate.py` from the pack files. Modules in
  `ontodag.domain`, generated by ontodag-core's
  `tools/regen_ontodag_packs.py`. Shipping in the wheel is the reversible
  half of PACKS.md's distribution question: publishing them to Swarm later
  is the same stores.

### Documentation

- Guide §4.8 gains the domain packs (executed snippets, including the
  borrowed-name case); REFERENCE.md lists them; CORE.md's v4 section says
  they ship.

## [0.20.0] — 2026-09-03

### Changed

- **core v4: Wikidata joins the witnesses.** 2,085 of the core's concepts
  align to Wikidata exactly, through its WordNet synset ids (P8814) and the
  3.1→3.0 sense-key bridge, so the subclass edges among those items are a
  fourth independent source beside WordNet, SUMO and OpenCyc. Against v3:
  13 concepts newly placed and about 80 gain a parent (`doctor ⊑
  professional`, `singer ⊑ musician`, `gem ⊑ mineral`, `syndrome ⊑ disease`;
  `cave`, `glacier`, `hill`, `ridge`, `mountain-range`, `valley` and `cliff`
  ⊑ `landform`; `fog ⊑ cloud`; `bill ⊑ cash`; `option ⊑ contract`), nothing
  lost — published edges are sticky by construction; Wikidata's two
  contradictions of v3 (`money ⊑ currency`, `research-worker ⊑ scientist`)
  are queued for a ruling, not retracted. 2,929 listed categories; golden
  roots re-pinned under both addressings (docs/CORE.md, Versioning).
- **Three core senses corrected** — a sense, like a rename, never
  propagates by merge, which is why they go out now rather than accrue:
  `dividend` is the company dividend (was WordNet's "a bonus; something
  extra"); `meteorology` is the science (was "predicting what the weather
  will be", and unplaced); `star` is the physical star (was "any celestial
  body visible as a point of light" — same edge, so only the alignment
  moved). Two renames: the cooking `pan` takes the word (the chimpanzee
  genus is `genus-pan`); `pb` is `lead-metal`.

### Documentation

- Guide §4.7: **a measurement is a range, not a point** — a scale's 3.2 kg is
  `weight(3.15kg..3.25kg)`, a finer reading refines by containment and a
  disagreement is detectable; definitional values (`0C`, `1in`) are points
  (UNITS.md §12, executed snippet).
- CORE.md records v4 and points at the ten domain packs built in
  ontodag-core (physics, mathematics, chemistry, biology, medicine, ai,
  economics, computing, geography, space — about 6,900 categories, one
  integration build of core plus all ten converging on a single root).
  They are not in this wheel; distribution is an open decision.

## [0.19.1] — 2026-09-02

### Changed

- **The prelude is pack zero.** It is registered in `ontodag.packs.PACKS`
  (`odag pack prelude` lists, shows, diffs and adopts it exactly like `core`
  or `crypto-core`; `odag prelude` stays as the short form). What made it
  look special was five names the interpreter dereferences (`dimension` and
  the kind nodes); mechanically it was always a pack. Any pack that names a
  prelude node — `core`'s kind-level edges, a physics pack declaring
  `force ⊑ linear-dimension` — gets the prelude applied first
  (`packs.presumes_prelude`): dependencies ship as closure.

### Fixed

- **core v3 replaces v2: 106 names in 0.19.0's core still carried WordNet
  field suffixes** (`condition.state`, `organ.body`, `king.artifact`) — the
  hand-naming pass had run before the attribute, possession and cognition
  branches were added and was never re-run. Every one is now a plain word
  chosen by hand; where the suffixed sense was the one people file under it
  took the word (`tooth`, `organ`, `condition`, `conflict`, `memory`,
  `paper`, `rule`, `shoulder`, `sphere`, `opinion`, `orange`, `culture`,
  `capital`, `credit`, `cream`, `failure`, `feature`, `guard`, `hemisphere`,
  `marble`, `momentum`, `mushroom`, `lemon`, `acquaintance`) and the minor
  sense was renamed (`gear-tooth`, `pipe-organ`, `precondition`,
  `scheduling-conflict`, `computer-memory`, `scholarly-paper`, `ruler`,
  ...); sixteen near-duplicates dropped. 2,914 categories. A store that
  adopted v2 keeps the old names (a rename never propagates by merge),
  which is why this ships the same day.
- **core v2 shipped in 0.19.0 without its three kind-level edges.** The
  generator dropped `linear-dimension`, `count-dimension` and
  `calendar-dimension` as "prelude names" when they were the *subjects* of
  the `⊑ attribute` edges. They are in the list now; the pack's golden
  roots changed accordingly. Adopting 0.19.0's core and then this one is a
  plain additive merge.

## [0.19.0] — 2026-09-02

### Added

- **The `core` pack, version 2: an upper ontology built by consensus**
  (`odag pack core`, 2,935 categories in ten branches — physical object,
  substance, agent, event, information, place, attribute, possession,
  cognition, field of study; docs/CORE.md). Version 1 (194 hand-written
  categories, never published) was reviewed as too small and arbitrary;
  v2 is generated in the sister repository `ontodag-core` from WordNet
  3.0, SUMO, OpenCyc, schema.org, YAGO 4, BFO and DOLCE: concepts are
  Princeton Core WordNet's nouns plus v1's names, aligned across the
  sources on WordNet synsets, and an edge enters only when two independent
  sources entail it or Peter accepted it on review (Claude read every
  single-witness WordNet edge against both glosses — about 1,900
  judgements). Every name is a plain English word; a sense that shares its
  word with another got its own name (`book-copy`, `prepared-dish`,
  `capital-city`) or, where it is the sense people file under, took the
  word (`accident`, `injection`, `match`, `notebook`, `staff`). v2 is a
  strict superset of v1. It presumes the prelude and asserts that the
  registry's measured kinds (`linear-dimension`, `count-dimension`,
  `calendar-dimension`) are attributes; dimension heads, unit spellings
  and currency denominations belong to the registry and are absent.
  `pack core` applies the prelude first. Taxonomy without teeth, as
  before: subsumption only, no filing refused. Packs can carry plain
  categories beside unit declarations (`pack_entries`, `is_unit_pack`);
  `pack --show`
  prints category claims as `child ⊑ parent`; the listing says
  `categories` or `declarations`; `GET /dag/pack` gains `kind`. The
  missing-parent hint (`'invoice' arrives with: odag pack core`) now
  fires for real names, as its docstring promised it would the day a
  pack shipped categories.
- **`ontodag.act` — category-based access control, Phase 1 (experimental;
  `act` extra: coincurve + pycryptodome).** Every category gets a key and
  every edge access flows along gets a public rekeying token, so a reader
  decrypts a document iff a token path leads from their personal key to
  it: people keys flow upward, document keys downward, a bridge is a
  grant (docs/plans/ACT_CATEGORIES.md §2). Grantee entries are Bee
  ACT entries bit for bit (the v2.8.1 Go vectors from the August spike are
  now pinned in `tests/test_act.py`); tokens are ours, per-edge-keyed so
  no keystream is ever reused. *(Corrected 2026-10-06: a token re-minted
  after its child was rotated did reuse its keystream, so revocation could
  be undone. Fixed in format 2, in 0.29.0.)* `KeyGraph` (mint, link,
  grant, rotate,
  forward-only revoke, `align` with an OntoDAG's cones), `Resolver` (walk
  from a private key; works over a `RecordStore.at(old_root, …)` snapshot for old epochs),
  `audience_key` (AND audiences, sorted so two writers agree),
  `store_key_for` (the seam into `EncryptedBytesStore`: a private overlay
  keyed from the audience's node). Client side only, no Bee changes;
  manifests/feeds and the on-Swarm format are not started. Guide §9.3.
- **The browser runs the real package.** `demo/pyodide/index.html`
  installs the released wheel from PyPI into Pyodide and runs the `odag`
  interpreter against an in-page `rs:` store; `demo/pyodide/check.py`
  proves a browser is a peer (identical canonical root to native).
  Swarm from a browser remains designed, not run (docs/plans/BROWSER.md).
- **Guide §5.12**: the London→Rome worked example, and the flat-roles
  rule that makes it sound (one filler per role per item; legs are items,
  journeys are joins).

## [0.18.1] — 2026-09-02

### Fixed

- **A missing Graphviz *binary* is now an instruction, not a traceback.**
  `pip install "ontodag[viz]"` installs the wrapper package; the `dot`
  program that does the drawing comes from the OS and is a separate
  download on Windows — so rendering imported fine and then died inside
  graphviz with `ExecutableNotFound` and thirty lines of stack. `odag
  visualize` now prints one line naming the apt/brew/winget command and
  exits 1, the same treatment 0.17.1 gave missing *packages*; the web
  app answers **501** with that sentence instead of 500 with a stack
  trace.
- **Windows.** First real run of the suite there (Windows 11, Python
  3.13): the code was fine and the *tests* were not portable. Three
  assertions read POSIX shapes into platform-neutral behavior (a
  leading `/` on an absolutised path, `/` as the separator in a store
  name, and `0600` on a config file — Windows has no POSIX permission
  bits, so `chmod` there is a no-op and the signer key's privacy comes
  from the profile ACL, which USER_GUIDE §2 now states plainly). The
  guide's platform table promotes Windows from "expected" to "tested",
  with the three things that behave differently: the Graphviz binary,
  PowerShell's `>` re-encoding non-ASCII output (use `-o FILE`, which
  odag writes itself), and the config-file permissions.
- **Tests skip what an environment cannot run, instead of failing it.**
  The encrypted-store tests needed pycryptodome, four rendering tests
  needed the `dot` binary and one needed dot2tex; none of them said so,
  so a machine that installed `ontodag[test]` — including CI, for the
  encryption tests — reported failures that were about the machine.
  `crypto` joined the `test` extra so the suite keeps covering
  encryption; the rest now skip with the reason. One counting test also
  stopped drawing a picture it never looked at.

### Added

- **Encrypted `rs:` stores** (the `store_key` setting / `--store-key` /
  `$ONTODAG_STORE_KEY`; `pip install "ontodag[crypto]"`): records AND
  trie structure are ciphertext at rest (AES-SIV through an
  `EncryptedBytesStore` wrapper at the blobs seam), a wrong key refuses
  at open rather than serving garbage, and **the marker in the store
  decides — the setting only supplies key material**: a NEW store is
  created encrypted iff a key is set, existing stores keep whatever
  they are, so a plaintext public overlay composes with an encrypted
  primary under one setting. Encryption is **deterministic by design**
  (same key + same knowledge = same root — convergence within one
  audience survives; the trade is that blob sizes, counts and
  record-equality remain visible). The index and provenance siblings
  inherit the audience. Deliberately out of scope for now: encrypted
  `swarm:` stores (recordstore's `local_first_store` needs a blobs
  seam) and certificates across the audience boundary (a proof carries
  trie bytes, which are ciphertext — you cannot prove a secret to
  someone who cannot read it). The key derivation is versioned; the
  wrapper is the seam act-categories' category key graph later plugs
  its audience keys into.

## [0.18.0] — 2026-08-20

The projection seam and the pack ecosystem: machine-built catalogs sit
beside your store without entering it, and the shipped vocabulary packs
are published on Swarm, adoptable by fingerprint alone (all four roots
byte-equal to fingerprints pinned in advance; verified live, including
scorched-earth re-adoption by root).

### Added

- **Overlay views** (`overlays` setting / `--overlay SPECS` /
  `$ONTODAG_OVERLAYS`): read-only stores merged into every *answer* —
  `get`, `count`, `below`, `overlapping`, `list`, `show`, `canon`,
  `visualize` — while writes, `export`, `excerpt` and `diff` read the
  primary store alone. The join of PROJECTIONS.md §5: a machine-built
  projection (or a consulted reference store) sits beside the human
  store without ever entering it, and the composed view is a plain
  in-memory `OntoDAG` with no store and no `commit`, so persisting the
  union is impossible rather than forbidden. Vocabulary declared in an
  overlay serves the view (declarations travel). The web sandbox
  deliberately opts out: composing the *server's* overlays into an
  anonymous session would serve strangers another user's data.
- **`odag ingest [FILE] [--drop NODE]`**: load a projection stream —
  JSON lines of `{"item": N, "supercategories": [...]}`, the
  PROJECTIONS.md §4 wire format emitted by holdings' `project-ontodag`.
  Idempotent (re-runs are graph no-ops), order-free (missing categories
  are created provisionally at top level and refined when their own line
  arrives), one commit per run, and `--drop` cone-deletes a namespace
  root first — the contract's full-rebuild semantics in one command.
  Errors name the offending line.
- **The projection-drop golden test** owed by PROJECTIONS.md §5:
  `remove --cone sys:` deletes pure cache entries and detaches — never
  deletes — anything the human layer also holds.
- **Merge preview** (`merge FILE --diff`, `pack NAME --diff` — PACKS.md
  §13.2/§13.7): what would arrive (`+` lines), the mechanical
  unit-compatibility check (resolving the *union's* declarations — a
  conflict refuses with exit 1 and nothing merged), and a stderr warning
  when a shared *category* is classified unrelatedly on the two sides
  (the Mercury-planet/Mercury-element shape; shared leaves under
  unrelated parents are normal multi-parent filing and are not flagged).
  Exit code is a compatibility verdict: 0 = safe to merge, 1 = would
  conflict.
- **Published-pack golden tests** (PACKS.md §13.8/§14 item 1): adopting
  a shipped pack into a fresh `rs:` store through the CLI reproduces the
  pinned golden root byte-identically, and each pack's **Swarm (BMT)
  fingerprint is now pinned too** — computed offline, so a live Swarm
  publication is verifiable in advance.
- **`put` names its missing parents** (`unknown super-category:
  'nonesuch'`) instead of the core's anonymous "one or more … do not
  exist", and hints a pack **only when adopting it would actually create
  the node** — a teaching error must never teach a falsehood, so today's
  unit packs (whose nodes are declaration spellings nobody files under)
  correctly produce no hint for bare suffixes like `BTC`.

## [0.17.1] — 2026-08-09

### Fixed

- **`pip install "ontodag[web]"` now gives you a web app.** It installed
  Flask, dot2tex, graphviz, owlready2 and Pillow — and then had nothing to
  run, because `web/` sat outside `src/` and was never packaged. The app is
  now `ontodag.web`, started three ways: **`odag web`**, the **`odag-web`**
  script, or **`web`** at the interactive prompt (`--host`, `--port`;
  Ctrl-C stops it and returns you to the prompt). It never enables the
  Werkzeug debugger, which a bare `python app.py` did.
- **A missing extra is a message again, not a traceback.** `odag visualize`
  on a base install printed twenty lines of stack with the useful sentence
  at the bottom; `require()` now raises `ontodag._extras.MissingExtra` and
  the CLI reports it like any other user-facing failure. A genuine
  `ImportError` still gets its traceback.

### Notes

- The **car-market demo is not in the wheel** — 3.1 MB of photographs that
  everyone installing OntoDAG would otherwise pay for, including the base
  install this project keeps pure and small. It ships with the repository;
  `/market` explains itself when it is absent. The wheel grew 140 KB → 188 KB.
- `web` is deliberately absent from the browser's own Commands sheet: you are
  looking at what it does. Typing it there says so.

## [0.17.0] — 2026-08-09

### Added

- **A new web interface** — shipped in this release *outside* the wheel
  (`web/` was not packaged), which made `[web]` a dead end; **fixed in
  0.17.1**, where `odag web` starts it. Built around one idea: *in OntoDAG a path is a
  query*, so clicking a category to drill down is appending a term to a
  conjunction. The page therefore **echoes every click into a console as the
  command it means**, and every typed command moves the browse state — two
  inputs to one state rather than two interfaces, and the cheapest way to
  learn the command language, since pointing at things shows you what your
  click meant.
  - **Browse pane** — the breadcrumb *is* the query; **Refine by** offers only
    the categories held by *some but not all* of the current answer (one held
    by all narrows nothing; one held by none is a dead end), each with the
    count that clicking it returns.
  - **Console** — the same `odag` interpreter as the terminal, over an
    allow-list of the 13 commands that neither take a filesystem path nor need
    a store with versions.
  - **Commands sheet** — all 26 OntoDAG commands, grouped by purpose, with the
    unavailable ones greyed and *saying why*; read off the argparse parser, so
    it cannot drift. Picking one while something is selected fills it in.
  - **Clickable pictures** — SVG instead of PNG, so the graph is navigable,
    scoped to a query or one item's neighbourhood, and needs no Pillow.
  - **Readable names** — the web was the last surface still showing canonical
    spellings (`time(2026)` as a 46-character timestamp range).
  - The previous page is unchanged at **`/classic`**, and no REST route
    changed.
- **`ontodag.browse`** — `browse()`, `refinements()`, `focus()`: the rule
  above, in the package so no surface can drift from another. Imports nothing;
  works over `OntoDAG`, `EagerOntoDAG`, `SparseOntoDAG` and a read-only
  `LazyOntoDAG` view alike.
- **`dispatch(argv, session, out=, err=)`** — the CLI is now embeddable.
  Streams are bound with ContextVars (not module globals, not
  `redirect_stdout`, both of which are process-wide and would let one request
  swallow another's output), and argparse's own usage errors and `--help` go
  the same way.
- **`OntoDAGVisualizer.generate_svg()`**, `node_ids()` and an optional `label`
  callable. Graphviz writes viz.py's synthetic ids into the SVG, which is what
  makes click-to-focus one event handler rather than a graph library.
- REST: `/dag/console`, `/dag/commands`, `/dag/browse`, `/dag/node/<name>`,
  `/dag/names`, `/dag/picture`, `/dag/example`, `/classic`.

### Fixed

- Four browser-only bugs in the new page, each found by driving it rather than
  by a status code: an HTML entity rendered as four literal characters, a
  picture that never redrew after a mutation (its effect watched the query and
  the focus, and a `put` changes neither), an unreadable whole-store
  thumbnail, and a menu that opened on an empty line so that pressing Enter
  inserted a command instead of doing nothing.

## [0.16.0] — 2026-08-06

### Added

- **`odag excerpt FILE [CAT…]`** — `export` scoped to a query: writes just
  that answer, keeping the edges among the answers, in any supported format.
  Both halves already existed in `dag.py` (`intersection_dag` is the live
  *view*, `copy_subdag` the materialized *excerpt*) and the web surface
  already exposed the query-scoped exports; the CLI had only whole-DAG ones.
  Query terms are deliberately **not** added as nodes — unlike the web
  *picture*, which may invent one to draw a constraint it then discards — so
  an excerpt stays importable without filing the constraint as knowledge.
  Answers with no parent inside the answer hang under the root, so the
  imported store sees them. With no categories the result is byte-identical
  to `export`.
- **`odag excerpt --context`** — the *sendable* cut: the answer plus the
  categories it hangs from, ancestor-closed, with nothing invented (every node
  and edge is real, root edges included). Measured motivation: merging a plain
  cut into a store that has your upper categories but not the items files them
  at top level, and `get Japan` comes back empty — the dropped edges pointed at
  the query terms, which are the classification. With `--context` the answers
  arrive classified as they were, siblings do not leak, and typed values bring
  their declarations along (a head like `weight` is a real parent of its
  values, hence an ancestor), so the reader recomputes the order. It also makes
  the file *diffable* against the store it came from instead of reading as a
  wholesale deletion of everything outside it.
- **`odag diff OTHER [CAT…]`** — compare this store with another file; `+` is
  theirs, `-` is ours; exits 0 identical / 1 different (grep-shaped, like
  `below`). Two measured design decisions: **claims decide, edges display** (one
  `put` can prune two edges while entailing strictly more — `edges +1 -2` with
  zero claims lost — so a vanished edge is reported only when its claim vanished
  too, settled by `is_below` on the other side), and **parents locate a change**
  (a multi-parent DAG has no single path to root). Claim cascades (a leaf twelve
  levels down is +13 claims) are a count on the summary line, which goes to
  stderr like the display cap's. A trailing category list scopes both sides to
  the set an `excerpt --context` would take. A missing file is refused rather
  than read as an empty store, which a typo would otherwise turn into "your
  whole store was deleted". Deliberately two-way: telling "they deleted it"
  from "you added it after sending" needs the base you sent, which `rs:`/
  `swarm:` stores already record.
- **`odag visualize [CAT…]`** — the drawn twin: with categories it renders
  just that query's answer, with the query *terms* drawn above the answers of
  their own disjunct. That is the deliberate difference from `excerpt`: a
  picture is discarded, so inventing a node to show the constraint costs
  nothing and is the only way to see a term the store has no node for (a
  virtual `weight(..5kg)`); a file that gets imported back must not carry it.
  The shaping moved out of the web app into `ontodag.viz.query_picture`, so
  the CLI and the web query image cannot drift into drawing different
  pictures of one answer.
- **`odag diff --additions PATH`** — the other side's additions as an ordinary
  store file that `merge` applies, so you can mail the changes instead of the
  cut. Merging the fragment was measured to reach the **byte-identical root** to
  merging the whole store, which is why there is no `odag patch`: the additive
  half of a patch *is* a merge, so it needs no new mechanism, only a smaller
  file. The name is `--additions`, never `--patch`, because removals cannot be
  in one and never will be — a removal is lossy (`remove X` reattaches X's
  children to X's parents; re-adding X does not restore them) and does not
  commute with a concurrent addition (`remove`-then-`add` fails outright,
  `add`-then-`remove` silently yields a different graph), so a file whose effect
  depends on when it is applied cannot be a fold. When a comparison contains
  removals, the command says how many it left out rather than shipping a
  fragment that looks like the whole change. Removals belong to a base-pinned
  three-way apply and travel as attributed retractions (PROVENANCE.md).
- **Surface-parity pass** — an audit of every feature against every interface,
  filling the gaps that had no reason:
  - **`odag overlapping TERM`** and **`GET /dag/overlapping?term=…`** — the
    might-satisfy mode (contract **G6**) was reachable only from Python and MCP,
    so a documented guarantee was invisible from the two surfaces most people
    use.
  - **`odag --as-of ROOT`** — reads a past version instead of the current one,
    accepting any unambiguous prefix `odag history` prints (it shows twelve
    characters, so demanding sixty-four would make the feature unusable with the
    only thing that lists roots). Read-only, with an error naming `undo`/`redo`
    as the way to actually move the store. `history` listed versions and gave no
    way to look at one; now it does.
  - **`POST /dag/prelude`** and **`GET/POST /dag/pack`**, plus **Declare
    dimensions** and a pack list in the browser — the real usability bug of the
    set: without declarations, typed values are refused on the web surface
    entirely, and the only way to declare them through the API was to
    hand-create the three declaration nodes (which is what the test suite did).
  - **`GET /dag/canon`** and a **Canon** control in the page — "what would this
    spelling store?", worth most on the one surface that deliberately displays
    canonical names.
  - **A Below? control** in the page for the `/dag/below` endpoint it already had.
  The absences that remain are reasons, now written down in the guide's surface
  matrix (§1.1): MCP has no move/cone-delete (each retraction owes a signed
  record), no files or pictures (agents get answers with a root); the web app has
  no history/as-of/certificates because its DAG is per-session server memory with
  no store and no root; `diff` has no web surface because the second store has to
  come from somewhere; and the CLI has no provenance or certificates because
  signing needs a key with an identity. One honest wart is recorded rather than
  fixed: the query workload log exists only in the web app, i.e. on the surface
  least used for real work.
- **`odag history`, `odag status`, `odag undo`, `odag redo`, and a `-m` label**
  — version history for stores that keep it (`rs:` and `swarm:`), on
  recordstore 0.20's timeline. A root is the whole state, so undo *points* at a
  past version rather than replaying a diff: nothing is recovered and nothing is
  rewritten, the state you left stays listed and readable, and `redo` comes
  forward again. `undo --dry-run` says what it would change, counted with
  `ontodag.compare` over the two roots. `-m MESSAGE` is a pre-command flag
  labelling whatever state the run commits — recorded in the timeline, never in
  the root, so equal content still commits to equal roots. A `.od` file answers
  `history` by naming the store specs that keep one (it holds a single state);
  a command that changes nothing does not become a version; and on a published
  `swarm:` store an undo republishes the older head, so followers see it too
  (verified against a live node) — because publication normally rides a
  confirmation event and moving a head backwards produces none.
  **An undo is local**: a peer merging afterwards re-adds what it took out, the
  same wall `remove` and `move` have.
- Floor: **`recordstore>=0.20.0`**.
- **`ontodag.compare`** — the diff logic as a library: `compare(ours, theirs,
  queries=None)` returns a `Comparison` with `only_ours`/`only_theirs`,
  `added`/`removed` (claim changes at edge grain, a re-routed edge never reported
  as a deletion), the lazily-computed `entailed_added`/`entailed_removed`
  cascade, and `additions()` — their additions as a DAG that `merge` applies. An
  opt-in consumer of the core like `ontodag.surface` and `ontodag.viz`: it
  imports **nothing**, the DAGs being duck-typed, so it works over an `OntoDAG`,
  an `EagerOntoDAG`, a `SparseOntoDAG` or a read-only `LazyOntoDAG` view of a
  published root. `odag diff` keeps only presentation (line shape, the stderr
  summary, the note about what `--additions` leaves out), and its tests pass
  unchanged, which is the extraction's own proof.
- **`OntoDAG.excerpt(queries, context=False)`, `excerpt_names(...)` and
  `contested(a, b)`** — the excerpt logic and the two-states-at-once query as
  core methods, so Python gets what was CLI-only and the CLI, the web app and
  any other consumer share one implementation rather than three.
- **REST: `PATCH /dag/node`** (reclassify — `{subcategories, to, from}`,
  answering with `retracted` and the `contested` set), **`DELETE /dag/node?cone=1`**
  (the deleting removal, answering with `deleted` and `kept`) and
  **`GET /dag/removal?name=…&cone=1`** (what that delete would take, without
  taking it). PATCH is the verb the API was missing: POST only ever adds a
  category and DELETE removes the item, so a client could not move anything —
  remove-then-post loses whatever was filed underneath.
- **`odag move NAME… --to CAT… [--from CAT…]`** — reclassification, the
  retracting counterpart of `put`. Without it the only way to move something was
  remove-then-put, which loses the subtree: the children reattach to the old
  category and stay there while the item moves on alone. `--from` omitted
  retracts *all* current classifications (so `--to` alone means "under this and
  nothing else"); `--to` omitted is a pure unfiling, and the item becomes
  top-level rather than orphaned. Asserts before retracting, so a cycle or an
  unknown name leaves the store untouched — and because adding the new parent
  can make the old edge redundant, an edge already pruned by reduction counts as
  retracted (moving to a finer category under the same parent would otherwise
  fail). Any placement `put` refuses, `move` refuses too: the dimension guards
  moved into a shared `_check_parametric_placement`, so a forbidden parent set
  cannot be reached by moving into it, and a refused move leaves no new
  vocabulary behind. New core API `OntoDAG.reclassify(names, to, from_=None)`.
  **The contested-set report** is the part worth reading: a move can leave a
  shared item under both the old and the new category — true, since subsumption
  inherits and exclusive status cannot — so it is counted and named on stderr
  rather than hidden, and it is the same answer as `get old new`. Refinement
  (moving to a category *below* the old one) is deliberately not reported.
  `--dry-run` performs the move on a copy, so the preview and its refusals
  cannot drift from the act.
- **`odag remove NAME…`, and `remove --cone`** — two removals, deliberately one
  command with the destructive one behind a word you have to type. The default
  **contracts** (each category goes, its children reattach to its parents) and
  now takes several names: removing a set was measured order-independent over
  random DAGs and every removal order, so it is a function of the set. `--cone`
  **deletes** the categories and whatever only existed under them, per the
  survival rule that makes this well defined in a multi-parent DAG: *a cone
  member is deleted iff the root can no longer reach it*. Deleting `Japan` takes
  an item filed only there and spares one that is also a Flight. Survivors are
  detached, never contracted — contraction would file them under whatever was
  above the deleted node, a claim nobody made. `--dry-run` prints what would go
  and changes nothing; both forms resolve every name before touching anything,
  so an unknown name removes nothing. New core API:
  `OntoDAG.remove_cone(names)` and the pure `OntoDAG.cone_removal_plan(names)`.
  The cone walk is asserted-only, so deleting a typed value's cone does not
  sweep in every finer value the computed order would reach.
  *Implementation note for future work:* the per-ancestor count **delta** that
  `remove` and `add_edge` use does not generalize to deletion — deletion can
  strand a surviving subtree from an ancestor that reached it only through a
  deleted node (assuming −1 per deleted node left 22 of 25 random cases with
  wrong `descendant_count`s). Counts are therefore recomputed for the affected
  ancestors, with the root's taken for free; measured at 1.3–1.5 ms on a
  3,221-node store.
- **`OntoDAG.induced_subdag(names)`** — the third derived-DAG operation:
  `intersection_dag` intersects, `copy_subdag` closes downward, this copies
  exactly the names given (root edges kept where they are real). `excerpt` is
  now one code path over it.

### Fixed

- **The web page has controls for both** — a **Move Item** row (*Move to* /
  *out of*, reporting the contested set in a new notice bar rather than the
  error modal, since news is not failure) and **Delete + Contents**, which
  previews through `GET /dag/removal` and asks for confirmation, listing what it
  would delete *and* what it would keep. Plus a **with context** checkbox on the
  query exports. The query download now carries the query that is on screen
  instead of whatever the session last remembered.
- **A query export from the web app contained the query terms.** The four
  `/dag/query/export*` routes served `session["query_result_dag"]`, which
  `/dag/query/image` sets to the *picture* — the drawn view, with query terms
  invented as nodes so a constraint is visible. Downloading that and importing it
  filed the question as knowledge, and which file you got depended on which
  endpoint you had hit last (the import-query path stored the answer instead).
  They now serve the **excerpt**, from the same core method the CLI uses:
  `?cat=` names the query, `?context=1` gives the sendable form. The rule, now
  in one place: a picture may invent a node because it is discarded; a file may
  not because it is imported.
- **A `swarm:` store published a feed nobody could follow.** Since 0.14.0
  (local-first stores) a fresh machine — or a wiped `~/.ontodag` — opened an
  **empty** store even though the head was in the signed Swarm feed and every
  blob was on Swarm. Publication worked; *discovery* did not:
  `local_first_store` resolves its root from the store directory's `HEAD` or
  journal and never consults the publish pointer. Seeding `HEAD` from the feed
  is not enough either, which is the second half of the bug — swarmfs heals a
  missing blob only for refs the replica already knows (`_blob_roots`), so a
  scorched-earth replica raises `KeyError` on its first read; lazy healing
  recovers evicted blobs, it cannot bootstrap. A store directory with no history
  of its own now **clones** from the published root (feed first, else the legacy
  `NAME.root`) through a Bee-backed store, and canonical addressing verifies the
  clone: replaying the records must commit to the same root, and a mismatch is
  reported. The same flaw silently broke the 0.14 migration path for
  pre-local-first stores; it is fixed by the same clone. Found by running the
  `BEE_API`-gated suite against a live node — which had not been run since the
  local-first change, and whose own helper still read `NAME.root` (updated).
- **`SparseOntoDAG.remove_cone` committed a root that still contained the
  records it had just deleted**, and computed the root's `descendant_count`
  from the *resident* node count. Node deletion now goes through one seam
  (`OntoDAG._forget`), which the sparse writer hooks to stage the store delete —
  so every deleting operation is covered, not just `remove`. The root's count
  uses the one exact delta available (it loses precisely the deleted nodes,
  because the survival rule is defined by reachability from the root). Pinned by
  a 20-seed sparse-vs-eager root-equality sweep.
- **`odag visualize` with no `--out` raised `AttributeError`** (since 0.12.0,
  when `rs:` stores removed `Session.path`). It now names the image after the
  store, for every backend spelling. No test had ever omitted `--out`.

## [0.15.0] — 2026-08-04

### Fixed

- **Transitive reduction is now complete, making stored form — and the
  multi-writer merge — order-independent.** `add_edge` pruned only edges
  from ancestors of the new parent into the new child; an existing edge
  whose only witness path runs *through* the new edge (`p→B` bypassed by
  adding `p→Z` with `Z⇝B`, computed hops included) was kept. Same
  knowledge could therefore hash to two different roots depending on
  insertion order, and two writers syncing each other's roots could land
  on *different* roots whenever the redundancy spanned them (an I7
  violation, verified before the fix). The prune now covers the full
  redundancy rectangle; verified against a brute-force reduction oracle
  over randomized replay orders, plus a seeded two-writer commutativity
  fuzz. All shipped golden roots (prelude, packs) are unchanged. A store
  that carries a bug-era non-reduced shape keeps its bytes (hydration is
  verbatim) and re-canonicalizes under an explicit `ontodag.migrate`
  replay — after this fix, re-filing the same knowledge yields the
  reduced root.
- **`migrate_record_store` crashed on every real store** (it replayed
  the store's own `*` root record back into `put`). Fixed and now
  tested; it is the sanctioned re-canonicalization path above.
- **A peer's concurrent delete no longer silently wins in the store.**
  Saving onto a moved head that deleted a record this session still
  holds used to stage nothing for it — the union (grow-only: a removal
  loses to a concurrent holder, same stance as remove-loses-to-readd)
  kept the node in memory while the committed root lost it. The fold now
  rebases the commit baseline onto the head it commits onto, so the
  surviving copy is re-staged.

### Changed

- **Merging a peer costs the divergence, never the store.**
  `EagerOntoDAG.sync` no longer hydrates the peer's entire root: the
  fold is driven by `RecordStore.diff` between the dag's own lineage and
  the peer's root (`merge_delta`), reading only the records that moved
  plus the ancestor cones the replayed edges touch. Union semantics are
  unchanged. This is the first consumer of recordstore's `diff`.

### Added

- **`SparseOntoDAG.sync`** — the partially-resident multi-writer fold.
  The same diff-driven union, expanding only what it touches, so a
  writer resident on a handful of records can fold a peer's divergence
  into a large store without hydrating it. The store handle must sit at
  the writer's own lineage (folding through a handle rebound to another
  root is refused with a teaching error — that flow belongs to
  `EagerOntoDAG`). Peer payloads survive the fold.

- **`swarm:` stores are local-first** (recordstore 0.19's
  `local_first_store`): commits land in a store directory under
  `~/.ontodag` instantly — the node being down no longer blocks a save —
  and a background syncer pushes them to Swarm and confirms
  peer-to-peer. The store is opened in **transient windows, never
  held**: the hydrated in-memory DAG serves the session, `load()` and
  `save()` each open-and-close (releasing the single-writer lock), so
  odag, a long-lived odag-fs mount, and the MCP server interleave
  freely — brief overlaps retry on `StoreLocked` for up to 5 s, and
  the `odag index` / MCP provenance stores get the same
  window discipline. Saving onto a head another writer moved **folds
  the moved head in with the CRDT DAG merge** (invariant I7 —
  commutative, idempotent union via `EagerOntoDAG.sync`), never
  last-writer-wins and never locking: same-node concurrent edits union
  their parents. The dag tracks `base_root` — the root of its own
  hydrate/commit lineage — and merges only when the head moved past
  it, so replace-shaped flows (`odag import`) still supersede rather
  than merge back what they replaced. `save()` adds a best-effort sync barrier (60 s)
  and prints a note when the commit will sync on a later run instead. With
  a signer the head publishes to the Swarm feed only after network
  confirmation, so the feed never points readers at content the network
  cannot serve yet. Pre-local-first stores migrate automatically: the
  old `NAME.root` head seeds the new store directory's `HEAD` on first
  open, and reads heal lazily from Swarm. The `swarm` extra is now
  `recordstore[swarm-only,local-first-swarm]>=0.19.0`.

## [0.14.1] — 2026-08-04

### Changed

- **Docs**: `docs/recordstore-interface.md` is now only the consumer-side
  view — recordstore (0.18.2+) and swarmfs (0.7.1+) ship their own
  authoritative `docs/REFERENCE.md`, each pinned against its code by a
  `tests/test_reference.py` (the pattern this repo's REFERENCE.md
  started), so the full-API half of the manual-sync burden is retired.
  The doc index, REFERENCE.md's install section, and CLAUDE.md point
  upstream accordingly. No code change.

## [0.14.0] — 2026-08-03

### Fixed

- **`odag help` works with the node down.** The store now opens lazily — on
  the first command that touches it, under the usual one-line error contract
  — instead of at startup. Before this, a configured `swarm:` store with an
  unreachable node made *every* invocation fail, including `odag help` (what
  you type to find the way out) and `odag set store <local>` (the way out
  itself). `set store` still validates eagerly at set time, and a failed
  switch still leaves the session on its old store. The help text also now
  ends with the documentation URL.

## [0.13.0] — 2026-08-03

### Added

- **A Reference Manual, and a documentation map.** `docs/REFERENCE.md` is the
  compact lookup side of the docs (every command, setting, store spec, kind,
  REST endpoint, MCP tool, extra and pack, definition-first) — and its tables
  are **pinned to the code** by `tests/test_reference.py`, so a feature that
  isn't referenced fails the suite (the pin caught its first omission,
  `get_by_dag`, on its first run). The User Guide stays the tutorial and
  drops the tables it had absorbed. `docs/README.md` maps every document's
  single job, and the discussion drafts and direction papers (ROADMAP,
  BINDING, EVOLUTION, PACKS, SURFACE_LAYER, DATABASE_DIRECTION, and friends)
  moved to **`docs/plans/`** — nothing in that folder is shipped.

- **The count kind (registry 4.1, prelude v3).** A fifth dimension kind,
  `count-dimension`: whole numbers ≥ 1 of discrete things — `count(3)`,
  `count(2..)` ("at least two"), `count(2dz)` (= 24). Three teaching
  refusals: `count(0)` (a zero multiplicity is an absence claim, which an
  open-world store cannot assert), fractions (continuous stuff has
  dimensional heads), and unit-bearing values. The floor is semantic:
  `count(..5) ⊑ count(1..)` is a theorem, and `count(1..)` coincides with
  the coordinate being absent. The prelude declares the kind and an
  everyday `count` head (v3, golden root re-pinned). Registry minor 4.0 →
  4.1: additive, interoperates with 4.0 stores; counts share linear's
  space tag so a bare-number linear head can be re-declared under the
  count kind without a stored name changing. UNITS.md §11 is the design
  record; the multiplicity use case (bouquets: 2 red roses as
  `part`-style lines) is BINDING.md §5.

- **Ranges as honest uncertainty — documented.** A stored range is a claim
  about bounds, and the machinery composes correctly around that reading:
  `is_below` answers certain matches fail-closed, `get_overlapping` answers
  possible ones, narrowing to the exact value later prunes the range edge
  automatically while the old claim stays entailed, and a "correction"
  outside the stated bounds refuses (vagueness is repairable by precision;
  wrongness only by deliberate removal). New guide section with executed
  snippets, including the two limits: ranges are bounds, never probability,
  and overlapping same-head claims are not auto-combined (assert the meet
  yourself).

- **Help getting a node.** A "Getting a node" table in the User Guide §5.1 —
  Swarm Desktop, Bee on its own, or Freedom Browser's bundled node — and `odag
  swarm` now points at the same three. Freedom runs **Ant** (`antd`,
  Bee-compatible) on port **11633**, so both places name
  `odag set bee_api http://127.0.0.1:11633`: a node that is running while
  `odag` reports nothing at Bee's default 1633 is the one failure that costs
  real time. OntoDAG against Ant is untested and the guide says so.

### Changed

- **`ontodag[all]` now means all** — it installs `swarm` and `web` alongside
  `viz`, `owl` and `store`. It previously covered three of the five, which left
  the one extra this project is most about as the one `[all]` did not deliver.
  The narrow extras are unchanged, the base install stays lean, and `[test]`
  still deliberately excludes `swarm` so CI keeps proving the suite passes when
  Swarm is absent.

## [0.12.0] — 2026-08-03

Signing keys you do not have to handle. `odag set bee_signer generate` makes one
and stores it without ever showing it to you, and the two ways the old path
leaked a key — a world-readable config file, and `odag set` echoing it in full —
are closed.

### Added

- **`odag set bee_signer generate`** — makes a signing key, stores it, and never
  shows it to you. The alternative was telling people to type
  `odag set bee_signer "$(python3 -c 'import secrets; …')"`, which is hostile,
  platform-dependent (a stock Windows has no `openssl`, the usual suggestion),
  and easy to get subtly wrong: a stray character on a paste gives a
  65-character string. `generate` cannot collide with a real value, since a
  signer is always 64 hex characters. It reports the key's last four characters
  and where it went **on stderr** — `set` is silent on success by convention,
  but a secret you will never be shown again is the one case where silence
  stops you doing the necessary thing, which is backing it up.

  Generating over an existing key is **refused** unless `--force`: the feed's
  address derives from the key, so replacing it strands everyone following the
  old feed at the last root published there, irreversibly if the old key was not
  backed up. That is not something to do as a side effect of a command that
  looks like it sets a preference. It also warns when `BEE_SIGNER` is set in the
  environment, since that outranks the config file and the new key would
  otherwise silently not take effect.

  User Guide §8 now documents key creation, with `generate` as the whole
  procedure and the same three lines on every platform.

### Changed

- **A `bee_signer` you supply by hand is checked when you set it**, not at the
  next command that opens the store — the principle `set` already applied to
  `limit`, extended to the setting where a mistake is least visible. 64 hex
  characters, `0x` prefix optional; anything else is refused with a message
  pointing at `generate`. **Mildly breaking**: a value that is not a well-formed
  key used to be stored happily and fail later, so a script storing junk now
  fails at the point it stores it.

### Fixed

- **The config file is written owner-only, and an existing one is repaired.**
  `~/.ontodag/config` can hold `bee_signer` — a secp256k1 private key that can
  publish a new root to your feed, i.e. change what everyone following your
  ontology sees — and it was written with default permissions, which under a
  typical umask left that key group- and world-readable. It is now created
  `0600` (via `O_CREAT`'s mode, so there is no window where it exists looser),
  and `chmod`ed on every write, which is what repairs a config written by an
  earlier version — the case that matters, since by then the key is already on
  disk. New home directories are created `0700`.
- **`odag set` no longer prints the signer key.** It is the routine "what is
  configured?" command, so what it echoes ends up in scrollback, screen shares
  and captured output — and it printed the full 64-character key, both in the
  all-settings listing and when asked for `bee_signer` alone. Secrets now
  display as `<hidden, ends 1234>`: enough to confirm one is set and to tell two
  apart, without the value. Marked per-setting (`secret=True`) rather than by
  name-matching, so a future credential inherits the behaviour. Display-only —
  the config file remains the place to read the real value from, deliberately
  not a display command.
- **The test suite no longer fails when `BEE_API` is exported.**
  `TestSetCommand` wrote `bee_api` to the config and asserted on reading it
  back, but settings resolve flag > environment > config > default, so an
  exported `BEE_API` correctly won and the assertion was reading the wrong
  layer. Since the User Guide's setup step tells you to export exactly that
  variable, the suite went red for anyone who had followed the instructions —
  and CI never saw it, having no such variable. The class now owns its
  environment in `setUp`/`tearDown`, as the neighbouring swarm classes already
  did.

## [0.11.0] — 2026-08-03

The install-and-try-it release. `pip install ontodag` no longer pulls 31 MB of
compiled extensions and Java reasoners it never invokes, `rs:PATH` gives the
canonical roots and snapshots on an ordinary directory with no node at all, and
`odag swarm` walks the Swarm setup in dependency order when you do want one.
Plus the native `.od` format learning to carry node metadata, which it should
always have done — without it the text format could not represent a DAG that
the recordstore backend can.

### Added

- **`rs:PATH` — a content-addressed store on ordinary disk.** The rung that
  was missing between a text file and Swarm. Canonical roots, immutable
  snapshots, `is_below` certificates and multi-writer `sync` were all
  reachable only through a Bee node, so seeing what OntoDAG is *for* meant
  first funding a wallet and buying postage. The same semantics now run on
  a directory, which makes `swarm:NAME` a change of backend rather than a
  new concept. `odag index` accepts it too.
- **`odag swarm`** — walks the Swarm setup in dependency order (extra
  installed → node reachable → healthy → chain synced → wallet funded →
  usable postage batch) and stops at the first failure with the command
  that fixes it, including the two waits nobody expects: a fresh node needs
  ~8 minutes before its chainstate answers, and a bought batch needs ~70
  seconds before it is usable. Uses only the standard library, so it still
  runs when the swarm extra is the missing piece. When the answer is "not
  today", it points at `rs:PATH` instead.
- **`ontodag.browser`** — `JsBytesStore`, `JsFeedPointer` and
  `LocalStorageBytesStore`: the four methods recordstore needs, implemented
  over a JavaScript bridge, so OntoDAG can run in Pyodide against Swarm
  through bee-js without a fork. **Written, not yet run in a browser** —
  the logic is tested against a fake bridge (including that a
  JS-backed store computes the same canonical root as an on-disk one),
  but no Pyodide or bee-js has touched it. The module docstring records
  the one real obstacle: `BytesStore` is synchronous and every browser
  network API is not, so the caller supplies a bridge — a web worker with
  `Atomics.wait`, or JSPI's `run_sync`. Implementation record and
  sequencing: `docs/plans/BROWSER.md`.
- **`ontodag[viz]`, `[owl]`, `[all]` extras** — see Changed.
- **A name-consumer corpus** (`tests/test_name_consumers.py`). One list of
  hazardous names — spaces, `+ & # | , : " \`, unicode, a leading dash —
  plus the canonical names the system generates itself, pushed through
  every surface a name flows out through: DOT (source *and* a real
  `dot` render), the native store, OWL, Manchester, the surface renderer,
  and REST/URL. The 0.10.1 post-mortem's conclusion in executable form: a
  change to the canonical-name grammar is a cross-cutting change, and the
  fan-out needs to be written down somewhere that fails.
- **The publish workflow works again.** `.github/workflows/publish.yml`
  fires on `v*` tags but had not run since v0.7.0, and would have
  red-failed on any version already uploaded by hand. It now has
  `skip-existing`, plus three things it never had: a check that the tag
  matches `pyproject`'s version (otherwise a `v0.10.2` tag quietly
  publishes 0.10.1, and PyPI never gives a version back), a smoke test of
  the built wheel before upload, and a job that re-runs the smoke test
  against what PyPI actually serves afterwards. Tagging is the preferred
  release path again.
- **A release smoke script** (`scripts/release_smoke.py`). Installs the
  built wheel — or a published version, with `--pypi VERSION` — into a
  throwaway virtualenv and drives `odag` as a new user would: prelude,
  typed values, query, computed containment, the empty query, the cap,
  `canon`, **visualize**, export and re-import. Run it before publishing;
  run it again after, against PyPI. It fails on the published 0.10.0,
  which is the point.

### Changed

- **The base install has no third-party dependencies.** `pip install
  ontodag` previously pulled 31 MB — `owlready2` alone is 28 MB plus a
  compiled extension and two bundled Java OWL reasoners that OntoDAG never
  invokes — to deliver a 648 KB package that used none of it. Worse,
  owlready2 ships sdist-only, so installing OntoDAG required a C toolchain
  and could not work under Pyodide at all, where micropip cannot build
  sdists. That single line blocked the in-browser story the roadmap
  describes.

  `graphviz`/`Pillow` are now the **`viz`** extra and `owlready2` the
  **`owl`** extra, with **`all`** for both; `web` and `swarm` are unchanged
  in spirit and pull what they need.

  `recordstore` stays a base dependency, and the criterion it passes is
  worth stating: 184 KB, pure Python, no compiled extension, no
  dependencies of its own. It costs nothing an embedded or browser target
  cares about, and it is what makes canonical roots, snapshots,
  certificates and `odag-mcp` work on a plain install instead of hiding
  behind a flag. A dependency that changes what the package *is* by
  default earns its place; one that adds 28 MB of Java reasoners for a
  file format does not.

  **This is mildly breaking**: code doing `pip install ontodag` and then
  using OWL, rendering or a concrete record store now needs the matching
  extra. Each of those paths raises an error naming the extra to install
  rather than a `ModuleNotFoundError` naming a package — including
  `odag-mcp`, which needs `[store]` even against a *file* store, because
  every answer it gives cites a root and a text file has none.

  What still works with nothing installed is more than it sounds: the DAG,
  the CLI, typed values and their arithmetic, and a **persistent** store —
  the native `.od` file is canonical line-oriented text, so a bare install
  is not an in-memory toy.
- **`OntoDAGVisualizer` moved from `ontodag.dag` to `ontodag.viz`.**
  Rendering is an optional consumer of a DAG, not part of one, and keeping
  it in the core module is what made the core look like it needed a
  renderer. `from ontodag.dag import OntoDAGVisualizer` still works — the
  old module forwards it — and `ontodag.OntoDAGVisualizer` is unchanged.

### Fixed

- **The native `.od` store persists node metadata.** It did not, and dropped
  it on save with no warning and no error, so the text format could not
  represent a DAG that the recordstore backend can: `_record_for` puts `meta`
  into the record and therefore into the canonical root, while `_save_native`
  wrote names and edges only. The measurable consequence was that **a
  save-and-load changed the root** — the same knowledge hashing to two
  different values depending on which backend it travelled through — and any
  consumer keeping data in metadata lost it silently. ontodag-fs is one: it
  marks objects with `metadata["object"]` and carries display filenames in
  `metadata["label"]`, so browsing a file store showed no files at all, and
  because empty extents also suppress the concept directories, a store with a
  hundred objects in it presented as an empty one.

  Metadata now rides on a `#:meta <name> <json>` line per annotated node.
  Riding on a *comment* is what makes the extension safe in both directions:
  every already-released reader skips `#` lines, so it reads a
  metadata-bearing file exactly as before — edges only, nothing corrupted —
  whereas putting the annotation on the node's own line would have older
  readers take the JSON for a list of parent names and invent nodes from it.
  The edge grammar is unchanged, so the header stays `v1` and metadata is
  optional enrichment rather than a new version. Values are JSON with sorted
  keys, so the file stays byte-stable for diffing, and JSON escaping is what
  lets a display label contain a newline without splitting the record — the
  one hazard a metadata value has that a node name does not. A malformed
  annotation now raises with the file and line rather than being skipped;
  silently ignoring it would be the same data loss in a new place.
  `tests/test_cli.py::TestNativeStoreMetadata` covers the round trip,
  canonicality, both compatibility directions, and the root-preservation
  property; the name-consumer corpus now runs its whole hazard list through
  metadata values as well as node names.

  Not fixed here: `payload` is persisted in records too and the text format
  still drops it. It lives on `EagerOntoDAG`, not on the node, so a plain
  `OntoDAG` has none to write — worth a separate pass rather than a partial
  one alongside this.
- **`odag swarm` no longer reports a healthy node as unreachable.** The
  reachability probe asked for `/` and parsed the reply as JSON, but Bee serves
  its root as `text/plain` ("Ethereum Swarm Bee"), so a working node raised
  `JSONDecodeError` and was reported as "nothing answering at …". Since the
  walk stops at the first failure, that ended the diagnosis and advised
  starting a node that was already running — the one thing a diagnostic must
  never do. Reachability is now asked of `/health`, which answers JSON and
  whose 200 proves reachability anyway, so two checks collapse into one honest
  one. Caught only because the fix landed in the same session as a live node:
  the regression test drives a real socket serving `text/plain` at `/`, since
  anything that stubs the fetch helper shares the assumption that was wrong.
- **The native store reads and writes UTF-8 explicitly** rather than relying
  on the platform's default encoding, which made a store containing a
  non-ASCII name unloadable on any system whose default is not UTF-8 — the
  Windows tier the platform matrix claims core support for.
- **OWL export refuses names it cannot carry instead of writing a corrupt
  file.** A node name becomes the class IRI, written straight into an XML
  attribute, so a `"` in a name closed the attribute early and produced a
  file that was not well-formed XML — the export reported success and the
  damage surfaced only when something read it back. `"` is illegal in an
  IRI, so there is nothing to escape; the export now names the offending
  entries and points at Manchester or the native format, which carry any
  name. Found by the corpus above on its first run.

### Notes

- Registry unchanged at **4.0**; no migration.
- The base-install change is **mildly breaking**: code that did
  `pip install ontodag` and then used OWL, rendering, or a concrete record
  store now needs `[owl]`, `[viz]` or `[store]`. Each of those paths raises an
  error naming the extra rather than a bare `ModuleNotFoundError`.
- `.od` stores written by this version carry `#:meta` lines. Older readers skip
  them as comments and see the same edges they always did, so the files stay
  readable by 0.10.x — without the metadata, exactly as before.

## [0.10.1] — 2026-08-02

A bug-fix release. **0.10.0 could not draw any DAG containing a typed
date** — the one published release with the fault, though it had been in
the code since calendar dimensions landed in 0.8.0 (never published).

### Fixed

- **Visualization of parametric time values.** Canonical names like
  `time(2026-08-15T00:00:00Z..2026-08-15T23:59:59Z)` were used as DOT node
  *identifiers*, where `:` is the port separator; the graphviz package's
  quoting split them and the render died with a syntax error. So
  `odag visualize`, `OntoDAGVisualizer.generate_image`, and the DOT and
  LaTeX exports all failed on any store holding a date. Names now live in
  labels and identifiers are synthetic (`n0`, `n1`, …), which makes every
  name renderable whatever a future canonical form contains rather than
  fixing this one character. Ids follow the DAG's deterministic iteration
  order, so DOT output stays diffable. Linear dimensions (`weight(3kg)`)
  were never affected — timestamps are the only canonical names with a
  colon in them.
- **The web app** (not shipped in the wheel; affects checkouts): session
  state is created on demand, so the REST API works without a browser
  having loaded the page first; `/market` no longer 500s in a session that
  used the main page; the query picture is built from `get()` instead of a
  name-intersection, so virtual parametric terms are no longer silently
  dropped from it (`Japan,weight(..5kg)` used to draw a picture that
  contradicted its own result list) and `|` union is drawn as two
  branches; the UI URL-encodes query terms, so a name containing `+`, `&`
  or `#` queries what you typed.

### Added

- **The empty query is the universe.** `get([])` returns everything rather
  than raising: an intersection of no cones is unconstrained. `odag get`,
  `odag list` and `odag get '*'` are now one code path, and the REST and
  MCP query surfaces agree. A dangling `or` remains an error.
- **`odag count [CAT...]`** — the same queries as one number, never
  capped.
- **A terminal display cap.** Results stop at 50 lines when stdout is a
  terminal, with the withheld count on stderr; pipes are never capped, so
  `odag get | wc -l` still counts everything. `-n N` / `-n 0` override.
  MCP deliberately differs: no default cap, an explicit `limit`, and a
  `truncated` flag beside a `count` that always reports the complete size.
- **One settings table.** All six settings (`store`, `limit`, `render`,
  `bee_api`, `bee_batch`, `bee_signer`) resolve by one rule — flag >
  environment > config file > default — where three regimes existed
  before. `auto` is a real value meaning "decide from the tty", and bad
  values are refused at `set` time.

### Notes

- Registry unchanged at **4.0**; no migration.
- First test coverage of any rendering endpoint (`TestPicturesAndExports`,
  `TestVisualizerRendersEveryName`, `TestQueryPictureAgreesWithTheAnswer`)
  — the absence of it is why the DOT bug survived a release.

## [0.10.0] — 2026-08-01

The agents-first release, part 2 (writes + vocabulary), plus the full unit
system. **Registry 4.0** (see migration notes below).

### Added

- **Provenance store** (`ontodag.provenance`): signed, content-addressed
  assertion/retraction/endorsement/binding records at claim grain
  (subjects are claims like `sub ⊑ sup`, not edges), in a sibling store
  beside the knowledge — attribution never contaminates the canonical
  root. Per-writer stores fold with a conflict-free `union`.
- **MCP write surface** (`odag-mcp --write`): `propose_put`/`put`,
  `propose_remove`/`remove` with compare-and-confirm proposal tokens
  (canonical echo of what will be stored, refused if the store moved),
  every accepted write emitting signed provenance records; `endorse`/
  `retract` speech acts; `review` — a claim's full audit view with
  signature verification and reader-side trust policy ("claims merge,
  acceptance is policy").
- **The standard prelude** (`odag prelude`, `ontodag.prelude`): the
  everyday dimension declarations (weight, length, duration, time, geo,
  size, area, volume, speed, pressure, temperature, energy) adopted by
  explicit idempotent merge; golden-root pinned.
- **The full unit system** (registry 3.0→3.1, docs/UNITS.md): canonical
  values are reduced rationals of the SI coherent anchor — `weight(3kg)`,
  `weight(1/2kg)`, the shaku's `length(10/33m)` — nothing rounds, nothing
  is refused for precision; ~35 measurement families, 247 built-in
  suffixes (SI, customary incl. psi/oz/gal, digital incl. TiB/Gbps/FLOPS);
  psi↔bar in one lattice. `ontodag.migrate` replays older stores onto the
  new canonical names.
- **Graph-declared units** (registry 3.2): `unit(firkin=9igal)` /
  `unit-family(NAME)` declaration nodes under `unit-declaration` —
  vocabulary is data that merges and travels with the store; conflicts
  and unresolvable definitions refuse loudly.
- **Unit packs** (`odag pack`, `ontodag.packs`): shipped vocabularies
  adopted by merge, golden-root pinned — `crypto-core` (BTC/ETH/BZZ/xBZZ/
  DAI/xDAI + sat/Gwei/wei/PLUR), `crypto-majors` (top-20 coins with
  chain-canonical denominations), `stablecoins` (incl. LUSD),
  `fiat-iso4217` (~150 national currencies). Each currency is its own
  family: exchange rates, pegs and bridges are never arithmetic
  (BZZ vs xBZZ refuses). The built-in table holds only what physics
  fixes; everything market-shaped is a pack.
- **Affine temperatures** (registry 4.0): `24C`, `-40F`, `0C..100C` parse
  exactly onto the still-canonical kelvin scale; `-40C` and `-40F` are
  one stored name; below absolute zero refuses. Bare `C`/`F` mean
  Celsius/Fahrenheit context-free; `degC`/`degF` are input aliases;
  rendering emits `C`/`F`.
- **Pack-aware teaching errors**: `price(5USD)` before adoption refuses
  with the exact remedy (`odag pack fiat-iso4217`), for value parsing and
  declaration bases alike.
- `docs/UNIT_TABLE.md`: the generated full listing of built-in suffixes
  and pack contents. `docs/PROVENANCE.md`, `docs/plans/PACKS.md`,
  `docs/UNITS.md` design records; User Guide Quick Start.

### Changed

- **Registry major: 3.x → 4.0.** Two canonical anchors changed — the bare
  coulomb and farad are now spelled `coulomb`/`farad` (all prefixed forms
  `mC`/`uF`/`mAh`… unchanged) — and bare `C`/`F` changed meaning to the
  temperatures. Registry-3 stores carrying bare-`C`/`F` values must
  rewrite them to `coulomb`/`farad` spellings before an `ontodag.migrate`
  replay. Registry 3.0 itself renamed the canonical spellings of
  weight/length-class values (`weight(3000000mg)` → `weight(3kg)`);
  `ontodag.migrate` handles that replay.

## [0.9.0] — 2026-08-01 (never published to PyPI; first shipped in 0.10.0)

The agents-first release, part 1 (the trustless read stack).

### Added

- **The contract** (`docs/CONTRACT.md`, v0.1): the written guarantees
  G1–G6 any program may rely on (canonical roots, merge monotonicity,
  determinism, fail-closed `is_below`, convergence, `get_overlapping`
  recall-completeness) with the as-of/root-pinning clause; enforced by
  `tests/test_contract.py`; `ontodag.CONTRACT_VERSION`.
- **Readable output** (`ontodag.surface`): rendering as a pure function
  of the canonical name (`weight(3kg)`, `time(2026)`), the round-trip law
  `elaborate(render(t)) == t`, `odag canon TERM`; CLI pipe rule — output
  is canonical whenever stdout is not a terminal, so `odag get | odag`
  round-trips (`--raw`/`--render` to override).
- **MCP agent surface** (`odag-mcp`, `ontodag.mcp`): stdlib-only MCP
  stdio server — `about`, `query`, `is_below`, `overlapping`, `describe`,
  `canon`; every answer cites its root + contract version; canonical echo
  throughout; `as_of` time travel via snapshot roots.
- **Verifiable `is_below` certificates** (`ontodag.certificates`):
  `prove_below`/`verify_below` — re-execution over authenticated
  fragments; verification needs only the certificate and the 64-hex root,
  no store access, both polarities provable; live on the MCP surface as
  `certify: true`.

### Changed

- recordstore floor raised to **>=0.16.0** (`prove`/`verify_proof`).

## [0.8.0] — 2026-08-01 (never published to PyPI; first shipped in 0.10.0)

### Added

- **`calendar-dimension`**: `time(2026)` means the year, `time(2026-08)`
  the month — reduced precision denotes the whole period, subsumption by
  arithmetic with no stored edges.
- `odag index`: publish cone summaries from the CLI; web stats endpoint.
- `is_below` streams the virtual-bound climb (early exit both ways).

### Changed

- CLI store-open failures obey the error contract (a stopped Bee node
  names the API URL and both escapes, never a traceback; no silent
  fallback between stores).
- Deterministic `topological_sort` (sorted iteration): `odag show` and
  OWL/Manchester exports are byte-stable across runs.
- recordstore floor raised to >=0.14.0; the `swarm` extra declares
  `recordstore[bee,feeds,stamps]` so `batch=auto` works on clean installs.

## [0.7.0] — 2026-07-31

### Added

- **`is_below sub sup`** (CLI `below`/`?`, REST `/dag/below`): Boolean
  fits-within — answered by an upward walk, reflexive, fail-closed on
  unknown terms, decidable from names alone for parametric terms.

## [0.6.0] — 2026-07-31

### Added

- **`SparseOntoDAG`**: the partially-resident writer — full mutation
  semantics over a store fragment, commits staged from a resident-set
  diff (a `put` against a 447-record store costs ~7 fetches).
- **Union queries**: `get_any` (CLI `get A or B`, REST `|`).

## [0.5.0] — 2026-07-31

### Added

- **Multi-writer sync**: `EagerOntoDAG.sync(other_root)` — graph-level
  renormalization implementing the CRDT merge rule; replicas converge to
  byte-identical roots under any gossip order.
- **Published cone summaries** (`ontodag.cones`): a separate index store
  a thin `LazyOntoDAG` reader uses to answer broad queries in a handful
  of fetches (375 → 6 on the benchmark fixture).
- **Signed-feed roots**: `set store swarm:NAME` + a configured signer
  puts the latest ontology root in a signed Swarm feed — a followable,
  publishable address.

## [0.4.0] — 2026-07-30

### Added

- **Parametric dimensions (dimension lattices)**: values like
  `weight(3kg)` and ranges like `weight(..5kg)` are ordinary categories
  whose order is *computed* from the canonical name (containment of
  denotations, exact arithmetic) — never materialized as edges. Kinds:
  `linear-dimension`, `prefix-dimension` (geohash-style codes),
  `dominance-dimension` (does-it-fit tuples). `get_overlapping` for
  possibly-satisfies queries. Design record: `docs/DIMENSIONS.md`.

## [0.3.1] — 2026-07-28

Metadata-only release.

## [0.3.0] — 2026-07-28

### Added

- `merge_published()`: settle "do I already have this?" by root
  comparison before fetching.
- CI: test workflow, publish-on-tag workflow gated on the suite,
  LICENSE, README badges.

### Changed

- recordstore floor raised to >=0.12 (the CLI signer path calls
  `swarm_store()`); the `[swarm]` extra correctly pulls `swarm-bee`.

## [0.2.0] — 2026-07-25

### Added

- **`LazyOntoDAG`**: read-only on-demand reader — querying a published
  store costs the query, not the store (bounded fetches, memoized cones).
- Batched hydration through `RecordStore.items()`.

## [0.1.0] — 2026-07-25

First PyPI release.

### Added

- The `ontodag` package: `OntoDAG` (multi-parent category lattice in
  transitively reduced canonical form; `put`/`get`/`remove`/`merge`;
  invariants I1–I7 under test), the `odag` CLI (Unix-style; native text
  store, OWL/Manchester import/export, `swarm:NAME` backends),
  `EagerOntoDAG` persistence over recordstore (canonical roots:
  same knowledge, one root, any history), Graphviz/DOT/LaTeX export,
  and the Flask web app.
