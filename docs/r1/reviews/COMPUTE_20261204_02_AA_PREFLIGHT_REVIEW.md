# Independent tier-E review — Paper C digits E2 A/A inert preflight (`compute/20261204-02`)

Code-Commit: 075af61f0e2732e4773144df5d065dcfc0a4177f
Spec-SHA256: b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687
Attempt-ID: 20261204T0000Z-aa01
Verdict: ACCEPTED

FINAL VERDICT: ACCEPTED @ 6fe039ab521314aba08f8f13b974032eda8b7bc6

The deliverable was initially **NOT ACCEPTED** at `d53cf9cb8` because five
evidence files were excluded by the repository `.gitignore` and the branch
manifests therefore failed (28/32 attempt-2, 23/24 attempt-1, 58/63 root), while
`RECORD.md` claimed 32/32 and 24/24. The re-check at `6fe039ab` below closes B1
and B2: all five files are tracked, a fresh `git archive` of the tip has 64
files, and the manifests verify 32/32, 24/24 and 63/63. The initial review is
retained below as the audit trail.

## Scope

Initial review: branch `compute-20261204-02-aa-preflight` at
`d53cf9cb8235247ea417fa631a48c551690ff61e`; re-check: the fast-forward tip
`6fe039ab521314aba08f8f13b974032eda8b7bc6` (see the re-check section below).
The deliverable adds only `docs/r1/reports/e2_aa_preflight_20261204/` relative to
published `main` `a8cda1942f612de26a797c0ccefbf10276d7413f` (`git diff
--name-status` shows no path outside that directory). I did not modify the
deliverable, did not run the preflight, did not signal anything on
`deepthought2`, and did not push `main`.

## Record and hash bindings

The table below records the initial-review hashes at `d53cf9cb8`. The re-check at
`6fe039ab` updates `RECORD.md`, the binding and `MANIFEST.sha256`; the new values
are in the re-check section.

| Object | SHA-256 | Check |
| --- | --- | --- |
| `RECORD.md` | `99ed338ca65e08615eb1e9b727ec733c1202fe7c625f2f3eee5fb536b71f7512` | matches `E2_AA_PREFLIGHT_BINDING_20261204.md` line 20 and `MANIFEST.sha256` line 61 |
| `E2_AA_PREFLIGHT_BINDING_20261204.md` | `33d758235beee70d1af89e465d38fba39a6feaa290218c40a9164926955c9966` | matches `MANIFEST.sha256` line 60 |
| `attempt-2/SHA256SUMS` | `c67ee8bdb2aeeb9badab17f5e56363fc674ead0fd995ecf1ec2f464e00a50300` | matches `RECORD.md` and `MANIFEST.sha256` line 59 |
| `attempt-1/SHA256SUMS` | `48373952d21b0c97320dd3499f1920dde437150f38a133e23b75c88193e4e4d8` | matches `MANIFEST.sha256` line 25 |
| `aa_spec_7840e31c.json` | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` | equals the spec bytes at `main` `a8cda1942` and at `7840e31c` |
| `attempt-2/captures/preflight.out` | `5a244fe6cf7a03cd31bff39f355794939a4866358eb4937065c28b2ed24123cc` | **not on branch**; live run copy matches |
| `attempt-2/logs/preflight.log` | `d200df44e6be55054b6e5989a0f08b2e501ce5736d29dadaf30d4484dc954507` | **not on branch**; live run copy matches |
| `attempt-2/logs/server.log` | `9635d37790d50d70fcb04a750cd78d6e15227c966c621fcd4836f75abb7231bb` | **not on branch**; live run copy matches |
| `attempt-2/logs/watcher.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty) | **not on branch**; live run copy matches |
| `attempt-1/preflight.out` | `fea3a9e60e1a64072e649e5f124626a24407199dbb034929517b77e30a8569ac` | **not on branch**; live run copy matches |
| `attempt-2/captures/RESULT.json` | `06ca5033eb042f2a8ce4220f0207167f2cef9739b16e14f95f845ee82c1bdcf6` | matches `RECORD.md`; file verifies |
| `attempt-2/captures/admission_ready.json` | `ee6a09beed92346808e01f93566e8708be191bfec0da5ebb47a3ece337fa9a13` | matches `RECORD.md`; file verifies |
| `attempt-2/receipts/identity.json` | `1da2b11e507104e9d449778d355470a1fda706ff3fd42ee146f604e9a3443c30` | matches `RECORD.md`; file verifies |
| `run_aa_preflight2.sh` | `5cb7b4f2e93f735d99c2f82d799d952a0f8f937c588e555c1b18575d478cd358` | matches `RECORD.md`; file verifies |
| `run_aa_preflight.sh` | `219f203b5839606729269ea9b9f5a30cece627d62d3632a17f4c4048013adc87` | matches `MANIFEST.sha256` line 62 |

## Cross-checks against published `main` and the runner

- `git show a8cda1942:docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json`
  and the same path at `7840e31c04afe31b303316618bff585fef008558` both hash to
  `b6985e0d…b6dd687`; the committed `aa_spec_7840e31c.json` is byte-identical.
- `git merge-base --is-ancestor 075af61f… a8cda1942` succeeds. The bound commit is
  in published history.
- All 12 spec `pins` recompute against `a8cda1942` (12/12). This matters because
  `authorize()` compares the pins against published bytes, not against the
  detached checkout.
- `docs/r1/reviews/PAPERC_DIGITS_E2_AA_BINDINGS_REVIEW_20261204.md` carries the
  same `Code-Commit` and `Spec-SHA256`, an ACCEPTED verdict for desk code plus the
  inert preflight route only, and the operator note: `bind()` requires a clean
  detached `075af61f` checkout with the `7840e31c` spec bytes supplied from
  outside that tree. The run log and remote checkout are consistent with that.
- The binding contains the four exact lines `authorize()` requires
  (`Code-Commit: 075af61f…`, `Spec-SHA256: b6985e0d…`, `Verdict: ACCEPTED` and
  `Attempt-ID: 20261204T0000Z-aa01`), and its path
  `docs/r1/reports/e2_aa_preflight_20261204/E2_AA_PREFLIGHT_BINDING_20261204.md`
  matches `docs/r1/reports/[A-Za-z0-9_]+/[A-Z0-9_]+\.md`.
- The queue base in `RECORD.md` (`origin/coord/coordinator` `26e571db…`) exists
  and is the A/A-bindings merge commit described.

## Admission and preflight content

`attempt-2/captures/admission_ready.json` was compared field-by-field with the
spec and with `preflight.out.admission`:

- `attempt_id` `20261204T0000Z-aa01`; `cpu_host` `deepthought2`; affinity exactly
  `[0..62]` (63 CPUs); `route_state` `ready`; `paper_b_clear` `true`;
  `route_generation` 0; `route_reason` null.
- GPU `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`; lease
  `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock`; port 18095; base URL
  `http://127.0.0.1:18095/v1`.
- GGUF path/hash `2959c1b0…01b75`, server path/hash `1d01aca7…356609`,
  server-libraries hash `88cf04cd…bff4`, and all `server_settings`
  (`bind_host` 127.0.0.1, `cache_prompt` false, `cache_type_k/v` q8_0,
  `context` 32768, `enable_thinking` false, `gpu_layers` 999, `jinja` true,
  `parallel` 1) match the spec's `proposer` block.
- Server identity `{inode 1099719650867, size 17864, mtime_ns 1795916797000000000}`
  and watcher identity `{boot_id 35895e6e-…2704, pid 791751, start_ticks 554463448}`
  are present. `preflight.out.admission` equals the captured ready receipt
  exactly (32 keys).
- `preflight.out` is a single JSON object with `dispatch: false`,
  `paper_commit 075af61f…`, `spec_sha256 b6985e0d…`,
  `manifest_sha256 1a1ba7d4…ba69`, and the pinned worker runtime NumPy 2.4.4,
  pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1, package-list digest
  `a089bbf1…16d3`. It is identical, field-for-field, to the parsed
  `RESULT.json.preflight` object; the wrapper records `result: PASS` and
  `preflight_stdout_sha256 5a244fe6…`.
- The live `deepthought2` source receipt at
  `/ceph/dwong/paperc_digits_e2_aa/dispatch-20261204T0000Z-aa01/admission.json`
  is now `route_state: revoked`, `paper_b_clear: false`,
  `route_reason: route watcher stopped`, `checked_utc 20:06:29Z` — a clean
  teardown, not a stale ready receipt. Its current hash (`bf8b3375…`) differs from
  the ready capture, as expected because the watcher rewrites the live receipt.

## Attempt-1 as superseded

The explanation is adequate and is supported by the committed drivers:

- `run_aa_preflight.sh` sampled `taskset -pc "$WATCH"` immediately after spawning
  the watcher, before the child `exec` applied `taskset -c 0-62`;
  `attempt-1/watcher_affinity.txt` records `0-127`.
- `run_aa_preflight2.sh` waits for the receipt to reach `ready`, sleeps 1 s, then
  records both `taskset -pc "$WATCH"` and `/proc/$WATCH/status`; attempt-2 records
  `0-62` in both, plus `/proc/$SRV/status` `0-62`. The diff between the two
  drivers shows exactly this change.
- The watcher also enforces `len(os.sched_getaffinity(0)) == 63` at every
  attestation (`paperC/src/paperc/e2_route.py`), so attempt-1's ready admission
  proves the watcher observed a 63-CPU mask at attestation time even though the
  earlier `taskset -pc` sample showed `0-127`.
- Attempt-1 is preserved in full in the branch except its `preflight.out`, which
  is the same gitignore omission as Finding B1.

## Current state on `deepthought2` (read-only)

Checked at `2026-12-04T20:11Z`:

- `tmux has-session -t =aa-preflight-20261204T0000Z-aa01-b` → absent.
- Port 18095 → closed (`ss -ltn` has no listener).
- `/ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01`,
  `/tmp/paperc_digits_e2_aa_20261204T0000Z-aa01`,
  `/ceph/srv/dwong/paperb/paperc_digits_e2_aa/20261204T0000Z-aa01` → absent.
- `gpu0.lock` → `LEASE_FREE`; card 0 `0 MiB / 46068 MiB`; only the foreign
  `pid 847292` on card 1 (13,598 MiB) remains.
- No `llama-server` or `e2_route_watch.py` process remains.
- The dispatch directory contains only the revoked `admission.json`.
- Paper checkout clean at `075af61f…`; harness clean at `a3fedbbd…`; external
  spec copy hashes `b6985e0d…`; `run_aa_preflight2.sh` hashes `5cb7b4f2…`.
- The live run tree has all 32 attempt-2 files; comparing per-file SHA-256 against
  `attempt-2/SHA256SUMS` gives 32/32 hash matches (including the four files that
  are missing from the branch).

## Findings (initial review at `d53cf9cb8`)

B1 and B2 below are closed by the re-check at `6fe039ab`; they are retained for
the audit trail. M1 and L1–L4 remain advisory notes; M1/L2/L4 are still not
documented in `RECORD.md` (see the re-check section).

### B1 — HIGH / blocking: the branch omits five evidence files listed in its own manifests

Root cause: the repository `.gitignore` has LaTeX rules `*.log` (line 3) and
`*.out` (line 4). The author committed the run directory without force-adding the
matching evidence, so the following are tracked nowhere on the branch:

- `attempt-2/captures/preflight.out` (`5a244fe6…`)
- `attempt-2/logs/preflight.log` (`d200df44…`)
- `attempt-2/logs/server.log` (`9635d377…`)
- `attempt-2/logs/watcher.log` (`e3b0c442…`, empty)
- `attempt-1/preflight.out` (`fea3a9e6…`)

Consequences on the branch:

- `(cd attempt-2 && shasum -a 256 -c SHA256SUMS)` → 28 OK, 4 `FAILED open or
  read`, exit 1.
- `shasum -a 256 -c MANIFEST.sha256` → 58 OK, 5 unreadable, exit 1.
- `(cd attempt-1 && shasum -a 256 -c SHA256SUMS)` → 23 OK, 1 unreadable, exit 1.
- The central `dispatch: false` stdout and the driver log, which are the primary
  evidence a reviewer needs, are absent from the pushed record.

The live `deepthought2` copies of all five hash-match the manifests, so the
evidence is genuine. Fix: `git add -f` the five paths (or add a `!docs/r1/reports/**`
negation) and commit. No listed SHA-256 changes, so `RECORD.md` `99ed338c…`,
the binding `33d75823…` and `attempt-2/SHA256SUMS` `c67ee8bd…` all remain valid
after the force-add.

### B2 — HIGH / blocking: `RECORD.md` claims manifest verification that does not hold on the branch

`RECORD.md` §3 says: “`(cd attempt-2 && shasum -a 256 -c SHA256SUMS)`: 32/32 OK;
attempt 1: 24/24 OK”. On the pushed branch the results are 28/32 and 23/24
(Finding B1). This is an unsupported claim in the exact record under review.
It becomes true only after the B1 force-add; no edit to `RECORD.md` is needed,
which is why the recorded `RECORD.md` hash stays valid.

### M1 — MEDIUM: the identity receipt's affinity and artefact hashes are literals in the driver, not measurements from this run

In `run_aa_preflight2.sh`, `affinity` (`list(range(63))`), `gguf_sha256`,
`server_libraries_sha256` and `server_sha256` are hard-coded in the embedded
identity builder. `identity.json` and the admission capture inherit those
literals. The only per-run measured identity is `gguf_identity` and
`server_identity` (size/mtime/inode), which the watcher compares against the
supervisor probe. This preflight did not re-hash the 19.6 GB GGUF or the server
binary. The values match the spec pins, so they are correct as pinned identities,
but the coordinator should cite them as **spec pins**, not as fresh hash
measurements. The real affinity measurement is the separate
`server_cpus_allowed.txt` / `watcher_affinity.txt` pair, which does show `0-62`.

### L1 — LOW: `identity.json` alone is not the full watcher/server identity

`attempt-2/receipts/identity.json` has the server identity and static hashes but
no `watcher_pid`, `watcher_start_ticks`, `watcher_boot_id`, `route_state` or
`route_generation`. Those live fields are added by the watcher into
`admission_ready.json`, where I verified them. A reader must consult both files;
this is a documentation/schema clarity issue, not a mismatch.

### L2 — LOW: the post-run state captures are manual, not produced by the driver

`attempt_roots_after.txt`, `port_after.txt` and `tmux_after.txt` carry
`checked_utc=2026-12-04T20:07:11Z`, about 40 s after `AA_PREFLIGHT_EXIT`
(`20:06:31Z`). `run_aa_preflight2.sh` does not produce them; they were taken
separately. I re-confirmed all three states read-only on `deepthought2`, so they
are corroborated, but a future driver should emit them in `cleanup()`.

### L3 — LOW: “server window about 40 s” is inconsistent with the driver log

`RECORD.md` §2 says “Server window about 40 s in attempt 2”. The log shows
`AA_PREFLIGHT_START 20:06:21Z` to `AA_PREFLIGHT_EXIT 20:06:31Z` (10 s), with the
server ready at `20:06:26Z` and cleaned up by `20:06:29Z`. “About 40 s” is
overstated by roughly 4×. The log is authoritative and this does not affect the
PASS, but the sentence should be corrected if the record is re-cut; note that
editing `RECORD.md` changes its hash and cascades to the binding and manifest,
unlike the B1 fix.

### L4 — LOW: the preflight process's own affinity is not directly captured

The `0-62` claim for the preflight process rests on the `taskset -c 0-62` wrapper
in the command, not on a `taskset -pc` or `/proc/<pid>/status` sample of the
preflight PID. Server and watcher are directly captured. Adding a preflight-PID
sample would close this small gap.

## What I actually ran

- `git fetch origin --prune`; confirmed `origin/compute-20261204-02-aa-preflight`
  at `d53cf9cb8235247ea417fa631a48c551690ff61e`.
- `git worktree add -b compute-20261204-02-aa-preflight-review .review-aa-preflight
  origin/compute-20261204-02-aa-preflight`.
- `git show`/`git diff --name-status a8cda1942..d53cf9cb8` (scope), `git
  merge-base --is-ancestor`, `git show <rev>:<path> | shasum -a 256` for the spec
  at `a8cda1942` and `7840e31c`, and a Python loop over all 12 spec pins at
  `a8cda1942`.
- `shasum -a 256` on every file listed in the hash table above; `shasum -a 256 -c
  SHA256SUMS` in `attempt-1/` and `attempt-2/`; `shasum -a 256 -c
  MANIFEST.sha256` at the report root. Counted OK/unreadable entries.
- Python JSON comparison of `preflight.out` vs `RESULT.json.preflight`,
  `preflight.out.admission` vs `admission_ready.json`, all admission fields vs
  the spec, and the worker-runtime versions/digest.
- `grep`/`sed`/`diff` on `e2_aa_run.py` (`authorize()` and the `--preflight`
  path), `e2_route_watch.py`, `e2_route.py`, the binding, the bindings review and
  the two drivers; `git check-ignore -v` to identify the `*.log`/`*.out` cause.
- Read-only `ssh deepthought2` (BatchMode, no writes, no signals): hostname/time;
  `tmux has-session` for the exact session; `ss -ltn` for 18095; existence tests
  for the three attempt roots; a read-only `flock -n` on `gpu0.lock`; `nvidia-smi`
  GPU/application queries; `pgrep` for leftover server/watcher; `ls`/`sha256sum`
  of the dispatch receipt; `git rev-parse`/`status --porcelain` on the paper and
  harness checkouts; `sha256sum` of the external spec and driver; and per-file
  `sha256sum` of the live attempt-2 and attempt-1 trees to compare with the
  manifests (32/32 and basename parity).
- I did not run the preflight, run any test suite, start/stop any process, submit
  a job, or write anything on `deepthought2`.

## Re-check at `6fe039ab521314aba08f8f13b974032eda8b7bc6`

The coordinator pushed a fast-forward of the deliverable (no force-push) that
force-added the five ignored files and corrected the server-window line. I
re-fetched, verified the exact tip from a detached worktree, and independently
verified a fresh `git archive` of the tip.

### What changed

`git diff --name-status d53cf9cb8..6fe039ab` shows exactly eight paths, all
inside `docs/r1/reports/e2_aa_preflight_20261204/`:

- added: `attempt-2/captures/preflight.out`, `attempt-2/logs/preflight.log`,
  `attempt-2/logs/server.log`, `attempt-2/logs/watcher.log`,
  `attempt-1/preflight.out`;
- modified: `RECORD.md` (one line: server window now 10 s,
  `20:06:21–20:06:31Z`), `E2_AA_PREFLIGHT_BINDING_20261204.md` (RECORD hash),
  `MANIFEST.sha256` (binding and RECORD hashes).

No path outside the deliverable directory changed. `main` remains
`a8cda1942f612de26a797c0ccefbf10276d7413f`; the spec bytes remain `b6985e0d…`;
the 12 spec pins still match `main`.

### Manifest verification on the exact tip

From a fresh `git archive 6fe039ab521314aba08f8f13b974032eda8b7bc6
docs/r1/reports/e2_aa_preflight_20261204 | tar -x` (64 files):

- `(cd attempt-2 && shasum -a 256 -c SHA256SUMS)` → **32/32 OK**, exit 0.
- `(cd attempt-1 && shasum -a 256 -c SHA256SUMS)` → **24/24 OK**, exit 0.
- `shasum -a 256 -c MANIFEST.sha256` → **63/63 OK**, exit 0.

Hashes recomputed from that archive:

| Object | SHA-256 |
| --- | --- |
| `RECORD.md` | `49b42cd486b72780e106feea8dab0f0e943c036b0794bfc38cf9f770fc9e3631` |
| `E2_AA_PREFLIGHT_BINDING_20261204.md` | `9f32c985bb606b89f652628a54dc257d09257795c77a3c120d6fbcc1e3331243` |
| `MANIFEST.sha256` | `77d376696925c6be8c5f9f76013916e2fc0fcd7debc88eb61da0037974c9c41b` |
| `attempt-2/SHA256SUMS` | `c67ee8bdb2aeeb9badab17f5e56363fc674ead0fd995ecf1ec2f464e00a50300` (unchanged) |
| `attempt-1/SHA256SUMS` | `48373952d21b0c97320dd3499f1920dde437150f38a133e23b75c88193e4e4d8` (unchanged) |

The five restored files hash to the values already recorded in the old
manifests: `preflight.out` `5a244fe6…`, `preflight.log` `d200df44…`,
`server.log` `9635d377…`, `watcher.log` `e3b0c442…` (empty), and
`attempt-1/preflight.out` `fea3a9e6…`. The new root manifest references the new
binding (`9f32c985…`) and new RECORD (`49b42cd4…`); the new binding still
contains the four exact lines `Code-Commit: 075af61f…`,
`Spec-SHA256: b6985e0d…`, `Verdict: ACCEPTED`,
`Attempt-ID: 20261204T0000Z-aa01`, still hashes `RECORD.md` at `49b42cd4…`, and
its path still matches `docs/r1/reports/[A-Za-z0-9_]+/[A-Z0-9_]+\.md`.

### B1/B2 closure

- **B1 closed.** The four attempt-2 files and the attempt-1 `preflight.out` are
  now tracked. The exact archive has 64 files and all three manifests verify.
  The `.gitignore` rules still exist, but they no longer hide these files.
- **B2 closed.** `RECORD.md` §3's 32/32 and 24/24 claim is now true on the
  branch (and 63/63 at the root). The server-window sentence now reads 10 s,
  consistent with `preflight.log` (`AA_PREFLIGHT_START 20:06:21Z` to
  `AA_PREFLIGHT_EXIT 20:06:31Z`).

### Residual note (non-blocking)

The coordinator's message and the commit message say an evidence-scope paragraph
for M1/L2/L4 was added, but it is **not in the commit**. `RECORD.md` is still
133 lines; `git diff d53cf9cb8..6fe039ab -- RECORD.md` shows only the
server-window line. M1 (identity hashes/affinity are literals in the driver),
L2 (manual post-run captures) and L4 (preflight PID affinity not sampled)
therefore remain open as advisory notes. They do not affect the preflight
evidence, the manifest verification, or `authorize()`, so they do not block
acceptance; the coordinator should not describe them as documented in the
record.

### Current host state (re-confirmed read-only)

At `2026-12-04T20:15:34Z`: the tmux session is absent, port 18095 has no
listener, all three attempt roots are absent, `gpu0.lock` is free, card 0 is
`0 MiB / 46068 MiB`, and no `llama-server` or `e2_route_watch.py` process
remains. The only GPU process is the foreign `pid 847292` on card 1.

### Coordinator notes

The record is now usable for the launch note at the re-checked hashes above.
Treat the GGUF/server hashes as spec pins (M1) and cite the separate `0-62`
`/proc` captures, not the `identity.json` `affinity` list, as the affinity
evidence. The admission/preflight content checks and the attempt-1 superseded
explanation from the initial review are unchanged and still hold.

FINAL VERDICT: ACCEPTED @ 6fe039ab521314aba08f8f13b974032eda8b7bc6
