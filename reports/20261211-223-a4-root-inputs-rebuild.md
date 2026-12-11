# Compute 20261211-223 — A4 input bundle rebuilt at the published root-fix pair `265d1616`/`0ea2bc48`: 6,658/6,658, `rc=0`; new manifest `5977d2ce…`; dry-run still waits on the signed note

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada step
(`build-inputs` at the root fix). This is an engineering/preflight record, not a
scientific result and not an independent tier-E review.
`compute/20261210-02` — D.3c engineering smoke — remains blocked (re-read this
round); inherited recurring `cluster/20261126-03` pool watch reported below.

**Cutoff.** Final fetch and live checks at `2026-12-11T15:31Z`
(Ada `15:31Z`; deepthought/TASL/pool `15:31Z`).

**Base.** `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce` ("Merge the reviewed A4
authority/execution-root fix (265d1616) and its review-only binding
(0ea2bc48)", 16:24:30 +0100); coordinator queue
`da6e5a42ad5fcb55fe2aae0619eb941c50d05ae6` ("coord: A4 root fix on main;
rebuild + note update carded", 16:24:33 +0100); report parent
`origin/coord/compute` `d568699430c679db1b6fcf38a5f61a6562bec860`
(report 222).

**Deliverable branch.** `compute-20261211-round223`, based on
`origin/coord/compute` @ `d568699430`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-223`; the exact tip is stated in
the round delivery line. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **`build-inputs` PASSED at the published execution/review pair.** Full clean
  detached checkout of `265d16162c1e1738d5677dcf0b1894fb7d18cb64`, with
  review-only `0ea2bc48317156956ac015093f90efaac908065d`; `rc=0` in **84 s**
  (`15:27:41–15:29:05Z`), CPU-only.
- **The new manifest is `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6`**
  (53,622 bytes). `n_predictions=6658`;
  `proposal_ids_sha256=9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010`
  (the A5 roster digest);
  `dropped_forbidden_fields={"g5":{},"sweep1":{"metric":4999},"sweep2":{"metric":5012}}`
  — exactly the required map, no other field.
- **The two-root shape was exercised, not assumed.** The execution checkout's
  HEAD is `265d16162`; a separate full checkout of current `origin/main` is
  `dfe966829`; the authority binding check and the intended two-root commit
  check both PASS. The review commit changes exactly one file
  (`docs/r1/reviews/A4_AUTHORITY_ROOT_CLAUDE_BINDING_20261211.md`).
- **The pinned inputs are unchanged.** Sweep 2 receipt `de95b218…`, G.5
  receipt `aa65bceb…`, runtime `a3cba915…` (attempt `i`: GGUF `2959c1b0…`,
  server `1d01aca7…`, template `ae53464b…`), signed amendment `139339a6…`,
  `a4_run.py 8e9345fe…`, `a4_freeze.py c9bee210…`. The previous manifest
  `aad9bb17…` bound `faaf7cc4/e5d17740` and is **superseded**.
- **No prediction, test or evaluation value was read.** `build-inputs` read only
  the bound feature tables and the receipted train/dev label blocks; there was
  no model call, no GPU lease, no `predict`/`replay`/`score`, and no run
  namespace. `/data1/zli538/a4-predict-20261211a` remains absent in both checked
  spellings; no Paper B process is live on any host.
- **D.3c is still blocked at every named prerequisite; no other Compute card is
  runnable.** All seven Local commits remain off `main`, the pre-declaration is
  still unsigned/unpinned, and no D.3c engineering-scope authorization exists.
  HTCondor has no Paper B job.

## What was run, and how

The card's step: “Clean full detached checkout of `265d16162` as the execution
root; a separate checkout of current `origin/main` as the authority root (fetch
before each step). `build-inputs --code-commit 265d16162 --code-review-commit
0ea2bc483 --roster-sha256 9ebc6139…`, fresh artifact root → expect 6,658,
roster 9ebc6139, dropped fields exactly as before; report the new inputs
manifest SHA. No model call.”

The job did exactly that:

1. Two independent full clones from the preserved attempt-`k` checkout, each
   re-pointed at `https://github.com/dowlingwong/Agent_paper_B.git` and fetched
   `+refs/heads/main:refs/remotes/origin/main` before use. Both worktrees are
   clean (`status --porcelain` = 0).
2. Execution checkout detached at `265d16162`; authority checkout detached at
   that fetch's `refs/remotes/origin/main` = `dfe966829`.
3. Both commits are ancestors of the authority `origin/main`; `review_commit`
   descends from `code_commit`; the review diff is docs-only.
4. Hash pins checked before the run: `a4_run.py 8e9345fe…` (new at the fix),
   `a4_freeze.py c9bee210…` (unchanged), amendment `139339a6…`.
5. A read-only two-root precheck imported the execution checkout's modules and
   ran `a4_freeze.verify_code_review_commits(authority, …)` plus
   `a4_run._verify_code_commits(authority, …, execution_root=execution)`:
   `authority_review_binding=PASS`, `two_root_commit_check=PASS`.
6. `build-inputs` itself was invoked with `--repo-root` = the execution
   checkout, because at `265d16162` this subcommand deliberately retains
   `HEAD == code_commit` for the bundle-building checkout (the fix keeps that
   guard; the authority root is used by `predict`/`replay`/`score` and by the
   post-run record check). The run therefore exercised the execution-root head
   check and the authority-root binding, and passed both.

## Attempt `l` — the rebuild

| Item | Value |
|---|---|
| Stable key / session | `a4-build-inputs-20261211l` (tmux pane PID `2467940`, session stopped after completion) |
| Host | Ada `ucrtasl`, user `zli538` |
| Root (preserved) | `/data1/zli538/a4_build_inputs_20261211l` (1.2 GB; inputs 18 MB) |
| Script | `/data1/zli538/run_build_inputs_l.sh`, SHA-256 `9cece45866048522717daf2f32aca118ce1b7b2c480aad2f04308cccdeccde74` |
| `code_commit` | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| `code_review_commit` | `0ea2bc48317156956ac015093f90efaac908065d` |
| Authority `origin/main` | `dfe9668299392abab03a6e05b081f450bf3e6dce` |
| Start / end (UTC) | `2026-12-11T15:27:41Z` / `2026-12-11T15:29:05Z`, `rc=0` |
| Manifest | `inputs-20261211l/inputs_manifest.json` SHA-256 `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` (53,622 bytes) |
| `g5` receipt | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| `sweep2` receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Runtime | attempt-`i` `runtime.json` `a3cba915…`, `admission_min_free_mib=34816`, `max_tokens=256` |
| Two-root check | `two-root-check.txt` `3ac7682b…`, both PASS |
| Run log | `build-inputs-20261211l.log` `9ddbb739…`; stderr empty (`e3b0c442…`) |
| Manifest `split_file` | `r1/c3/splits/c3_p3_split_v2.json` `4dd46796…` |

The script refused to create its root unless it did not already exist, and it
refused to run unless the review commit was already an ancestor of the
authority `origin/main`; the root did not exist and the check passed.

## Root-split check (read-only, in job)

| Scenario | Result |
|---|---|
| `F.verify_code_review_commits(authority dfe966829, 265d16162, 0ea2bc483)` | **PASS** (one accepted structured binding in the docs-only review commit) |
| `_verify_code_commits(authority, 265d16162, 0ea2bc483, execution_root=265d16162 checkout)` | **PASS** (HEAD == signed `code_commit`) |
| `build-inputs --repo-root` = execution checkout | **PASS** (`rc=0`), dropped-field map exact |
| Working trees | execution `status --porcelain` = 0; authority `status --porcelain` = 0 |

No source file was edited; both checkouts were fresh clones.

## D.3c prerequisite ledger at the cutoff (`origin/main dfe966829`)

Still **BLOCKED**; no job, no lease:

| Item | State | Owner / next |
|---|---|---|
| C4 controller hook | `6210b29a…` **not on `main`** | Coordinator merge |
| fixed smoke fixture | `b8081b6a…` **not on `main`** | Coordinator merge |
| C8 A5 sidecar digests | `d514a625…` **not on `main`** | Local matched full suite + Coordinator merge |
| seed-namespace unit | `7cfb99b4…` **not on `main`** | Local matched full suite + Coordinator merge |
| C1 controller hook | `c9d26a8d…` **not on `main`** | Coordinator merge |
| C5 runner / C6 audit / C9 seed check | absent | Compute after the interfaces land |
| filled pre-declaration and pins | absent: `approved: false`, `frozen: false`, `arms_frozen_record_sha256` / `analysis_sha256` / `smoke_receipt_sha256` / `signed_by` all `<pending>` | Local/Design |
| smoke-spec approval and engineering authorization | absent | Coordinator/Author |

The Q1–Q8 scoping row (PLAN §10 11 Dec (b)) is decided, but it does not publish
these units. No D.3c unit was started and no TASL lease was taken.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free Ada step | **inputs PASS at the new pair; dry-run BLOCKED** | Signed `R1-A4-PREDICT-ONLY` note + PLAN row absent. Writer: change the three pins; Coordinator: recheck and publish; Author: sign. Compute: then R2-M2 dry-run, then attempt 1. |
| `compute/20261210-02` — D.3c engineering smoke | **BLOCKED (P1)** | Seven Local commits off `main`; C5/C6/C9 absent; pre-declaration unpinned/unsigned; no engineering authorization. Owners: Local, Coordinator, Design, Author. |
| `cluster/20261126-03` — pool watch | **REPORTED, unchanged** | `condor_q -submitter dwong` = 0; total for all users 1 running; no usable batch GPU advertised. Nothing submitted. |
| HPO-REF, theory diagnostics, C1 chain check, G.1b/kit c1/REL-T1-G1B, survey, houseprice, screening | **CLOSED** | Final records published; no rerun. |

## Jobs and recorded IDs

The journal has the intent and the submission for this round:

| Event | Time (UTC) | Fields |
|---|---|---|
| `intent` | `15:27:14` | task `compute/20261210-01`, host `ada_server`, kind `tmux`, key `a4-build-inputs-20261211l` |
| `submitted` | `15:27:41` | same key; `remote_id` `tmux:a4-build-inputs-20261211l pane_pid 2467940; root /data1/zli538/a4_build_inputs_20261211l; script sha256 9cece458…; code 265d16162; review 0ea2bc483` |

The job finished `rc=0` at `15:29:05Z`; the tmux session was stopped after the
capture and the root was preserved. **Do not rerun `a4-build-inputs-20261211l`.**

Live read-only checks at `15:31Z`:

| Host | State at the cutoff |
|---|---|
| Ada `ucrtasl` | only foreign tmux `hfup`, `perm`, `perm2`; all eight RTX 6000 Ada cards carry foreign memory (GPU 1 = `GPU-aa340032…`, 9,106 MiB used → 40,034 MiB free, above the 34,816 MiB floor); no Paper B process; no `a4-predict-20261211a` root |
| deepthought | no tmux server; load 2.16; `condor_q -submitter dwong` = 0 |
| TASL-2 | no tmux; GPU 353 MiB used, 0 %; load 0.09 |
| TASL-7 | no tmux; GPU 48 MiB used, 0 %; load 0.00 |
| HTCondor | no Paper B job; one other-user job running; no usable batch GPU |

**Do not rerun or treat as live:** `a4-preflight-20261211i` (complete rc 0),
`a4-build-inputs-20261211j` (STOP rc 2), `a4-build-inputs-20261211k`
(complete rc 0; superseded by this manifest), `a4-build-inputs-20261211c`–`f`,
`a4-preflight-20261211g`/`h`, `a4-valuesfree-20261211a`/`b`,
`hpo-completion2-20261211b`, `hpo-ref-analyse-20261211a`,
`hpo-final-verify-20261211a`, `theory-diagnostics-20261211a`/`b`.

## Tests and review

- **No code, test, pin, note, signed file, label or sealed path was changed.**
  This branch is evidence only.
- **No `r1/tests` suite was run**, because no executable changed. The executing
  code is the reviewed pair already published on `main`
  (`265d16162` + review-only `0ea2bc483`); the reviewed unit's matched suite
  (`0 new failures`; `D8 OK`) and the coordinator's tier-E acceptance are the
  published record, not re-claimed here.
- **Contract checks actually executed:** `build-inputs` itself (`rc=0`,
  6,658 IDs, exact dropped-field map), plus the two-root binding/commit check.
  `git diff --check` is not applicable to the two clean checkouts.
- **Review verdict:** not applicable to this round — it is a values-free
  preflight that produces the manifest the note must bind. The coordinator's
  recheck of the *note* and the author's signature remain the gates.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `dfe9668299392abab03a6e05b081f450bf3e6dce` |
| Coordinator queue at the cutoff | `da6e5a42ad5fcb55fe2aae0619eb941c50d05ae6` |
| Report parent (`coord/compute` 222) | `d568699430c679db1b6fcf38a5f61a6562bec860` |
| A4 execution commit (`code_commit`) | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| Published review-only commit (`code_review_commit`) | `0ea2bc48317156956ac015093f90efaac908065d` |
| **New inputs manifest** | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| Superseded manifest (`faaf7cc4/e5d17740`) | `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| 6,658-ID proposal digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| `r1/c3/a4_run.py` at the execution commit | `8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332` |
| `r1/c3/a4_freeze.py` at the execution commit | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| Signed A4 amendment at `main` | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Runtime manifest (attempt `i`) | `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` |
| `g5` receipt / `sweep2` receipt | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` / `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Two-root check / run log | `3ac7682bd43ae9da89dbba8b8d2224ee837ebfc82c3efbdcaa65297d33c61bdc` / `9ddbb739af36f81199f283fd6b1dc2a059f56a21b49941fc77980abb43ca03da` |
| Staged attempt-`l` script | `9cece45866048522717daf2f32aca118ce1b7b2c480aad2f04308cccdeccde74` |
| Attempt-`i` measurement receipt (for note) | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |

All capture hashes are in `reports/SHA256SUMS-223`.

## What happens next

1. **Writer (`writer/20261211-02`):** change exactly three fields —
   `code_commit → 265d16162c1e1738d5677dcf0b1894fb7d18cb64`,
   `code_review_commit → 0ea2bc48317156956ac015093f90efaac908065d`,
   `inputs_manifest_sha256 → 5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` —
   keep measurement `99afd702…`, floor 34,816 MiB, template, argv, run root,
   `max_tokens 256`, threshold and attempts, and add the two operator minors
   (clean execution checkout; authority fetch/checkout before each of
   predict/replay/score).
2. **Coordinator:** short recheck of the refreshed draft; then the signature
   line to the author. PLAN row `R1-A4-PREDICT-ONLY` via
   `a4_freeze.auth_row_text()` when signing.
3. **Author:** sign `R1-A4-PREDICT-ONLY`.
4. **Compute:** after the signed note and row exist, run the R2-M2 train/dev
   dry-run under the note (authority root = published `main`; execution
   checkout = the signed code commit; Ada GPU 1 if it still meets the 34,816 MiB
   floor), then `predict` → fresh-process `replay` → `score` as attempt 1. No
   test/evaluation value before its release row.
5. **D.3c:** no Compute action until C4/fixture/sidecar/seed-namespace/C1 are
   on `main`, C5/C6/C9 exist, the pre-declaration is pinned and signed, and the
   engineering authorization is published.
6. **Do not rerun** attempt `l`, A4 attempts `c`–`k`, HPO-REF, the completion,
   theory diagnostics, the values-free counts or the screening/houseprice work.

**Inherited c1/G.1b instruction.** The round prompt's “if kit c1 is still next”
and “before starting G.1b” conditions are false at this queue: kit c1 and its
launch path merged in `166db0eb`, G.1b is 460/460 determinism PASS, and the
REL-T1-G1B copy, survey, houseprice and screening cards are closed. No rerun
was made.

**Decided alone:** used two fresh full clones so that the execution root's HEAD
is exactly the signed code and the authority root is current `origin/main`;
kept the reviewed `build-inputs` execution-root head check instead of passing
the authority root to it; reused the attempt-`i` runtime (its pins are unchanged
and it is the note's measurement basis); took no GPU, model call or lease;
stopped the completed tmux session and preserved the root; left every foreign
process and the other-user HTCondor job untouched; wrote only this report, its
captures and the checksum file.

**Worktree hygiene.** The assigned worker worktree is the preserved Dec-9
checkout and was not modified. This round was assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver223`.
