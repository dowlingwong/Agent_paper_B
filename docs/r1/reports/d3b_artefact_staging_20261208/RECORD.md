# D.3b frozen artefact tree staged on Ada — PASS

**Task ID.** `compute/20261208-01` (D.3b first priority), card section
"Smoke blocker acknowledged (8 Dec 17:20) — correct STOP, thank you for not
fabricating a receipt": stage the frozen Run II `artefacts/` subtree to Ada,
copy host-to-host, and publish a staging receipt with paths, SHA-256 list and
rehash PASS. No GPU work.
**Base.** `origin/main` `8afef3177f97662e85eb6d605410b38def6cecc6` (freeze
confirmation and D.3b deployment binding). Queue read at start:
`origin/coord/coordinator` `14927a59158cbd0b51a8b5a80d955ba50e6ba016`
("official D.3b smoke driver carded; artefact staging"). Report parent:
`origin/coord/compute` `50ee5ee924e2b12f794928d7e251c431a8d976b3`.
**Delivery branch.** `compute-20261208-d3b-staging` (docs-only; parent
`8afef317`).

## Result (five lines)

- **PASS.** The frozen Run II `artefacts/` tree is staged on Ada at
  `/data1/zli538/paperb_arms_frozen_20261208/artefacts`: **203 files,
  1,420,488,049 bytes of file content** (`du -sb` 1,421,090,161, the
  difference being 147 directory entries), in the record's layout (`docs/`,
  `arms_t1_20261206/`, `a5-predict-only/`, `out/`).
- **The staged tree is byte-for-byte identical to the deepthought source
  tree for all 203 files.** Both sides produce the same 203-line `sha256sum`
  manifest (`STAGE`/`DT` manifest SHA-256
  `6d1fc09314a78de7ac84a342a260e87c0b686232c7c39f0d4e82ab4bc237d42a`);
  `diff` reports zero differences. The source has 14 empty `.stage*` scratch
  directories that are not replicated; they contain no files or hashes.
- **Every frozen binding rehashes on Ada:** `STATIC.sha256` 40/40 OK, the
  arms-frozen record's 79 file/tree checks 79/79 OK, and the 13 A5
  checkpoint trees plus 13 calibration files staged from Ada's existing P.4
  `out/` tree at `/data1/zli538/paperb_p4_phase2_20261206/out` 26/26 OK
  against record `4818c70b…`.
- **No GPU, lease or campaign was requested or used. No test label,
  evaluation value, private prediction vector, G.5 label or sealed data was
  read or disclosed.** The staging streamed and hashed the already-published
  `a5-predict-only` prediction tables; only their paths and SHA-256 digests
  appear in this receipt, and the files stay in the private Ada root. A
  post-staging `nvidia-smi` capture (`captures/gpu-state-post.txt`) shows Ada
  cards 0–7 at 5 MiB / 0 % with no compute applications; the pre-run check is
  in report 107.
- **Route disclosed:** direct `deepthought → Ada` SSH is available at the TCP
  level (`ucrtasl.etp.kit.edu:22`, 129.13.101.12) but the `dwong` key is not
  authorised on Ada (`Permission denied (publickey,...)` at 16:07:06Z).
  The three metadata subtrees were therefore streamed
  `deepthought tar | ssh | Ada tar` as an **in-memory relay** through the
  worker shell: no bytes were stored on the Mac and no git transport was
  used. The 13 A5 checkpoint trees and calibrations were staged from Ada's
  existing P.4 `out/` tree (the card states A5 is already on Ada) and
  rehashed against the frozen record.

## Evidence and hashes

| Item | Value |
|---|---|
| source host/path | deepthought `/ceph/dwong/paperb_arms_frozen_20261208/artefacts` |
| target host/path | `ucrtasl` `/data1/zli538/paperb_arms_frozen_20261208/artefacts` |
| staged files / content bytes | 203 / 1,420,488,049 (`du -sb` 1,421,090,161 including 147 directories); `captures/bytes.txt` |
| top-level sizes | `docs` 484K, `arms_t1_20261206` 11M, `a5-predict-only` 18M, `out` 1.3G |
| arms-frozen record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| static manifest | `docs/r1/proposals/arms_frozen_assembly_20261208/STATIC.sha256`, sha256 `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| deployment draft | `docs/r1/proposals/d3b_launch_prep_20261208/deployment.draft.json`, sha256 `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| staged-tree manifest (`STAGE_SHA256SUMS`) | sha256 `6d1fc09314a78de7ac84a342a260e87c0b686232c7c39f0d4e82ab4bc237d42a` (203 entries) |
| source-tree manifest (`DT_SHA256SUMS`) | sha256 `6d1fc09314a78de7ac84a342a260e87c0b686232c7c39f0d4e82ab4bc237d42a` (203 entries); `diff` identical |
| `STATIC` check | 40/40 OK; capture `captures/static-check.txt` sha256 `f4c4f846f33e847830f91169c62ae8e1423c45ef2328b80a095a407de3438ba1` |
| record check | `SUMMARY ok=79 bad=0 missing=0 total=79`; `captures/record-check.txt` sha256 `c5f31e45a92d3c6861ca9ddd775ffa041365df6e50153f68fdaeb8bc60acac59` |
| A5 source check | `SUMMARY ok=26 bad=0 missing=0 total=26`; capture `captures/a5-source-check-raw.txt` sha256 `15248f1b32e538793ed37a9b6dd8d1957a5a15aefaea1b9558cbab1fbc04ba4c` |
| checker / expected list | `captures/check_stage.py` `34becfbd…`; `captures/checks_all.json` `55519569…`; `captures/checks_out.json` `ea28564b…` |
| A5 bound paths | `captures/a5_paths.txt` sha256 `2244ac301a95461dbe8424b5a54407b722ce08d847979e1c91988e46e30a5adc` (26 paths) |
| job log | `captures/stage.log` sha256 `931d69ec5e3e82c790d1a4db450cda45a8f35aa34e5fff6507aab05fe49b68f8` |
| Ada capture | `captures/host-capture-ada.txt` sha256 `bd4e58542665e5cc0f47a1ab6ac0be3589baf2bf48a0ed10ef61cb84f61d2707` |
| deepthought capture | `captures/host-capture-deepthought.txt` sha256 `1d993e1d5f5409b0f7a1858c717555ef30a09fcf44b71be881b5f1b7bf54619c` |
| journal record | `captures/journal.json` (submitted record; key `d3b-artefact-staging-20261208a`) |
| journal state | `captures/journal-pending.txt` sha256 `f98e598c44ef848d4180b366f6736434f7db054b6e515aba0864e42e76b56fb6`: 275 intents, 0 pending |
| byte precision | `captures/bytes.txt` sha256 `5eb41330a944dcb7b322d85c7b08e4daf23de1f390e4952be5b823687746621f` |
| GPU state after | `captures/gpu-state-post.txt` sha256 `5030aacc1e39907e42b1d930ffb6fc1cafcbd1dee551a218a70f8d3e50893d1d` (cards 0–7 5 MiB / 0 %, no compute applications) |

The full 203-file path/SHA-256 list is `captures/STAGE_SHA256SUMS`; it is
reproduced on deepthought as `captures/DT_SHA256SUMS` and the two files are
identical (`captures/tree-equality.txt`). The staging run also wrote
`STAGE_SHA256SUMS` and the check outputs outside the repository tree at
`/data1/zli538/paperb_arms_frozen_20261208/staging-20261208a/`.

## Job and journal record

| Item | Value |
|---|---|
| stable remote name / key | `d3b-artefact-staging-20261208a` |
| host/kind | `mac` / `tmux` (orchestrator; target Ada, source deepthought) |
| intent → submitted | intent written at 16:04:44Z, immediately before launch; the recorder retains the `submitted` record at 16:04:53Z |
| session / pane / pid | `d3b-artefact-staging-20261208a` / `%31` / `48784` |
| run window | 16:04:49Z–16:06:26Z |
| exit | log ends `DONE`; session exited; `captures/journal-pending.txt` shows 0 pending intents after the run |
| GPU | none requested or used |
| Ada after | `captures/gpu-state-post.txt`: cards 0–7 at 5 MiB / 0 %, no compute applications |

## Checks and review

- **No repository code changed**, so no `r1/tests` suite applies. The checks
  are the 203-entry `sha256sum -c`, the 40-entry static manifest, the 79
  record bindings and the 26 A5 source bindings, all executed on Ada; each
  passed with zero mismatches and zero missing paths.
- The source/target manifests are identical, which is stronger than a
  per-file spot check: every staged byte equals the Run II source byte.
- **Independent review: ACCEPTED WITH MINORS.** A fresh reviewer
  (`staging-reviewer`, read-only) recomputed all counts and hashes at tip
  `fda25420a` and returned ACCEPTED WITH MINORS. The required minors were
  wording/completeness only and are addressed in this revision: (1) the
  prediction-table statement now says the files were streamed/hashed with only
  digests published; (2) a post-staging `nvidia-smi` capture is added; (3) the
  journal capture now reports the retained `submitted` record and the 0-pending
  query; (4) the byte figure now distinguishes `du -sb` from file-content
  bytes. Optional minors 5–6 (empty `.stage*` source dirs; "in-memory relay"
  phrasing) are also recorded. A recheck of the revisions is requested; this
  record does not self-accept.

## What happens next

1. **Coordinator:** verify and merge this staging record; bind the Ada
   `artefacts/` root in the same-job smoke package when Local's official
   nine-case driver/fixture (`local/20261208-05`) is published and reviewed.
2. **Compute:** when the driver is published, run the label-free same-job
   smoke on one free Ada card under the signed isolation rules and publish the
   `r1_d3b_same_job_smoke/v1` receipt with timings (per-campaign wall,
   proposer, worker and sidecar GPU time separately).
3. **D.3b launch** waits for the smoke receipt and the author's launch line.
4. No other Compute card is runnable while the driver is pending; keep the
   host/pool watch only.

## Decided alone

Used the worker shell as a byte pipe for the three metadata subtrees because
the direct `dwong` key is not authorised on Ada; wrote no bytes to the Mac and
used no git transport. Staged the 13 A5 checkpoint trees and calibrations from
Ada's existing P.4 tree rather than re-transferring them, then verified them
against the frozen record. Created the new private root and its sibling
`staging-20261208a` directory; did not touch the P.4 source tree, any lease,
GPU, campaign, signed file or pin.
