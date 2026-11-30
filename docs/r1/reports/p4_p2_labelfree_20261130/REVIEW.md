# Tier-E review — P.4 phase-2 early label-free preflight (`compute/20261130-16`)

- **Reviewer:** fresh independent Tier-E reviewer
- **Date/time (UTC):** 2026-11-30T13:24Z
- **Reviewed tip:** `7df0caf2aed348535b66af6f1e959861a052a697`
- **Deliverable branch:** `compute-20261130-16-p4-p2-labelfree`
- **Baseline:** `957f4fe73a71710386f59f3eb747e0ffaad870b1` (`origin/main` at dispatch)
- **Review worktree:** `.worktrees/p4-p2-review`, created from the reviewed tip on branch
  `compute-20261130-16-p4-p2-labelfree-review`. The deliverable worktree was not modified.
- **Verdict:** ACCEPTED WITH MINORS (see findings 1–5)

## Scope and commands run

I reviewed the claim of a PASS of the early P.4 phase-2 label-free preflight on Ada card 2,
`GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, as `zli538`, from published CODE `957f4fe73`,
using the formal `r1.c3.train.p4_phase2 sft-data --preflight` entry point with an empty-source
spec and the 14-case guard matrix.

Commands and checks run (all read-only against the deliverable and the host):

```text
git fetch origin
git worktree add -b compute-20261130-16-p4-p2-labelfree-review .worktrees/p4-p2-review 7df0caf
git diff --stat/--name-status 957f4fe7..7df0caf
git log --oneline --reverse 957f4fe7..7df0caf
git merge-base --is-ancestor 957f4fe7 7df0caf
git merge-base --is-ancestor 8c904ec20 7df0caf
git diff 8c904ec20:.../preflight.py 7df0caf:.../preflight.py
git ls-remote origin refs/heads/main refs/heads/compute-20261130-16-p4-p2-labelfree
cd docs/r1/reports/p4_p2_labelfree_20261130/captures && sha256sum -c SHA256SUMS.txt
python3 (independent JSON parsing of preflight_record.json, all case receipts, specs)
git cat-file blob / git ls-tree at CODE for every protected path and the label block
ssh ada_server (read-only: nvidia-smi, tmux ls, sha256sum, python3 -c json, stat, ps, taskset -pc)
```

## Findings

### 1. Minor — RECORD.md leaves a literal `<tip>` placeholder in the deliverable-branch line

`RECORD.md:7` reads:

```text
- **Deliverable branch:** `compute-20261130-16-p4-p2-labelfree` @ `<tip>` (driver commit
```

`grep -n '<tip>' docs/r1/reports/p4_p2_labelfree_20261130/RECORD.md` returns line 7. The record
therefore does not state the reviewed tip `7df0caf2aed348535b66af6f1e959861a052a697`. This is a
documentation defect, not an evidence-integrity defect; the branch head and the record's own
commit are at the reviewed tip. The lead confirmed this is a known one-line fill to be applied in
a follow-up commit.

### 2. Minor — RECORD.md records a load average that does not match the captured host receipt

`RECORD.md:54` says “load 10.43/11.84/12.76 at start”. The attempt-`c` capture
`captures/host_receipt.json` and `captures/preflight_record.json` both record
`"loadavg": "13.22 12.85 12.63 23/12168 207435"`. The attempt-`b` host receipt records
`10.92 10.54 11.89 6/12077 183506`; neither attempt matches the RECORD line. This is a factual
record error, not a capture error: the sealed host receipt is internally consistent and matches
`preflight_record.json`.

### 3. Minor — RECORD.md attributes attempt-b's wall clock to 66.6 s; attempt b was 68.6 s

`RECORD.md:104` says attempt `b` produced `preflight_record.json` “(`PASS`, 66.6 s)”.
On the live host, attempt `b` (`/data1/zli538/paperb_p4_p2_20261130/b/preflight_record.json`)
has `result = PASS`, `wall_clock_s = 68.6`, 14 cases; attempt `c` is the 66.6 s run. The attempt
history is otherwise accurate (`a` is empty; `b` has a record and no `SHA256SUMS.txt`; `b`'s
`run_b.log` shows the sealing `PermissionError` on a checked-in unreadable fixture file; `c`
is sealed 70/70). This is a transcription error only.

### 4. Minor (material overstatement and runbook deviation) — the fixture builder reads the real label block, while RECORD.md says no label value was opened

`RECORD.md:10-11` states: “No label value, partition, evaluation file, model or tokenizer was
opened (`opened_label_files: 0`; the synthetic probe roots contain no partition body).”

The driver's `source_label_changed` case calls `flip_byte(w, SOURCE_BLOCK)` at
`preflight.py:458-460`, and `flip_byte` does `path.read_bytes()` /
`path.write_bytes()` at `preflight.py:117-123`. `SOURCE_BLOCK` is
`docs/r1/reports/b2_audit_20261119/label_block.jsonl` (`preflight.py:44`). At CODE that blob is
652,017 bytes and its first row contains `delta_label`, `se_label` and `soft_parameters` — i.e. it
is the raw sweep-1 label block. The fixture therefore opens and reads a label-bearing file to
construct the negative case.

The runbook is explicit for this row: “In a tree-entry negative case point it to a synthetic
object. Preserve the original raw label block.”
(`docs/r1/runbooks/P4_PHASE2_LABEL_FREE_PREFLIGHT_20261130.md:92`). The driver instead mutates the
raw block in a throwaway clone. The published original is preserved by the clone, and the formal
engine does not open the block: `p4_phase2.py:126` obtains it with `git ls-tree` (tree entry only),
and `_receipt` (`p4_phase2.py:136-150`) reads only `traindev/RECEIPT.json`. The guard still refuses
for the right reason (`P.4 source label block differs from the signed freeze in the checkout or
published main`). However, the blanket “no label value … was opened” claim is overstated at the
unit level and the fixture method departs from the runbook. The core PASS stands; the record
sentence and the fixture method should be corrected in a follow-up.

### 5. Minor — the driver records but does not assert the host/account/model/free-memory attestation

The runbook's Ada block asserts `hostname -s = ucrtasl` and `id -un = zli538`
(runbook lines 31–32). The driver checks the harness pin/cleanliness, env3 freeze, GPU index/UUID
and absence of compute processes (`preflight.py:327-342`), and records hostname, uid, user, model
and memory (`preflight.py:366-371`), but it has no assertion for hostname, user, GPU model or a
free-memory threshold. The captured host receipt is correct (`ucrtasl`, uid 1008, `zli538`,
RTX 6000 Ada 49,140 MiB, 5 MiB used, no compute processes at start or end), so this run's
attestation is sound; the gap would matter only for a run from a different host/account.

### 6. Note — `opened_label_files: 0` and `label_read: false` are self-declarations, not runtime measurements

`p4_phase2.py:206` returns `"opened_label_files": 0` as a hardcoded constant, and
`preflight.py:378-381` hardcodes `label_read`, `partition_open`, `sft_step` and `gpu_training` to
false. The label-free claim is therefore supported by code inspection (the preflight path uses
`git ls-tree` for the label tree entry and reads only `RECEIPT.json` metadata) and by the absent
synthetic partition bodies, not by a syscall/open audit. This is a note on evidence strength, not
a contradiction of the result.

### 7. Note — the driver's tree-entry assertion is weaker than the engine's

`source_ok` (`preflight.py:574-576`) checks only the `100644 blob <40-hex>\t<path>` format, not
the signed blob `8f517f7abc66df04253f08f90d7459943dec737c`. The engine pins the exact blob at
`r1/c3/dataset.py:223-224,244-250`, and I independently verified the receipt's tree entry equals
`git ls-tree 957f4fe73 -- docs/r1/reports/b2_audit_20261119/label_block.jsonl`. The capture is
correct; the driver assertion is simply weaker than the engine guard it is exercising.

### 8. Note — `launch_c.sh` is hashed in RECORD.md but is not inside the 70-file seal

`captures/` contains 71 files: the 70 files listed in `SHA256SUMS.txt` plus `launch_c.sh`.
`sha256sum -c SHA256SUMS.txt` is 70/70 `OK`, exit 0, both in the repository and in the live `c`
cap. `launch_c.sh`'s recorded hash `8a0c20bc303521c35c37e89dc7f52d81942172d5ac981dbe240e566e5a8714b2`
matches both the repository copy and the host copy. RECORD.md does not claim `launch_c.sh` is
sealed, so this is only a completeness note.

### 9. Note — the “before reading receipt metadata” property of the PLAN refusal is not instrumented

The runbook's PLAN row says “Exit 2 before reading receipt metadata.” The driver asserts the
refusal reason (`preflight.py:225-231,444-465`) but the empty-source spec contains no receipt
metadata to observe, so the captured evidence proves the refusal reason, not the ordering. The
engine code does check the PLAN rule inside `_authority` before any receipt read
(`p4_phase2.py:108-133,197-204`), so the behavior is consistent; this is a note on what the
capture itself proves.

### 10. Note — `origin/main` advanced during the review by an unrelated merge; the unit did not push main

At the preflight call (2026-11-30T13:11:47Z) `origin/main` was
`957f4fe73a71710386f59f3eb747e0ffaad870b1`, which is the `published_main` in the capture. During
this review `origin/main` advanced to `bcc787b3ef33115c20dcdb4aeedb5552a661471a`
(`2026-11-30 14:20:19 +0100`), a merge of `local-20261130-20-p4-test-skip` (`02f0c5c2f`) that
starts from `957f4fe7` and does **not** contain this unit's tip (`git merge-base --is-ancestor
7df0caf2a origin/main` is false). This is an unrelated task's publication, not a main push by this
unit; the unit's branch is still based on `957f4fe7`, and the capture's `published_main` is
accurate for its call time.

## Verification detail

### Tip, ancestry and diff scope (pass)

- `git diff --stat 957f4fe7..7df0caf` reports 74 added files, 2,149 insertions, 0 deletions; every
  path is under `docs/r1/reports/p4_p2_labelfree_20261130/` (driver, `RECORD.md`, `captures/`).
  No `r1/` or other repository code is changed.
- `git log --oneline --reverse 957f4fe7..7df0caf` shows the four unit commits
  `f45c97e11`, `020166613`, `8c904ec20`, `7df0caf2a`; `957f4fe7` is an ancestor of the tip.
- Driver commit `8c904ec20b8a0110cf693918526e1bcf79a4d929` is an ancestor of the tip; the driver
  file at `8c904ec20` and at the tip is identical (`b2601916…`); the tip's parent is `8c904ec20`.
- `git ls-remote origin refs/heads/compute-20261130-16-p4-p2-labelfree` returns exactly
  `7df0caf2aed348535b66af6f1e959861a052a697`. At the preflight call `origin/main` was
  `957f4fe73a71710386f59f3eb747e0ffaad870b1`; during this review `origin/main` advanced to
  `bcc787b3ef33115c20dcdb4aeedb5552a661471a` by an unrelated merge of
  `local-20261130-20-p4-test-skip` (`02f0c5c2f`), which starts from `957f4fe7` and does not
  contain this unit's tip. The unit did not push main (finding 10).
- No deletion in the diff (`git diff --diff-filter=D` empty); the branch history is linear from
  the dispatch base, with no reset/amend in the local reflog — no evidence of a force push.

### Seal and RECORD hashes (pass)

`cd docs/r1/reports/p4_p2_labelfree_20261130/captures && sha256sum -c SHA256SUMS.txt`:
exit 0, 70 `OK`, 0 failures. The same command on the live host `c` cap: exit 0, 70 `OK`.
`SHA256SUMS.txt` has 70 lines and no missing/extra sealed file.

| Artifact | sha256 | Match |
|---|---|---|
| `captures/preflight_record.json` | `1ec1264d3e830bce2e8a242f4a7cd9ffcd78816c57a578d5a7b552009efbb76c` | RECORD + host |
| `captures/SHA256SUMS.txt` | `1c1533f009954cdaa15315c1c958ee655ff63a1a90c24c113b87150e761be736` | RECORD + host |
| `captures/cases/published_origin/receipt.json` | `ac353dd5b1e1a6d1ff7dfe4b404f6025a910af3255c845ad2f3cace0d7c209ae` | RECORD + host |
| `captures/specs/empty.json` | `fc40aca7eeb65451ec9205bddd2159e321f9b47973a0ce127a71a53f36e364d3` | RECORD + host |
| `captures/host_receipt.json` | `dc7685577322c7b0581985bcbfa01ba169a83e2a1f709a6ac87905e967b09388` | RECORD + host |
| `captures/launch_c.sh` | `8a0c20bc303521c35c37e89dc7f52d81942172d5ac981dbe240e566e5a8714b2` | RECORD + host |

All 14 `case.json` files' `stdout_sha256`/`stderr_sha256`/`receipt_sha256` match the actual case
files; the rc-0 `stdout.json` parses to the same object as `receipt.json`.

### Preflight record (pass)

Independent parse of `captures/preflight_record.json`:

- `result: PASS`, `wall_clock_s: 66.6`, `schema: r1_p4_phase2_labelfree_preflight/1`, `code:
  957f4fe73a71710386f59f3eb747e0ffaad870b1`, `label: ENGINEERING_ONLY`; `label_read: false`,
  `partition_open: false`.
- 14 cases. rc 0 exactly for `published_origin`, `plan_append`, `synthetic_receipts`; rc 2 for the
  other 11. This matches the declared matrix.
- Every refusal message is the runbook-required one:
  `plan_changed` → `removed or changed a pinned P.4 PLAN line`;
  `classification_changed`/`freeze_changed`/`split_changed` → `differs from evidence authority`
  with the named file; `source_label_changed` → `source label block differs`;
  `unreachable_origin` → `could not fetch published origin/main`;
  `checkout_mismatch` → `phase-2 checkout differs from the pinned commit`;
  all three receipt negatives → `altered or out-of-scope train/dev receipt`;
  `evidence_no_t1_release` → `R1-T1-LABELS-UNSEAL is absent from published main`.
- All three rc-0 receipts have `opened_label_files: 0`.
- `plan_append`: `published_main = 88cce4c8a28534b0a0b1d3b0e0a93b904b1b3121`,
  `tracking_main = 957f4fe73a71710386f59f3eb747e0ffaad870b1`, `pinned_plan_sha256 =
  46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7`,
  `published_plan_sha256 = f8cb2949e20158d95030a34066ef87bd5ac07409afd082527f3a3d40b780cfa4`.
  The 11-entry `protected_sha256` map is identical to `published_origin` and `synthetic_receipts`;
  only the published main and published PLAN digest advance. The pinned protected digests are
  unchanged.

### Published-origin receipt (pass)

`captures/cases/published_origin/receipt.json`:

- `schema = trackp_p4_phase2_guard_preflight/v1`; `label = ENGINEERING_ONLY`;
  `paper_commit = 957f4fe73a71710386f59f3eb747e0ffaad870b1`; `opened_label_files = 0`;
  `t1_release_published = false`; `t1_release_committed = false`;
  `spec_sha256 = fc40aca7eeb65451ec9205bddd2159e321f9b47973a0ce127a71a53f36e364d3`.
- All 11 `protected_sha256` entries equal `sha256(git cat-file blob
  957f4fe73:<path>)` for their named paths, including `r1/c3/release.py = 5b5f6d4f…`,
  `r1/c3/gate.py = a3f7d002…`, `r1/c3/gate_input_builder.py = 0feed789…`,
  `r1/c3/splits/c3_p3_split_v2.json = 4dd46796…`,
  `docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md = d0c8d10a…`, and
  `results/r1/evidence/C3_sweep_classification_20261028.json = bb6d891c…`.
- `source_label_tree_entry = 100644 blob
  8f517f7abc66df04253f08f90d7459943dec737c\tdocs/r1/reports/b2_audit_20261119/label_block.jsonl`;
  `git ls-tree 957f4fe73 -- docs/r1/reports/b2_audit_20261119/label_block.jsonl` returns exactly
  that line. Unpacked blob size at CODE is 652,017 bytes.
- `pinned_plan_sha256 = published_plan_sha256 = 46bf44bb…`, equal to the sha256 of CODE's
  `docs/r1/PLAN.md`.
- The receipt's `published_main` and `tracking_main` are both CODE.

### Synthetic positive and negatives (pass)

- `captures/cases/synthetic_receipts/receipt.json` has `metadata_receipt_probes` for exactly
  `sweep1`, `sweep2`, `g5`. Each probe's `receipt_sha256` equals the actual synthetic
  `RECEIPT.json` sha256 and each `partition_sha256` equals that receipt's declared
  `label_block.traindev.jsonl` output digest.
- The synthetic roots contain only `RECEIPT.json` metadata and `spec.json`; no
  `label_block.traindev.jsonl` (and no test `.jsonl`) bodies exist (verified locally and on the
  host). Each synthetic receipt has `stage: traindev` (positive and bytes/outputs cases),
  `counts.evaluation_rows: 0`, the correct source/tier, and only dummy digests; the table and
  index paths point at absent synthetic locations.
- `receipt_bytes_changed` changes only the sweep1 receipt bytes (spec digest no longer matches);
  refuses `sweep1: altered or out-of-scope train/dev receipt`. `receipt_wrong_stage` sets all
  stages to `test`; refuses `g5`. `receipt_wrong_outputs` adds `label_block.test.jsonl` to all
  output rosters; refuses `g5`.
- `captures/cases/evidence_no_t1_release/` contains only `case.json`, `stderr.txt`,
  `stdout.json`; `out_absent` does not exist. The case command is exactly
  `--variant pooled --out <case>/out_absent --preflight-receipt
  <case>/../published_origin/receipt.json` with no `--preflight`, and the refusal is
  `R1-T1-LABELS-UNSEAL is absent from published main`.

### Driver audit (pass with notes)

- The driver runs the formal module (`python -B -m r1.c3.train.p4_phase2 sft-data`), not a
  reimplementation (`preflight.py:169-178`).
- It asserts refusal reasons, not just rc: `expect` checks `needle in stderr_tail`
  (`preflight.py:225-231`); each negative passes a specific needle (`preflight.py:444-465`,
  `503-518`, `525`).
- It writes only under the fresh `--cap` (rejects an existing cap at `preflight.py:319-321`),
  seeds a local bare fixture origin and per-case clones under that cap (`preflight.py:234-270`),
  and points the unreachable-origin case at a non-existent local path (`preflight.py:472`). It
  never pushes to the real GitHub origin: `seed_fixture` pushes from the real clone to the local
  bare with an explicit path, and `isolated_case` pushes to the fixture bare's `origin`.
- The lease is real: `os.open(lock_path, O_CREAT|O_RDWR)` then
  `fcntl.flock(fd, LOCK_EX|LOCK_NB)` at `preflight.py:344-348`; the fd is stored on the object and
  not closed, so it is held for the process lifetime. The host receipt records
  `{"path": "/data1/zli538/r1_locks/gpu2.lock", "fd": 3}`; the host lock file exists.
- No path opens a released train/dev partition, evaluation file, model or tokenizer: the fixture
  cases only flip authority files; the synthetic cases write/read `RECEIPT.json` metadata and
  point unused table/index paths at absent locations; `evidence_no_t1_release` fails at the T1
  authorization check (`p4_phase2.py:154-155`) before `build_data` creates its output
  (`p4_phase2.py:383-388`).
- The one exception is finding 4: `flip_byte` reads the raw `label_block.jsonl` in the fixture
  worktree. This is a throwaway clone and no label value is parsed or emitted, but it is a
  label-bearing read and departs from the runbook's synthetic-object instruction.
- Duplicate/parallel-run risk: the per-card `flock` is the exclusion mechanism; the cap-exists
  check is not atomic, so two drivers racing on the same fresh cap could both pass the check, but
  only one could hold the card lock. This is a low-risk operational note, not an observed defect.

### Read-only host check (pass)

Via `ssh ada_server` as `zli538`:

- `hostname -s = ucrtasl`, `id -un = zli538`, uid 1008, 96 CPUs.
- `nvidia-smi -i 2` UUID `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada, 49,140 MiB,
  5 MiB used, 0 %; no compute process on card 2 at check time.
- `/data1/zli538/paperb_p4_p2_20261130/c/preflight_record.json` sha256
  `1ec1264d…` and `c/SHA256SUMS.txt` sha256 `1c1533f0…`, both equal to the repository copies;
  `c/host_receipt.json` `dc768557…`; `c/specs/empty.json` `fc40aca7…`;
  `c/cases/published_origin/receipt.json` `ac353dd5…`; `c/launch_c.sh` `8a0c20bc…`.
- `sha256sum -c SHA256SUMS.txt` in the live `c` cap: exit 0, 70/70 `OK`.
- Attempt `a` contains 0 entries (empty); attempt `b` contains its own
  `preflight_record.json` (`PASS`, 68.6 s, 14 cases) and no `SHA256SUMS.txt`; attempt `c` is the
  sealed record.
- `tmux ls` shows only `d3a-prod-ada-20261129-a02`; no `p4-p2-labelfree` session is running.
- `/data1/zli538/paperb_p4_20261127/venv/bin/python` reports Python 3.12.10 (resolves to the
  uvpython base, which is why attempt `a` failed through the shim); `freeze.txt` sha256
  `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08`;
  harness HEAD `897d83c8efa364ec2fdd37288241cc42e01d7274`, clean.
- D.3a is still running on card 7: UUID `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, pid 2017115
  (`llama-server`, `paperb_d3a_20261129`), affinity `64-79`; `ps` shows no other Paper B
  process on the host. This matches the record's CPU-set claim (0–7 for this preflight, 64–79 for
  D.3a).

### Integrity/process checks (pass)

- No force push is evidenced: the branch is a linear four-commit fast-forward from the dispatch
  base `957f4fe7`, the remote head equals the local tip, and the reflog shows no reset/amend.
- No delete: the range diff has no `D` entries.
- The unit did not push main: at the preflight call `origin/main` was `957f4fe73`; it advanced to
  `bcc787b3e` only after the call, by an unrelated merge of `local-20261130-20-p4-test-skip`
  (`02f0c5c2f`), which does not contain this unit's tip.
- No credential read found: the driver clones the public HTTPS URL
  `https://github.com/dowlingwong/Agent_paper_B.git` (`preflight.py:37,389`), contains no token,
  password, secret, credential, SSH-key or `.netrc` access, and the host logs show no such read.
- The record is in English.

## What is proven

- The reviewed tip is exactly the deliverable branch head, the unit's changes are docs/report-only,
  and the driver commit is an ancestor of the tip with the same driver bytes.
- The 14-case guard matrix ran and produced exactly 3 rc-0 and 11 rc-2 outcomes, with every
  refusal matching the runbook-required reason.
- The real-origin receipt has the required schema/label/commit, `opened_label_files: 0`,
  `t1_release_published: false`, `t1_release_committed: false`, and all 11 protected digests match
  the committed files at CODE.
- The label tree entry in the receipt is the actual blob `8f517f7abc66df04253f08f90d7459943dec737c`
  for `docs/r1/reports/b2_audit_20261119/label_block.jsonl` at CODE.
- The PLAN-append case advances only the published main/PLAN side; the tracking ref and the pinned
  protected digests remain at CODE.
- The synthetic positive has all three metadata probes and no partition bodies; the three receipt
  negatives refuse for the declared reasons; `evidence_no_t1_release` does not create its output.
- The capture seal is 70/70 both in the repository and on the host; all six RECORD hashes match;
  the host identity, card 2 UUID, runtime, env3 freeze, harness pin and D.3a card-7 placement are
  as recorded.
- The unit branch is a linear four-commit fast-forward from the dispatch base; there is no
  deletion and no unit push to main. `origin/main` advanced only after the preflight call, by an
  unrelated merge (`bcc787b3e`) that does not contain this unit's tip.

## What is not proven

- This is **not** the post-release bound-spec final pass: it does not set
  `phase2_second_guard_preflight_sha256`, does not prove the final launch-commit path, and does
  not prove `t1_release_published`/`t1_release_committed` true.
- The `opened_label_files: 0` and `label_read: false` values are hardcoded self-declarations, not
  runtime measurements; the label-free claim rests on code inspection and the absence of
  synthetic partition bodies.
- The `source_label_changed` fixture does **not** follow the runbook's “point it to a synthetic
  object; preserve the original raw label block” method: it reads and mutates the raw label block
  in a throwaway clone. The guard behavior is still correctly exercised, but the record's blanket
  “no label value … was opened” sentence is not literally true at the unit level.
- The RECORD.md load-average figure and attempt-b wall clock are not reliable as written
  (findings 2 and 3).
- The driver does not assert hostname/user/model/free-memory itself (finding 5); the captured host
  receipt is correct but the assertion is absent.

FINAL VERDICT: ACCEPTED WITH MINORS @ 7df0caf2aed348535b66af6f1e959861a052a697
