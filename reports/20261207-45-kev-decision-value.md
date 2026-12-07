# Compute round 20261207-45 — Kev decision-value CPU run delivered

**Task** `compute/20261207-02`. **Base** `b487eccc1a057582ff0f87778def767d66b80dbd`.
**Delivery branch** `compute-20261207-02-kev-decision-value` @ `118017c70372f40914b82cd441c61dc7bd91ed40`.
**Independent review** ACCEPTED @ `58232af1`; delta recheck ACCEPTED @ `81ffa59a` (review commits `35b6e01d`, `e4fbb3ad`).

Result first: **PASS**, development CPU run complete. The frozen scorer exited 0 on the
frozen 181 dev edits / 21 starts and its assertions hold: 158 edits both policies run,
23 run flips, 24 keep flips, 0 partial-label rows. Kev-4B versus the task training mean
has pooled net utility **−0.0336 per edit [−0.1035, +0.0084]** and equal-task
**−0.0305 [−0.0683, +0.0075]**: no positive one-step value is shown; the point estimate
is negative and both intervals include zero. Kev skips 22 runs and takes 1 extra run
(net −21 runs over 181 edits); the single extra run carries −7.69 σ candidate gain and
dominates the negative utility. `tabular_mlp` is the one clear positive task
(+0.0212 [0.0164, 0.0264]); `openml_climate` is the largest negative one. No STOP.

## What ran

- Host deepthought, `dwong`, CPU only (40 logical CPUs, ≥10 free at start). tmux
  `kev-decision-value-20261207-a1`, pane `%0` pid 560683; intent recorded before
  submission, submitted event with the same key. Started `2026-12-07T01:37:46Z`,
  finished `01:37:49Z`, wall time 2 s, 0 GPU-h.
- Clean checkout at reviewed delivery SHA `7b6c4684` (its `kev_decision_value.py`
  sha256 `991df8dd…` equals the file on published main); fetched `origin/main`
  (`b487eccc`) at start. Python 3.12.2, NumPy 1.26.4.
- Output `/ceph/dwong/qwen4_20261206/scoring-out/kev-decision-value-20261207-a1/kev-decision-value.json`
  sha256 `73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d` (3 118 B).
- Bound inputs: roster manifest `dd10715a…73eb9b`, Sweep 2 train/dev receipt
  `de95b218…2d9c`, Kev-4B dev predictions `429bdea0…8ded`.

## Roster recovery (decided alone)

The Local hand-off's exact roster path `/work/dwong/qwen4_20261206/roster-20261206` no
longer existed and the label-bearing `{train,dev}.targets.jsonl` were absent; only the
inputs and the frozen manifest had survived. I rebuilt both target files from the reviewed
Exp 1 `prepare` path (released train/dev partition, audited proposal table, pinned P3
split) in a fresh `roster-decision-20261207`, and checked every file against the frozen
manifest: `train.targets` `eaa243ce…`, `dev.targets` `2c68f5a2…`, manifest `dd10715a…`,
all byte-identical. No row was re-selected or invented; the script refuses on any mismatch.
The review covers this recovery explicitly.

## Tests

`PYTHONPATH=. python -m pytest r1/tests/test_kev_decision_value.py -q` on deepthought:
**10 passed** in 0.90 s. The executable was merged after the coordinator's independent
review and full-suite comparison (`f8c632f6`); no repo code changed on this branch. Review
M1 (the run log was in `MANIFEST.sha256` but `.gitignore` excluded it from the first
commit) is fixed by force-adding `run.log` (`586b5ecb…`); the delta recheck confirms all
seven manifest entries verify.

## Branches and hashes

| Item | Value |
|---|---|
| Deliverable branch | `compute-20261207-02-kev-decision-value` @ `118017c70372f40914b82cd441c61dc7bd91ed40` |
| Record | `docs/r1/reports/kev_decision_value_20261207/` (`REPORT.md`, `run-record.json`, output, run log/status, scripts, `MANIFEST.sha256`) |
| Output sha256 | `73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d` |
| Roster manifest | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` |
| Run record | `632e6fc8b73b2f5f40b4358d77c6d0b61bf5e55593a2d15c3525059a20405a0c` |
| Reconstruction script | `90e8fa41d5ddd371d47de578fb4cdf21edc7482d63e8c7dfa4e124940ee916e8` |
| Independent review | `35b6e01d` (main), `e4fbb3ad` (delta recheck) |

## Next

- Coordinator: merge the reviewed record; this closes runbook §2 item 2 (Local's
  decision-value follow-up). The code is already on main; only docs/record are delivered.
- `compute/20261207-03` (Gemma context pilot) is still held: it is "after/around the P.4
  grid" and the grid relaunch is blocked on the author's retry disposition. A read-only
  census at 01:42Z found all eight Ada cards idle (no tmux session, no compute process),
  so resources are free; the ordering dependency, not capacity, is the blocker.
- `compute/20261207-04` (P.4 grid relaunch) is BLOCKED on the author's retry disposition
  and the review conditions M1–M5.
- `compute/20261207-01` was delivered and merged (`b487eccc`, review ACCEPTED WITH MINORS
  @ `34eef030`); no Compute action.
- Kit c1 (`compute/20261126-04`) and expansion G.1b were already closed before this round
  (records merged `166db0eb` / `cbc86fc5`); they were not re-applied and no launch note is
  pending.

No Compute job is running on any host; the only submitted job this round completed. The
next round should check the review/merge, then wait for the author's P.4 retry disposition
before either Ada card task.
