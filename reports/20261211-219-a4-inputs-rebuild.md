# Compute 20261211-219 — A4 input bundle rebuilt at the published binding pair `faaf7cc4/e5d17740`: 6,658/6,658, `rc=0`; dry-run still waits on the signed note; D.3c blocked

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(`build-inputs` → `measure` → `admit` → `preflight` → train/dev dry-run);
`compute/20261210-02` — D.3c engineering smoke; inherited recurring
`cluster/20261126-03` pool watch. This is an engineering/preflight record, not a
scientific result.

**Cutoff.** Final fetch and live checks at `2026-12-11T13:05Z`.

**Base.** `origin/main`
`8ca9f302cff69940f9906e5aaa5addea28f0a00b` ("Merge the structured accepted
review binding …", 13:57:41 +0100); coordinator queue
`f91e021ff5b5eb0a3b396ef9b7620632adc67be8` ("A4 review binding on main; rebuild
cleared", 13:57:45 +0100); report parent `origin/coord/compute`
`7d5f2a21e32548b96d48e2c8bbca8cc77e28f683` (report 218).

**Deliverable branch.** `compute-20261211-round219`, based on
`origin/coord/compute` @ `7d5f2a21e`. Evidence commit
`05a1965fc4d0344ca24670efedbb2e40d3e70a9e`; the commit that adds this report
and `reports/SHA256SUMS-219` is the delivery tip and is stated in the round
delivery line. `coord/compute` is advanced by fast-forward; no history is
rewritten.

## Result (six lines)

- **`build-inputs` PASSED at the published execution/review pair.** Full clean
  detached checkout of `faaf7cc4da6b86451a91990bc2e87c572451a408`, with
  review-only `e5d177409973b461ca84f4221a16480213fb0cf9`; `rc=0` in
  **20 s** (13:00:14–13:00:34Z), CPU-only.
- **The new manifest is `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f`**
  (53,622 bytes). `n_predictions=6658`;
  `proposal_ids_sha256=9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010`
  (the A5 roster digest);
  `dropped_forbidden_fields={"g5":{},"sweep1":{"metric":4999},"sweep2":{"metric":5012}}`
  — exactly the required map, no other field.
- **The checkout and pins were the signed ones.** `code_status_after=0`; the
  clone's `main_head` was `8ca9f302c…`; `a4_run 1c7542d6…`, `a4_freeze
  c9bee210…`, signed amendment `139339a6…`; review scope is two review records,
  carrying exactly one structured accepted binding to `faaf7cc4`.
- **No prediction, test or evaluation value was read.** `build-inputs` read only
  the bound feature tables and the receipted train/dev label blocks (to derive
  the PRE-SELECT/calibration ID sets); there was no model call, no GPU lease, no
  `predict`/`replay`/`score`, no run namespace. The artifact root holds only the
  manifest, its derived input files (18 MB), receipts and runtime.
- **The old manifest `ab6d8239…` is superseded.** It binds
  `code_commit=c04ffc2a` and cannot be loaded from `faaf7cc4`; the new manifest
  binds the fixed `/proc` code, so the train/dev dry-run no longer has an input
  blocker. It still needs the signed `R1-A4-PREDICT-ONLY` authorization.
- **D.3c remains blocked at its named prerequisites; the pool now runs one
  Paper A job under `dwong` (not ours).** C4/fixture are accepted but unmerged;
  the sidecar digest unit is accepted only conditionally on the matched full
  suite; C5/C6/C9, pins, seed check, filled pre-declaration, smoke-spec approval
  and engineering authorization are absent. HTCondor `760353` is a Paper A route
  smoke (`pa-19-ft-…`, fastText image) on TOpAS, started 12:38Z; it is not
  touched.

## Attempt `k` — the rebuild

| Item | Value |
|---|---|
| Stable key / session | `a4-build-inputs-20261211k` (tmux pane PID `1276409`, session stopped after completion) |
| Host | Ada `ucrtasl`, user `zli538` |
| Root (preserved) | `/data1/zli538/a4_build_inputs_20261211k` (568 MB; inputs 18 MB) |
| Script | `/data1/zli538/run_build_inputs_k.sh`, SHA-256 `d962d4c8c512db0616b92f0e98cfa1ed30f80c449492b495f28fca254ac6524d` |
| `code_commit` | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| `code_review_commit` | `e5d177409973b461ca84f4221a16480213fb0cf9` |
| Start / end (UTC) | `2026-12-11T13:00:14Z` / `2026-12-11T13:00:34Z`, `rc=0` |
| Manifest | `inputs-20261211k/inputs_manifest.json` SHA-256 `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| `g5` receipt | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| `sweep2` receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Runtime | attempt-`i` `runtime.json` `a3cba915…`, `admission_min_free_mib=34816` |
| Checksum of run log | `84ff77012a211f8dd5f3071d9eab878570220b4888ac680d840755959946139f` |

The script refused to create its root unless the review commit was already on
`origin/main`; it was not run before the coordinator's `f91e021ff` publication.

## What the new manifest changes for the A4 note

The coordinator's draft should now bind:

- `code_commit = faaf7cc4da6b86451a91990bc2e87c572451a408`
- `code_review_commit = e5d177409973b461ca84f4221a16480213fb0cf9`
- `inputs_manifest_sha256 = aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f`
- `preflight_measurement_path` / `sha256` from attempt `i` (`99afd702…`)
- `admission_min_free_mib = 34816`

The train/dev dry-run is still **blocked on the signed
`R1-A4-PREDICT-ONLY` authorization** (`predict` requires `--authorization`), not
on inputs, code or the binding. No `max_tokens` decision is needed for
`build-inputs`; the note's choice of an explicit 256 or a preflight-derived cap
remains the coordinator's item.

## D.3c prerequisite ledger at the cutoff

| Item | State | Owner / next |
|---|---|---|
| C4 controller hook | accepted `6210b29a2` / review `bb349135f`, **not on `main`** | Coordinator merge |
| fixed smoke fixture | accepted `b8081b6a4` / review `2fc387b066`, **not on `main`** | Coordinator merge |
| C8 A5 sidecar digests | final candidate `d514a6259`; review `3a4b11e3` ACCEPTED CONDITIONAL ON MATCHED FULL SUITE, **not on `main`** | Local suite + Coordinator merge |
| C5 runner / C6 audit / C9 seed check | absent | Compute after the interfaces land |
| filled pre-declaration and pins | absent | Local/Design |
| smoke-spec approval and engineering authorization | absent | Coordinator/Author |

No D.3c unit was started and no TASL lease was taken.

## Jobs and recorded IDs

The journal has the intent and the submission for this round:

| Event | Time (UTC) | Fields |
|---|---|---|
| `intent` | `12:59:51` | task `compute/20261210-01`, host `ada_server`, kind `tmux`, key `a4-build-inputs-20261211k` |
| `submitted` | `13:00:11` | same key; `remote_id` `tmux:a4-build-inputs-20261211k pane_pid 1276409; root /data1/zli538/a4_build_inputs_20261211k; script sha256 d962d4c8…` |

The job finished `rc=0` at `13:00:34Z`; the tmux session was stopped after the
capture and the root was preserved. **Do not rerun `a4-build-inputs-20261211k`.**

Live read-only checks at `12:51–13:02Z`:

| Host | State at the cutoff |
|---|---|
| Ada `ucrtasl` | only foreign tmux `hfup`, `perm`, `perm2`; all eight RTX 6000 Ada cards carry foreign memory; load 28.3 after attempt `k`; no Paper B process |
| deepthought | no tmux server; no Paper B process; load 2.6; `condor_q -submitter dwong` = one job, `760353` (Paper A, TOpAS `slot1_28@c03-001-107`, started 12:38:09Z), not ours and untouched |
| deepthought2 | old `mem_sample_G1_jobA/jobB` (20 Oct); foreign GPU memory; no Paper B process |
| TASL-2 | no tmux; GPU 353 MiB used, 0 %; load 0.06 |
| TASL-7 | no tmux; GPU 48 MiB used, 0 %; load 0.01 |
| HTCondor pool | `g4401` H200 `Drained`/`Retiring`; `g4402` H200 parent `Unclaimed` but children `Claimed`/`Retiring` and `Start=false`; deepthought TITAN X and deepthought2 L40S remain `Owner`; no usable batch GPU |

**Do not rerun or treat as live:** `a4-preflight-20261211i` (complete rc 0),
`a4-build-inputs-20261211j` (STOP rc 2), `a4-build-inputs-20261211c`–`f`,
`a4-preflight-20261211g`/`h`, `a4-valuesfree-20261211a`/`b`,
`hpo-completion2-20261211b`, `hpo-ref-analyse-20261211a`,
`hpo-final-verify-20261211a`, `theory-diagnostics-20261211a`/`b`.

## Tests and review

- No code, test, pin, note, signed file, label or sealed path was changed. The
  branch is evidence only.
- `build-inputs` is the runner's own contract check; it passed on the real host
  with the pinned format and the required dropped-field map.
- The published binding was parsed with `main`'s production parser: exactly one
  accepted structured binding in the two review files, with `code_commit
  faaf7cc4…`; `diff --check` clean. The three file hashes the binding claims
  were recomputed from `faaf7cc4` and match.
- No `r1/tests` suite was run; the `/proc` code unit's matched suite and review
  are the coordinator's published record (`1353f8fb2`).

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` |
| Coordinator queue at the cutoff | `f91e021ff5b5eb0a3b396ef9b7620632adc67be8` |
| Report parent (`coord/compute` 218) | `7d5f2a21e32548b96d48e2c8bbca8cc77e28f683` |
| Evidence commit | `05a1965fc4d0344ca24670efedbb2e40d3e70a9e` |
| A4 execution commit (`code_commit`) | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| Published review-only commit (`code_review_commit`) | `e5d177409973b461ca84f4221a16480213fb0cf9` |
| **New inputs manifest** | `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| 6,658-ID proposal digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| `r1/c3/a4_run.py` at execution commit | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/c3/a4_freeze.py` at execution commit | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| Signed A4 amendment at `main` | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Staged attempt-`k` script | `d962d4c8c512db0616b92f0e98cfa1ed30f80c449492b495f28fca254ac6524d` |
| Attempt-`i` measurement receipt (for rebinding) | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| Old manifest (superseded, `c04ffc2a`) | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` |

All capture hashes are in `reports/SHA256SUMS-219`.

## What happens next

1. **Coordinator:** rebind the A4 note draft to the four fields in "What the new
   manifest changes", and decide `max_tokens=256` versus a preflight
   reply-length unit. Publish the run authorization for signature.
2. **Author:** sign `R1-A4-PREDICT-ONLY`.
3. **Compute:** run `predict` → fresh-process `replay` → `score` as attempt 1 in
   a new namespace, with the attempt-`i` measurement/admission/preflight
   receipts and the new manifest; no test/evaluation value before its release
   row.
4. **D.3c:** do not start until C4/fixture/sidecar are on `main` and C5–C9, the
   pins, seed check, filled pre-declaration, smoke-spec approval and engineering
   authorization are published.
5. **Do not rerun** attempt `k`, A4 attempts `c`–`j`, HPO-REF, the completion,
   theory diagnostics, the values-free counts or the screening/houseprice work.

**Decided alone:** used the coordinator's published review commit `e5d17740`
rather than the earlier unpublished `8e6edb03` candidate (it is the commit on
`main` and it carries the one valid binding); staged a guarded script and
recorded the intent/submission; reused the attempt-`i` runtime and the
attempt-`j` table/receipt paths; took no GPU and stopped the completed session;
left the Paper A job and every foreign process untouched; wrote only this
report, the manifest/receipt captures and the host checks.

**Worktree hygiene.** The assigned worker worktree is the preserved Dec-9
checkout and was not modified. This round was assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver219`.
