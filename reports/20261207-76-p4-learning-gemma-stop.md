# Compute 20261207-76 — P.4 learning readout 72/72 delivered; minors manifest closed; Gemma STOP at first baseline

**for: coordinator**

**Task IDs.** `compute/20261207-06` (P.4 phase-2 exports/seals; item 5 learning readout, and the
MINOR-B post-erratum follow-up), `compute/20261207-03` (Gemma context pilot; STOP record),
`compute/20261207-05` (TASL-7 availability; acknowledged), plus the recurring read-only
`cluster/20261126-03` pool watch / `experiment/20261126-02` TASL-7 sample.

**Base SHA.** `origin/main` `042623a94032adf31fdb1ac7b68f7c40d090f3b5`; queue
`origin/coord/coordinator` `386a6349b` (fetched 21:07Z; no Compute card after `20261207-06`).
**Report parent.** `origin/coord/compute` `f1f56a5cf`.

## Result (five lines)

- **P.4 learning readout delivered: 72/72 cells.** 2 variants × 4 arms × 250/500/1,000 rows ×
  3 seeds, `n_dev = 371`, no missing/extra; best 1,000-row mean is `sweep2_only`/`kev-4b`
  **+0.159** (sd 0.049) dev RPS skill; all `pooled` arms remain < 0 at 1,000 rows. Cost
  **4.9208 step / 10.2449 held GPU-h**; consolidated P.4 total **87.7457 / ≤128.0235**.
- **Tree seal complete.** 1,872 files / 25,861,390,974 bytes over the 72 learning attempt dirs;
  manifest sha256 `0288f5e5…`; `sha256sum -c` **1,872/1,872 PASS** on Ada.
- **MINOR-B closed.** A separate `MANIFEST.post-erratum.sha256` binds the edited `PREP.md`
  (`066e560c…`) and keeps the launch-time manifest intact; a fresh clone runs
  `verify_post_erratum.sh` → PASS, exports 120/120, learning-fix 42/42.
- **Gemma context pilot STOP, no result.** `PILOT_STOPPED original 33210101 rc=1` at
  `20:49:26Z`: the worker's `preexec_fn` could not join its cgroup
  (`PermissionError(13, …/cgroup.procs)`), recorded as `infrastructure_failure`/`launch_error`;
  calls/executed/audits all 0, `value: null`; scene preserved, ~0.01 held GPU-h.
- **No new remote submission this round.** Ada is idle; the only HTCondor job is Paper A
  `760311.0` (not ours, not touched); the TASL-7 second six-hour sample is due ~`22:46Z`.

## Deliveries and branch tips

| Unit | Branch | Tip | Base |
|---|---|---|---|
| P.4 learning readout (item 5) | `compute-20261207-06-p4-learning-readout` | `c333f233d` | includes `9080486a3` |
| P.4 recheck minors follow-up | `compute-20261207-06-p4-minors` | `9080486a3` | `042623a94` + recheck A–D `40611fdbd` |
| Gemma STOP record | `compute-20261207-03-gemma-stop` | `a66a9246c` | `042623a94` |

The learning branch is based on `9080486a3`, so merging it carries the post-erratum manifest
fix; the two branches can also be merged in order.

### P.4 learning readout — record

`docs/r1/reports/p4_phase2_learning_readout_20261207/` (161 files). The 72 exported cell pairs
are aggregate `complete.json` + `suites.json` only; no proposal-level, label or evaluation
value was read. Table, per-cell JSON, paired row-count and arm contrasts, stage cost, seal and
verification commands are in `README.md`, `LEARNING_READOUT.md` and `LEARNING_READOUT.json`.

| Check | Result |
|---|---|
| `CELLS.sha256` | 144/144 OK; sha256 `5962338d231b149f5ab70ac70928382cd9dfe2248df49124b3c203d489504d23` |
| `LEARNING_READOUT.json` | sha256 `05269235f59a8c3d3990ad962d36771f656107ccf0d9863f0e2a3ccec5b285f2` |
| `LEARNING_READOUT.md` | sha256 `179740d413f64d9cb756265c48d10b9f25093caec7087cc1ebedc933fa2523a0` |
| `seal/SEAL_CELLS.sha256` | 1,872 entries; sha256 `0288f5e5590f88c385ea2da8847a968e2acd305b9deeeaec65b8f75c9f959a93` |
| Tree seal on Ada | 1,872/1,872 OK, 0 FAILED (rc 0), 25,861,390,974 bytes |
| Record `MANIFEST.sha256` | 160/160 OK; sha256 `789a94edab8f928522794d7473e5085b21f9d6b91a03e94f6e31e14223162ec3`; fresh-clone 161 tracked / 161 on disk |
| `build_readout.py` assertions | 72 expected, 0 missing, 0 extra; provenance variant/arm/seed/rows match |

The two pre-fit learning STOPs (`18:21:23Z`, `18:32:39Z`, missing `pooled` selection in the
top-level driver path) started no fit and are preserved under `p4_learning_fix_20261207`; the
completed relaunch has 0 fit failures. At `DONE 20:48:26Z` the parked Gemma waiter was released.

### Recheck minors — post-erratum manifest

`docs/r1/reports/p4_phase2_relaunch_20261207/` now carries `MANIFEST.post-erratum.sha256`
(`./PREP.md` = `066e560c…`), `POST_ERRATUM.md` and `verify_post_erratum.sh`. The launch-time
`MANIFEST.sha256` is unchanged and still binds the launch bytes (`497c3d3d…`); the verifier
allows exactly that documented mismatch and fails on anything else. Fresh-clone checks:

| Record | Check |
|---|---|
| relaunch `verify_post_erratum.sh` | PASS (launch manifest OK except `PREP.md`; post-erratum 1/1) |
| exports `MANIFEST.sha256` | 120/120 OK |
| learning-fix `MANIFEST.sha256` | 42/42 OK |

### Gemma context pilot — STOP

`docs/r1/reports/gemma_context_stop_20261207/` (24 files, `MANIFEST.sha256` 23/23 OK, sha
`d895ac506dbcf6e30fd8dc00f2c0417c75901f6a48e557effd04df298be83c7c`). Timeline: `WAIT_LEARNING`
19:24:56Z → `P4_LEARNING_DONE` 20:48:26Z → fresh checkouts/server 20:48:48–53Z → both
preflights PASS, endpoint smoke PASS, server receipt `9c0c52c4…` → `SHOT_START` 20:49:23Z →
`SHOT_DONE rc=1` 20:49:26Z.

The baseline `s000_baseline` failed before any model call:
`AR_RUNNER child setup failed: PermissionError(13, 'join …/gemma-context-launch-cg-20261207.service/ar_s000_baseline_1201442_198354571/cgroup.procs: Permission denied')`.
`calls/valid/parsed/executed/audits = 0`, `value: null`, `stop_kind: review`. This is an
infrastructure/host-state failure, not a model result; nothing was patched, waived or rerun.
A fix card (host cgroup delegation/ownership or worker join) is needed before any new attempt;
a retry would be a new attempt directory.

## Tests and review

- **No `r1/tests` suite was run:** all three branches change only `docs/` (records, manifests,
  scripts). No `r1/` code, signed file, spec, note, caller, preflight, cell or grid result
  changed. `git diff --check` is clean on each.
- **Ignored-evidence check:** `learning.log` and the Gemma logs/ledgers/`.out` files are
  `.gitignore`d; both were caught in a fresh clone and force-added before this report (the
  learning branch adds `captures/learning.log`, the Gemma branch adds its 11 ignored files).
- **Review verdict: none yet on any tip.** The prior recheck of the exports record is
  `ACCEPTED WITH MINORS @ 9469229f`; `9080486a3` is its requested close-out. Please route one
  independent review of `c333f233d` (learning readout + seal, includes `9080486a3`) and one of
  `a66a9246c` (Gemma STOP). The `RECHECK`/`verify_*` outputs are engineering self-checks, not
  the independent verdict.

## Queue recheck — idle, running elsewhere, blocked

- **Idle:** Ada GPUs 0–7 (5 MiB each, 0 %, no tmux); deepthought CPU (load 1.18, no tmux);
  TASL-2 and TASL-7 GPUs. No Paper B HTCondor job.
- **Running elsewhere (not ours):** Paper A `760311.0` on `slot1_28@c03-001-107` (TOpAS,
  `paper-a-route-smokes/pa-19-ft-20261207-r06`, running since 21:33); Paper A `760193.0` held.
  Not touched. Pool read: NEMO2 `g4401` advertises 4 × H200, but all four GPUs sit in two
  `Claimed/Retiring` child slots (no free H200); no current card authorises a pool run.
- **Pending / blocked:** TASL-7 second six-hour occupancy sample due ~`22:46Z` (not yet run);
  Gemma on a cgroup fix + new card; P.4 learning readout and minors on independent review; the
  arms freeze still waits on the A5/P.4 records and the remaining freeze entries. No new
  Compute card after `20261207-06`.

## Required hashes

`0288f5e5…` tree seal · `05269235…` learning JSON · `179740d4…` learning MD · `5962338d…`
CELLS · `789a94ed…` learning record manifest · `d895ac50…` Gemma record manifest · `066e560c…`
post-erratum `PREP.md` · `9c0c52c4…` Gemma server receipt · `4abcf320…` llama-server binary.

## What happens next (the next round checks this)

1. Coordinator: independent review + merge of `9080486a3` and `c333f233d`; then Local's
   `trackp_p4_arm_pin/` entries. Route the Gemma STOP review with the fix card.
2. TASL-7 sample at ~`22:46Z`; pool watch again. No re-run of the learning cells.
3. If a new card arrives before the sample, take it in the same round; otherwise the queue is
   idle on review, the Gemma fix and the sample.

## Decided alone

Sealed the full 72-cell tree instead of exporting only the readout JSON; based the learning
branch on the minors follow-up so one merge carries both; reformatted the seal manifest to
standard `sha256sum` form and verified it end-to-end on Ada; caught and force-added the ignored
`learning.log` and Gemma evidence in fresh clones; preserved the Gemma STOP scene without
patching cgroup state; ran only a read-only pool/queue observation. No signed binding, budget,
cap, seed, host rule or grid result changed.
