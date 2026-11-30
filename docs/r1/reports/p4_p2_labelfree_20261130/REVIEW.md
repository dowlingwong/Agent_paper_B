# Tier-E re-check (r2) — P.4 phase-2 early label-free preflight (`compute/20261130-16`)

- **Reviewer:** fresh independent Tier-E reviewer
- **Date/time (UTC):** 2026-11-30T13:33Z
- **Reviewed tip:** `0a122eb9d2a0e5ecf45f3febba79d38e831b3a12`
- **Deliverable branch:** `compute-20261130-16-p4-p2-labelfree`
- **Unit base:** `957f4fe73a71710386f59f3eb747e0ffaad870b1` (`origin/main` at dispatch)
- **Review worktree:** `.worktrees/p4-p2-review-r2`, created from the reviewed tip on branch
  `compute-20261130-16-p4-p2-labelfree-review-r2`. The deliverable worktree was not modified.
- **Prior review:** `ACCEPTED WITH MINORS @ 7df0caf2aed348535b66af6f1e959861a052a697` (review commit
  `c111356a8677f9bdcb1646df3b50ea0d12b4fa2b`); this addendum re-checks the applied fixes at the new
  tip, attempt `d`.

## Scope and commands run

I re-checked the corrected tip `0a122eb9d2a0e5ecf45f3febba79d38e831b3a12`, which replaces the `c`
captures with attempt `d`, adds the synthetic tree-entry fixture and bound-host assertions in driver
`ee8884c7c`, and applies the prior review's record fixes.

Commands and checks run (read-only against the deliverable and the host):

```text
git fetch origin
git worktree add -b compute-20261130-16-p4-p2-labelfree-review-r2 .worktrees/p4-p2-review-r2 0a122eb9
git diff --stat/--name-status 7df0caf..0a122eb9
git log --oneline --reverse 7df0caf..0a122eb9
git merge-base --is-ancestor ee8884c7c 0a122eb9
git diff ee8884c7c:.../preflight.py 0a122eb9:.../preflight.py
cd docs/r1/reports/p4_p2_labelfree_20261130/captures && sha256sum -c SHA256SUMS.txt
python3 (independent JSON parsing of preflight_record.json, all case receipts, specs)
git cat-file blob / git ls-tree at CODE 957f4fe7 and published main bcc787b3e
ssh ada_server (read-only: nvidia-smi, tmux ls, sha256sum, python3 -c json, stat, ps, taskset -pc)
```

## Prior minors — all resolved

1. **Resolved (prior minor 1, `<tip>` placeholder).** `RECORD.md:10-12` no longer contains a
   placeholder; it identifies the reviewed tip as the commit containing the record (the reviewed
   commit `0a122eb9` is exactly that commit). No literal `<tip>` remains
   (`grep -n '<tip>' RECORD.md` returns nothing).
2. **Resolved (prior minor 2, load average).** `RECORD.md:65` now says
   `13.10 14.14 13.34`; `captures/host_receipt.json` and `captures/preflight_record.json` both
   contain `"loadavg": "13.10 14.14 13.34 7/12106 309442"`.
3. **Resolved (prior minor 3, attempt-b wall clock).** `RECORD.md:129` now says attempt `b` was
   `68.6 s`; the live `/data1/zli538/paperb_p4_p2_20261130/b/preflight_record.json` has
   `result = PASS`, `wall_clock_s = 68.6`, 14 cases. Attempt `c` remains 66.6 s, attempt `d` 72.7 s.
4. **Resolved (prior minor 4, raw label-block read).** The `source_label_changed` case now uses
   `synthetic_label_entry` (`preflight.py:128-136`): `git hash-object -w --stdin` with fixed
   content `synthetic P.4 tree-entry fixture\n`, then
   `git update-index --add --cacheinfo 100644,<blob>,<SOURCE_BLOCK>`; `isolated_case(..., add_all=False)`
   (`preflight.py:263-285,482-485`) skips `git add -A` for this case. `flip_byte` is no longer
   called on `SOURCE_BLOCK`. On the live `d` fixture, the mutant commit
   `b01b324ee4084750ba9dd3100ed8abcf3190511f` has tree entry
   `100644 blob 1fb364aa042407e91bd0ad242f8949dbaf60c0fc` for
   `docs/r1/reports/b2_audit_20261119/label_block.jsonl`; `git cat-file -p` of that blob is exactly
   `synthetic P.4 tree-entry fixture`. The working-tree raw block is unchanged
   (`sha256 = cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca` at both CODE and the
   fixture worktree). The driver now pins the signed blob `SOURCE_BLOB =
   8f517f7abc66df04253f08f90d7459943dec737c` and `source_ok` (`preflight.py:598-601`) requires
   exact equality, not just format.
5. **Resolved (prior minor 5, host/account/GPU assertions).** `preflight.py:351-362` now refuses a
   host other than `ucrtasl`, an account other than `zli538`, a GPU model other than
   `NVIDIA RTX 6000 Ada Generation`, and a card with more than 1,024 MiB used. The live `d` host
   receipt is `ucrtasl`, uid 1008 / `zli538`, RTX 6000 Ada 49,140 MiB, 5 MiB used, no compute
   process at start or end, so the assertions pass on the recorded run.

## Findings

### 1. Note — `RECORD.md` identifies the reviewed tip by self-reference rather than a literal SHA

`RECORD.md:10-12` says “the reviewed tip is the commit that contains this file (driver commits
`f45c97e1`, `02016661`, `8c904ec2`, `ee8884c7`, then this record)”. This is unambiguous at the
reviewed commit (`0a122eb9`) and the prior `<tip>` placeholder is gone, but the record still does
not print the literal tip SHA. This is a documentation style note, not a defect; the review itself
records the exact tip.

### 2. Note — `opened_label_files: 0` and `label_read: false` remain self-declarations

The engine still returns `"opened_label_files": 0` as a hardcoded constant
(`r1/c3/train/p4_phase2.py:206`), and the driver still hardcodes `label_read: false`,
`partition_open: false`, `sft_step: false`, `gpu_training: false`
(`preflight.py:402-405`). The label-free claim now rests on (a) the engine's preflight path using
`git ls-tree` for the label tree entry and reading only `traindev/RECEIPT.json` metadata, and
(b) the synthetic positive roots containing no partition bodies. It is not a runtime open audit.
This is an evidence-strength caveat, not a new defect; the explicit raw-block read is gone.

### 3. Note — non-label fixture cases still run `git add -A` over a worktree containing the raw block

`isolated_case` keeps `add_all=True` for `plan_changed`, `classification_changed`,
`freeze_changed` and `split_changed` (`preflight.py:468-486`), so `git add -A` runs over a fixture
worktree that contains the raw `label_block.jsonl`. The driver does not explicitly read, parse or
rewrite that file, and `source_label_changed` uses `add_all=False`, so the prior defect is fixed.
If “no label value was opened” is read at the syscall level, git plumbing may still stat/hash the
file; no label value is emitted or used. This is a residual wording caveat, not a blocking defect.

### 4. Note — `launch_d.sh` is hashed in the record but not part of the 70-file seal; `c` is replaced in the repository and preserved on the host

`captures/` has 71 files: the 70 in `SHA256SUMS.txt` plus `launch_d.sh`. `RECORD.md:110-113`
explicitly says `launch_d.sh` is hashed but outside the seal. The repository now carries the `d`
captures (the old `launch_c.sh` is renamed to `launch_d.sh`); the live host still has all of
attempts `a`, `b`, `c` and `d`, with `c`'s 70/70 seal (`SHA256SUMS.txt` sha256
`1c1533f009954cdaa15315c1c958ee655ff63a1a90c24c113b87150e761be736`) and `b`'s record (68.6 s,
no seal) preserved. This matches the record's attempt history and is not a deletion of the
reviewed `c` evidence from the host.

### 5. Note — the published main at the call is `bcc787b3e`, two commits after the unit base

`RECORD.md:5-9` records the dispatch base `957f4fe7` and the driver clone's published main
`bcc787b3e` at the call. `git diff --stat 957f4fe7..bcc787b3e` shows only
`docs/r1/reviews/P4_PHASE2_TEST_SKIP_REVIEW_20261130.md` and
`r1/tests/test_trackp_p4_phase2.py` (24 insertions), so no protected authority path moved. The
real-origin receipt correctly reports `paper_commit = 957f4fe7`, `published_main =
tracking_main = bcc787b3e`, and `pinned_plan_sha256 = published_plan_sha256 = 46bf44bb…`. This is
the allowed published-ancestry case, not a defect. The unit did not push main; the delivered tip
`0a122eb9` is not an ancestor of `origin/main` (not merged yet), as expected.

## Verification detail

### Tip, ancestry and diff scope (pass)

- `git diff --stat 7df0caf..0a122eb9` reports 32 changed files, 336 insertions, 285 deletions; every
  path is under `docs/r1/reports/p4_p2_labelfree_20261130/` (record, driver, captures). No `r1/`
  or other repository code is changed by this unit.
- The tip's parent is `ee8884c7c8090ada61bfa5a08018ff04d9cfe4da`; the driver commit is an ancestor
  of the tip, and the driver file at `ee8884c7c` and at the tip is identical at
  `0b84bf9d98eb0e5606e1dc43e1534d464b62a6fa615ccf292947cc018efeff21` (the prior `7df0caf` driver
  was `b2601916…`).
- `git ls-remote origin refs/heads/compute-20261130-16-p4-p2-labelfree` returns exactly
  `0a122eb9d2a0e5ecf45f3febba79d38e831b3a12`; `origin/main` is
  `bcc787b3ef33115c20cdb4aeedb5552a661471a` (the published main at the call, from an unrelated
  task's merge, not a unit main push).
- No pure deletion in the range (`git diff --diff-filter=D` empty); the only removed path is the
  expected rename `captures/launch_c.sh` → `captures/launch_d.sh` (R090), reflecting the `d`
  attempt. The unit history from `7df0caf` is linear (`ee8884c7c`, `0a122eb9d`) — no force push.
- No credential-read pattern found: the driver clones the public
  `https://github.com/dowlingwong/Agent_paper_B.git` (`preflight.py:37,413`), with no token,
  password, secret, SSH-key or `.netrc` access. The record is in English.

### Seal and RECORD hashes (pass)

`cd docs/r1/reports/p4_p2_labelfree_20261130/captures && sha256sum -c SHA256SUMS.txt`:
exit 0, 70 `OK`, 0 failures. The same command on the live host `d` cap: exit 0, 70 `OK`.

| Artifact | sha256 | Match |
|---|---|---|
| `captures/preflight_record.json` | `0888e1de50bccd70c84f8d65fc1fd3c444c8eacf530da3c794bbc6b18710120a` | RECORD + host |
| `captures/SHA256SUMS.txt` | `3d004f2fb64015e3f01a71cca45db0934f72fdc743e216710f1c617457e4f2b5` | RECORD + host |
| `captures/cases/published_origin/receipt.json` | `0f7cb8713153f7248f527593edf4809af43af2111e2b66240341ba1e23d71010` | RECORD + host |
| `captures/specs/empty.json` | `fc40aca7eeb65451ec9205bddd2159e321f9b47973a0ce127a71a53f36e364d3` | RECORD + host |
| `captures/host_receipt.json` | `ac93b0cedfcbfcbe02e0e539951e344169917dcfcbf19be5879aab5c24a8e5e2` | RECORD + host |
| `captures/launch_d.sh` | `2c13e23f4e4cc3e06f962b855915db349ea37bc50f28ff30a6f4601bf8872ccd` | RECORD + host |
| `preflight.py` | `0b84bf9d98eb0e5606e1dc43e1534d464b62a6fa615ccf292947cc018efeff21` | RECORD + host |

All 14 `case.json` files' `stdout_sha256`/`stderr_sha256`/`receipt_sha256` match the actual case
files; the rc-0 `stdout.json` parses to the same object as `receipt.json`.

### Preflight record (pass)

Independent parse of `captures/preflight_record.json`:

- `result: PASS`, `wall_clock_s: 72.7`, `schema: r1_p4_phase2_labelfree_preflight/1`,
  `code: 957f4fe73a71710386f59f3eb747e0ffaad870b1`, `label: ENGINEERING_ONLY`.
- 14 cases. rc 0 exactly for `published_origin`, `plan_append`, `synthetic_receipts`; rc 2 for the
  other 11. Every refusal message matches the runbook-required reason:
  `plan_changed` → `removed or changed a pinned P.4 PLAN line`;
  `classification_changed`/`freeze_changed`/`split_changed` → `differs from evidence authority`
  with the named file; `source_label_changed` → `source label block differs`;
  `unreachable_origin` → `could not fetch published origin/main`;
  `checkout_mismatch` → `phase-2 checkout differs from the pinned commit`;
  `receipt_bytes_changed` → `sweep1: altered or out-of-scope train/dev receipt`;
  `receipt_wrong_stage`/`receipt_wrong_outputs` → `g5: altered or out-of-scope train/dev receipt`;
  `evidence_no_t1_release` → `R1-T1-LABELS-UNSEAL is absent from published main`.
- All three rc-0 receipts have `opened_label_files: 0`.
- `plan_append`: `published_main = 4af4cf73fa2fae963510b4a5034325fb90ef2648`,
  `tracking_main = 957f4fe73a71710386f59f3eb747e0ffaad870b1`, `pinned_plan_sha256 =
  46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7`,
  `published_plan_sha256 = f8cb2949e20158d95030a34066ef87bd5ac07409afd082527f3a3d40b780cfa4`.
  The 11-entry `protected_sha256` map is identical to `published_origin` and `synthetic_receipts`;
  only the published main and published PLAN digest advance.
- `published_origin` receipt: `schema = trackp_p4_phase2_guard_preflight/v1`;
  `label = ENGINEERING_ONLY`; `paper_commit = 957f4fe7`; `published_main = tracking_main =
  bcc787b3e`; `opened_label_files = 0`; `t1_release_published = false`;
  `t1_release_committed = false`; `spec_sha256 = fc40aca7…`.
- All 11 `protected_sha256` entries equal `sha256(git cat-file blob bcc787b3e:<path>)`, and all 11
  also equal the CODE blobs (the two intervening commits touched no protected path). This includes
  `r1/c3/release.py = 5b5f6d4f…`, `r1/c3/gate.py = a3f7d002…`,
  `r1/c3/gate_input_builder.py = 0feed789…`, split v2 `4dd46796…`, label freeze `d0c8d10a…`, and
  classification `bb6d891c…`.
- `source_label_tree_entry = 100644 blob
  8f517f7abc66df04253f08f90d7459943dec737c\tdocs/r1/reports/b2_audit_20261119/label_block.jsonl`;
  `git ls-tree bcc787b3e -- docs/r1/reports/b2_audit_20261119/label_block.jsonl` returns exactly
  that line (and the CODE tree entry is the same).
- `pinned_plan_sha256 = published_plan_sha256 = 46bf44bb…`, equal to the sha256 of PLAN at both
  CODE and `bcc787b3e`.

### Synthetic positive, negatives and evidence case (pass)

- `captures/cases/synthetic_receipts/receipt.json` has `metadata_receipt_probes` for exactly
  `sweep1`, `sweep2`, `g5`; each probe's `receipt_sha256` equals the actual synthetic
  `RECEIPT.json` sha256 and each `partition_sha256` equals that receipt's declared
  `label_block.traindev.jsonl` output digest.
- The synthetic roots contain only `RECEIPT.json` metadata and `spec.json`; no
  `label_block.traindev.jsonl` (or test `.jsonl`) body exists. Each synthetic receipt has
  `stage: traindev` (positive and bytes/outputs cases), `counts.evaluation_rows: 0`, the correct
  source/tier, and only dummy digests; table/index paths point at absent synthetic locations.
- `receipt_bytes_changed` changes only the sweep1 receipt bytes (spec digest mismatch); refuses
  `sweep1: altered or out-of-scope train/dev receipt`. `receipt_wrong_stage` sets all stages to
  `test`; refuses `g5`. `receipt_wrong_outputs` adds `label_block.test.jsonl` to all output
  rosters; refuses `g5`.
- `captures/cases/evidence_no_t1_release/` contains only `case.json`, `stderr.txt`, `stdout.json`;
  `out_absent` does not exist. The case command is
  `--variant pooled --out <case>/out_absent --preflight-receipt
  <case>/../published_origin/receipt.json` with no `--preflight`, and the refusal is
  `R1-T1-LABELS-UNSEAL is absent from published main`.

### Synthetic tree-entry fixture (pass)

- `preflight.py:128-136` writes the synthetic blob with `git hash-object -w --stdin` and points the
  index entry at it with `git update-index --add --cacheinfo`; it never opens
  `label_block.jsonl`. `isolated_case` is called with `add_all=False` for this case
  (`preflight.py:482-485`), so `git add -A` does not run over the raw block.
- On the live `d` fixture, the mutant commit is
  `b01b324ee4084750ba9dd3100ed8abcf3190511f` (“fixture: original source label tree entry points
  at a synthetic object”). Its tree entry for the label block is
  `100644 blob 1fb364aa042407e91bd0ad242f8949dbaf60c0fc`; the blob content is
  `synthetic P.4 tree-entry fixture`. The fixture worktree's raw block remains the CODE content
  (`sha256 = cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca`).
- The engine refuses the mutant for `P.4 source label block differs from the signed freeze in the
  checkout or published main`; the driver pins `SOURCE_BLOB = 8f517f7…` and `source_ok` requires
  exact equality (`preflight.py:598-601`), and the engine pins the same blob at
  `r1/c3/dataset.py:223-224,244-250`.

### Driver audit (pass with notes)

- The driver still runs the formal module (`python -B -m r1.c3.train.p4_phase2 sft-data`), not a
  reimplementation (`preflight.py:182-191`).
- It asserts refusal reasons, not just rc: `expect` checks `needle in stderr_tail`
  (`preflight.py:238-244`); each negative passes a specific needle.
- It writes only under the fresh `--cap` (rejects an existing cap at `preflight.py:334-335`),
  seeds a local bare fixture origin and per-case clones under that cap
  (`preflight.py:247-285`), and points the unreachable-origin case at a non-existent local path
  (`preflight.py:496`). It never pushes to the real GitHub origin.
- The lease is real: `os.open(lock_path, O_CREAT|O_RDWR)` then
  `fcntl.flock(fd, LOCK_EX|LOCK_NB)` at `preflight.py:368-372`; the fd is stored and held for the
  process lifetime. The host receipt records
  `{"path": "/data1/zli538/r1_locks/gpu2.lock", "fd": 3}`; the host lock file exists.
- The host assertions are effective (`preflight.py:351-362`): hostname `ucrtasl`, account
  `zli538`, GPU model `NVIDIA RTX 6000 Ada Generation`, and `memory_used_mib <= 1024`.
- No path opens a released train/dev partition, evaluation file, model or tokenizer: the fixture
  cases only mutate authority files or a synthetic tree entry; the synthetic cases write/read
  `RECEIPT.json` metadata and point unused table/index paths at absent locations;
  `evidence_no_t1_release` fails at the T1 authorization check (`p4_phase2.py:154-155`) before
  `build_data` creates its output (`p4_phase2.py:383-388`).

### Read-only host check (pass)

Via `ssh ada_server` as `zli538`:

- `hostname -s = ucrtasl`, `id -un = zli538`, uid 1008, 96 CPUs.
- `nvidia-smi -i 2` UUID `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada, 49,140 MiB,
  5 MiB used, 0 %; no compute process on card 2 at check time.
- `/data1/zli538/paperb_p4_p2_20261130/d/preflight_record.json` sha256 `0888e1de…`;
  `d/SHA256SUMS.txt` `3d004f2f…`; `d/cases/published_origin/receipt.json` `0f7cb871…`;
  `d/specs/empty.json` `fc40aca7…`; `d/host_receipt.json` `ac93b0ce…`; `d/launch_d.sh`
  (repository `launch_d.sh`) `2c13e23f…`. All equal the repository copies.
- `sha256sum -c SHA256SUMS.txt` in the live `d` cap: exit 0, 70/70 `OK`.
- Attempt `a` is empty (0 entries); `b` has its own `preflight_record.json` (`PASS`, 68.6 s,
  14 cases) and no `SHA256SUMS.txt`; `c` is preserved with its 70/70 seal
  (`1c1533f0…`); `d` is the sealed record.
- `tmux ls` shows only `d3a-prod-ada-20261129-a02`; no `p4-p2-labelfree` session is running.
- `/data1/zli538/paperb_p4_20261127/venv/bin/python` reports Python 3.12.10; `freeze.txt` sha256
  `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08`; harness HEAD
  `897d83c8efa364ec2fdd37288241cc42e01d7274`, clean.
- D.3a is still on card 7: UUID `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, pid 2017115
  (`llama-server`, `paperb_d3a_20261129`), affinity `64-79`; `ps` shows no other Paper B process
  on the host. This matches the record's CPU-set claim (0–7 for this preflight, 64–79 for D.3a).

## What is proven

- The reviewed tip is exactly the deliverable branch head, the unit's changes are docs/report-only,
  and driver commit `ee8884c7c` is an ancestor of the tip with the same driver bytes as the
  reviewed tip.
- The 14-case guard matrix produced exactly 3 rc-0 and 11 rc-2 outcomes, with every refusal
  matching the runbook-required reason.
- The real-origin receipt has the required schema/label/commit, `opened_label_files: 0`,
  `t1_release_published: false`, `t1_release_committed: false`, and all 11 protected digests match
  both the published main `bcc787b3e` and CODE `957f4fe7`.
- The label tree entry in the receipt is the actual signed blob
  `8f517f7abc66df04253f08f90d7459943dec737c` at both CODE and `bcc787b3e`.
- The PLAN-append case advances only the published main/PLAN side; the tracking ref and the pinned
  protected digests remain at CODE.
- The synthetic positive has all three metadata probes and no partition bodies; the three receipt
  negatives refuse for the declared reasons; `evidence_no_t1_release` does not create its output.
- The `source_label_changed` case now uses a synthetic blob tree entry without reading or
  rewriting the raw label block; the live fixture commit and working tree confirm this.
- The capture seal is 70/70 both in the repository and on the host `d` cap; all seven RECORD hash
  rows match; the host identity, card 2 UUID, runtime, env3 freeze, harness pin and D.3a card-7
  placement are as recorded.
- Attempts `a`, `b`, `c` and `d` are all preserved on the host (`a` empty, `b` record only, `c`
  sealed 70/70, `d` sealed 70/70); no `p4-p2-labelfree` tmux session remains.
- The unit did not push main; `origin/main` is `bcc787b3e`, and the two commits after the dispatch
  base touch only a review document and a test file, not a protected authority path. The reviewed
  tip is not an ancestor of `origin/main` (not merged yet), as expected.

## What is not proven

- This is **not** the post-release bound-spec final pass: it does not set
  `phase2_second_guard_preflight_sha256`, does not prove the final launch-commit path, and does
  not prove `t1_release_published`/`t1_release_committed` true.
- `opened_label_files: 0` and `label_read: false` remain hardcoded self-declarations; the
  label-free claim rests on code inspection (the engine's `git ls-tree` and `RECEIPT.json`
  metadata-only path) and the synthetic fixture, not a syscall/open audit.
- Non-label fixture cases still run `git add -A` over a worktree containing the raw (unchanged)
  label block; the driver does not explicitly read or parse it, but git plumbing may stat/hash the
  file.

FINAL VERDICT: ACCEPTED @ 0a122eb9d2a0e5ecf45f3febba79d38e831b3a12
