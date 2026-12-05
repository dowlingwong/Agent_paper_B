# Compute round 20261205-41 — `compute/20261205-04` T1 train/dev release STOP at the signed reading gate; C15 MINOR-1 closed

**Task ID.** `compute/20261205-04` — T1 train/dev release rerun on TASL-2 (step 2 of
`compute/20261205-03`), plus the low-priority MINOR-1 follow-up named in the same card.
**`for: coordinator`** — route this STOP to the author for the signed reading decision and to an
independent reviewer; do not rerun until a signed amendment exists.

**Base SHA.** `origin/main` `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` at the start and at the
final check; queue `origin/coord/coordinator` `6938c5ac5` (unchanged after the task); report base
`origin/coord/compute` `b340e03ba` (the round-40 C15 report was published to `coord/compute` at the
start of this round).

**Next action stated before the work.** Run the train/dev release exactly per
`docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` with the `RELEASE_DELTA.md`
substitutions — fresh clean checkout of current `origin/main`, executable-diff base `a481d13c`,
C15 candidate manifest `ba44d787`, the node-spec metadata preflight first — train/dev only, STOP and
report on any refusal, do not adjust the package.

## Result (five lines)

- **STOP at the signed `t1_table_readings` gate; no receipt and no table output.** The signed main
  note fixes `campaign-divergent delta_hat: refuse`; five of the seven supplied main nodes contain
  campaign-divergent proposals, so the frozen assembly refuses instead of tabling or excluding them.
- **All preflights passed:** clean `ab10e2dc` checkout, signed package `13badbba…`, C15 candidate
  manifest `ba44d787…` with all seven files, corrected diff base `a481d13c…` clean, exact
  sealed-reader and release-row bindings, and **node-spec metadata preflight 8/8 PASS**.
- **Six signed train/dev reader entries were opened** for `mlab_cifar10` (waves 1–2: campaign
  ledgers, plan, audit rows) before `node_rows()` refused. No value was tabled, returned, printed or
  published; no test-stage purpose was opened. Reader log
  `sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` sha256 `fc9427b6…`; the job-code log
  `_access_log.jsonl` is unchanged (`e963a896…`).
- **C15 MINOR-1 closed:** `synthetic-lane.log` (`f6ca6429…`) is now committed on
  `compute-20261205-03-c15-recoverage` @ `42ce4cf62`, so `MANIFEST.sha256` verifies in place on that branch (the coordinator's merge carries it to `main`).
- **Review:** r1 `0ded70a85` was **NOT ACCEPTED** on B1 (it understated the sealed reads). r2
  `cd51bcb2f` corrects B1/M1/M2 and is **ACCEPTED WITH MINORS** (two non-blocking nits); the STOP
  itself was confirmed genuine and unchanged.

## 1. Queue and what is blocked

`origin/coord/coordinator` is unchanged at `6938c5ac5`; `compute/20261205-04` was the only runnable
Compute card. No newer Compute card exists. With the release STOPped on a signed reading, the
downstream steps named in STATE remain blocked: A3/A5 fitting, P.4 phase 2, the arms-frozen record
and D.3b all wait for the T1 train/dev release receipt. The test release is a later separate author
decision. No card is left that Compute can run without a signed change.

## 2. The STOP and the decision it needs

The assembly reached Block 2 and stopped at its signed-reading gate. `derive()` calls
`read_node()` before `node_rows()`: six access-log entries were written for `mlab_cifar10` under the
signed train/dev row `R1-T1-LABELS-UNSEAL` (purpose `assembly traindev:`), and `node_rows()` then
refused at the first `discarded_divergent` proposal. The refusal is the code's documented behaviour
for the signed choice `refuse`; it is not an invocation error. No table, `evidence/`, `release/`,
`label_block.traindev.jsonl` or `RECEIPT.json` was written; `work/` contains only the private
`assembly.log` (217 B, `34472bc2…`), which is not published.

Campaign-divergent counts (metadata only, `divergence-counts.tsv`): `mlab_cifar10` 5+7,
`mlab_ogbn_arxiv` 5+15, `mlgym_cifar10` 4+9, `mlgym_fmnist` 0+2, `mlgym_houseprice` 4+10 across
waves 1+2; `mlab_imdb` and `mlgym_breakout_minatar` 0; Titanic 0. The excluded AR control records 1
and is not in the roster.

**Decision needed (Level 2, author).** The signed `t1_table_readings` line must choose what a
campaign-divergent proposal contributes: `neg_inf` (table it with −∞, "never kept") or `leave_out`
(do not table it, the T0 precedent), or another stated disposition. Compute did not choose, did not
edit the package or the note, and did not relax any check. After a signed amendment is published,
the release reruns in a new fresh attempt directory; the current attempt is consumed as a STOP.

## 3. Review

A fresh independent Compute subagent that did not write the unit reviewed the record read-only
(`compute-20261205-04-t1-release-review` @ `9fcafddcc5716af2fd7af9056039016c03b491fa`; review file
`docs/r1/reviews/T1_TRAINDEV_RELEASE_RERUN_STOP_REVIEW_20261205.md` sha256 `477c8b1a…`).

- r1 `0ded70a85`: **NOT ACCEPTED** on B1. The record claimed no access-logged read, but the assembly
  had already opened six signed train/dev reader entries for `mlab_cifar10`. r2 discloses them and
  scopes the claim correctly.
- r2 `cd51bcb2f`: **ACCEPTED WITH MINORS**. B1, M1 and M2 are resolved; two residual nits are
  non-blocking: (m1) the summary wording "authorised by the sealed-reader row" should name the
  actual access-log lock `R1-T1-LABELS-UNSEAL` (the detailed section does), and (m2)
  `preflight-checks.txt` is a summary rather than a command transcript (`run.sh` carries the exact
  command).
- The reviewer independently reproduced the manifest, the remote hashes, the six reader entries, the
  corrected diff base, the reader hash and sampled divergence rows, and confirmed the STOP is
  genuine and unchanged. This is a Compute-side pre-review; the coordinator may still route its own
  independent reviewer and Local per the card.

## 4. Branches, tips and hashes

| Item | Value |
|---|---|
| Deliverable | `compute-20261205-04-t1-release` @ `cd51bcb2f755d7adba4a5728242e56def405484b` (r2; r1 `0ded70a85`) |
| C15 MINOR-1 follow-up | `compute-20261205-03-c15-recoverage` @ `42ce4cf6215cda3a12ed59ecf1b3ee7a7de087c3` |
| Report branch | `coord-compute-report-20261205-41`; this report is its tip |
| Independent review | `compute-20261205-04-t1-release-review` @ `9fcafddcc5716af2fd7af9056039016c03b491fa` |
| Record | `docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md` + `MANIFEST.sha256` |
| Published base | `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` |
| Signed release package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| C15 candidate manifest | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Corrected diff base | `a481d13c239b778ece63e638fc24a8195c9aaca2` |
| Train/dev decision cell | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |
| Sealed-reader cell | `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e` |
| Tails amendment / split v2 | `edcd696a…` / `4dd46796…` |
| Assembly reader log | `fc9427b63e8d0b15c9a58e5929ff4bff0fef546ad1361447fe590baa6bced0c1` |
| Job-code access log (unchanged) | `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90` |
| C15 `synthetic-lane.log` | `f6ca64290e934f8de22addf550a88c4d6cae64f254201051fa9e7b245bbefb16` |

## 5. Tests and evidence

- The SPEC/preflight lane is the test for this task: the corrected post-publication block, the C15
  candidate manifest and all seven files, the `a481d13c` executable diff, the sealed-reader hash,
  the release-row bindings, and the canonical node-spec preflight (`8/8`) all passed in attempt a2.
  `attempt-a2/preflight-checks.txt` is a read-only reproduction of the two checks the driver log
  leaves implicit.
- `sha256sum -c MANIFEST.sha256` passes in the committed record; the STOP record is docs-only, so no
  `r1/tests` suite diff applies and no executable changed.
- No test label, evaluation value, raw run log, raw STOP text or per-split test label-kind count is
  published.

## 6. Jobs, idle, running elsewhere, blocked

- **Jobs this round:** journal intent + submitted for `tmux:t1-traindev-release-20261205-ab10e2dc`
  (a1: driver bug, `DRIVER_EXIT=1`, no work dir, no sealed read) and
  `tmux:t1-traindev-release-20261205-ab10e2dc-a2` (a2: `DRIVER_EXIT=2`, the STOP). Both detached
  sessions ended; no tmux server remains on TASL-2. No scheduler request was created.
- **Idle:** TASL-2 load ~0.1, GPU 353 MiB / 0 %, no session; deepthought load ~1.45, no tmux, 0 our
  HTCondor jobs; TASL-7 load ~0, no session (NVML 580.196 mismatch still prevents a GPU lease);
  deepthought2 card 0 empty, card 1 13.6 GB foreign, three dead A/A sessions. Ada remains
  unreachable from this shell (`experiment_zhixu`/`ucrtasl` unresolved); no Ada work was needed.
- **Running elsewhere:** the only `dwong` pool job is Paper A `760193.0` Held on TOpAS with a
  docker-networking error; it is not ours to change and was left untouched. No Paper B/Paper C job
  of ours is running.
- **Blocked:** everything downstream waits on the signed reading decision and a new T1 release
  receipt. Next round should check `AUTHOR.md`/`PLAN.md` for the amendment and, if published, rerun
  in a new attempt directory; otherwise report idle.

**Decided alone.** Retried a1 as a2 in a new driver/work directory after the a1 unset-variable
driver bug (same published base, fixed script); read only the permitted divergence counts; made the
C15 MINOR-1 follow-up commit; submitted nothing else, edited no package or signed file, and deleted
nothing.

**Publication to `main` is the coordinator's.**
