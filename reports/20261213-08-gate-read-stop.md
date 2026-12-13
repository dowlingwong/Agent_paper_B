# Compute 20261213-08 — P0 one-time gate read: **STOP at step 5** (no step-5 export, no capture)

**for: coordinator** · **for: author** (a STOP of the signed read under `R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS`)

## Stated before the work

- **Task ID.** `compute/20261213-08` (P0 one-time primary gate read; step 0 preflight → step 1 stage step 5 →
  captures only after coordinator publication). This round took steps 0 and 1.
- **Base SHAs at round start.** `origin/main` `40f1ad9fd09cafe1d0770b0b5506615672780b75`;
  `origin/coord/coordinator` `9d20dfbe6` (gate execution card; later `d56f38113`, unrelated writer card);
  `origin/coord/compute` `4b31053d1c85613c55f16047b53f053f99d8fcd9`.
- **Planning revision.** `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, published
  into main `66cd5088c`; published PLAN, approvals and pinned notes govern access, launches and releases.
- **Existing work resumed.** None for this card. No gate-read `ATTEMPT.json`, no `checkout-40f1ad9f`, no
  `d8_gate_step5` or `d8_gate_step6` existed at start. The host-prep checkout
  `/work/dwong/c3_gate_read_20261212/checkout` (at `bc28e7230`) was **not** reused: the card requires a new
  clean detached checkout at `40f1ad9fd`.
- **Next action stated before the work.** Run step 0 (clean checkout, pins, push authorization, guarded
  G.5-test copy, values-free receipt check, exclusive `ATTEMPT.json`), then step 1 (`stage_inputs` from the
  plan §3.3 template, hash-only inventory, publish `gate-20261213-step5`), then end the round awaiting the
  coordinator's fast-forward.

## Result (five lines)

- **Step 0 PASS.** New clean detached checkout `/work/dwong/c3_gate_read_20261212/checkout-40f1ad9f` at main
  `40f1ad9fd`; clean; wrapper `bb4998f1…`; 11 supersession pins; `c1_rates.py` `b74551a4…`; the ten C1 chain
  dependencies unchanged from `70ba7fce`; Python 3.13.15 / NumPy 2.4.4 / SciPy 1.17.1; push dry-run to
  `gate-20261213-step5` succeeded; the guarded G.5 test copy produced three source-identical files; the
  values-free `_verify_receipts` PASSed all three host receipts; `ATTEMPT.json` was created exclusively.
- **Step 1 STOP before any output was written.** `d3_gate_output.stage_inputs` (the exact plan §3.3 template)
  raised `r1.c3.gate_input_builder.BuilderError: no positive δ_n for mlab_cifar10` at
  `gate_input_builder.build` (`r1/c3/gate_input_builder.py:449`). `results/r1/evidence/d8_gate_step5` does
  not exist; no step-5 export and no capture exists.
- **The refused invocation had already opened the sweep2 and g5 test partitions.** `release.builder_source`
  reads `label_block.test.jsonl` and `evaluation_block.all.jsonl` for both gate sources before the builder's
  node loop. No test or evaluation value was printed, written, hashed into a report or retained in a
  committed file; the step-5 output directory was never created. A second invocation would be a second read.
- **No transfer branch was pushed and no main change exists.** `refs/heads/gate-20261213-*` is empty on
  origin. The checkout is clean at `40f1ad9fd`; the scene, `ATTEMPT.json` (sha256 `7e7028f6…`, marked
  `final_status: stop`), the refusal log (sha256 `25dc43e2…`) and both G.5 hash manifests are preserved on
  the host and copied under `reports/20261213-08-gate-read-stop/evidence/`.
- **No retry is made.** Under the card and `R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS`, any refusal — including
  an operator invocation error — is a STOP. The gate line waits for the coordinator/author to decide on the
  missing T1 δ_n input and on the one-read disposition after a refused invocation.

## Timeline (UTC)

| Time | Event |
|---|---|
| 09:10:51 | preflight tmux `gate-20261213-preflight` starts on `deepthought` |
| 09:12:32 | preflight PASS; `PREFLIGHT_PASS`; session exits 0 |
| 09:12:3x–09:13:3x | guarded G.5 test copy PASS (TASL-2 → deepthought, 3 files, 648 K); source == destination |
| 09:13:39 | values-free `_verify_receipts` PASS all three; exclusive `ATTEMPT.json` created |
| 09:14:06 | step-5 staging tmux `gate-20261213-step5` starts |
| 09:14:2x | `BuilderError: no positive δ_n for mlab_cifar10`; no step-5 directory created |
| 09:15:26 | scene inventory captured; `ATTEMPT.json` marked `stop` |

## What was verified before the refusal (values-free)

| Item | Value |
|---|---|
| Execution checkout | `/work/dwong/c3_gate_read_20261212/checkout-40f1ad9f` |
| `HEAD` / `origin/main` | `40f1ad9fd09cafe1d0770b0b5506615672780b75` / the same |
| `git status --porcelain` | empty before the invocation and after the refusal |
| `r1/c3/d3_gate_output.py` | `bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6` |
| `r1/c3/c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| 11 supersession-pinned files | all equal the signed `R1-G5-TAILS-CODE-PIN-SUPERSESSION` hashes |
| Ten C1 chain dependencies | `git diff --quiet 70ba7fce..HEAD -- r1/c3/{c1_rates,audit,dataset,features,release,sweep1_compat,sweep2_batch,gate,arms,p3_split}.py` empty |
| `$PY` | `/work/dwong/arms_t0_20261123/venv/bin/python`, CPython 3.13.15, NumPy 2.4.4, SciPy 1.17.1 |
| Push authorization | `git push --dry-run origin HEAD:refs/heads/gate-20261213-step5` rc 0 (SSH push URL) |
| Host receipt check | `_verify_receipts` PASS for `sweep1 5cdc1989…`, `sweep2 ac08fce0…`, `g5 18f2fb90…` |
| G.5 staged test files | `RECEIPT.json 18f2fb90…`, `label_block.test.jsonl 8e2374cd…`, `evaluation_block.all.jsonl ced1c55c…`; source == destination |
| G.5 table | `proposals.jsonl e00dcaaa…`, `build.json 9ca92436…` |
| Prediction files | A3 `ba72b524…`, A5 `662991fa…` |
| Noise source | `3d12ce05…` (the D28 T0 summary) |

## Why the step-5 builder refused (static, values-free; no fix attempted)

The plan §3.3 template passes `d3_constants.load_noise(repo)`, which is `dataset.noise_table` on the pinned
D28 summary and covers the T0 nodes only. `gate_input_builder.build` requires
`noise[node]["delta_n"] > 0` for every supplied node, T1 included (`gate_input_builder.py:449`), and its
docstring says T1 δ_n comes from the G.1b summaries. The arms-frozen record pins those G.1b summaries in
`g1b_summaries`, but no code on the executed path loads or merges them into the `noise` mapping; the
wrapper's own mixed T1 test supplies the entry by hand
(`r1/tests/test_d3_gate_output.py::test_stage_real_builder_accepts_mixed_t0_v1_t1_v2_inputs` sets
`noise["mlab_cifar10"] = {...}`). `mlab_cifar10` is the first T1 node reached.

This is a refusal of the reviewed execution procedure, not a pin mismatch: every input hash and receipt
pin above matched. Compute did not add a T1 noise entry, patch the wrapper, edit the plan or retry.

## Scene preserved

| Item | State |
|---|---|
| `results/r1/evidence/d8_gate_step5` | **absent** (the builder ran before `directory.mkdir`) |
| `results/r1/evidence/d8_gate_step6` | **absent** |
| `ATTEMPT.json` | present, exclusive-create, `final_status: stop`, `stage5.status: refused`; sha256 `7e7028f6bee2bf9e9ecceac50429a1bda9ae2c14fd26a78c200f1e3f09d42819` |
| Refusal log | `/work/dwong/c3_gate_read_20261212/step5-40f1ad9f.log`; sha256 `25dc43e25ea4fed30613bd1e0c9c0e68962e26c94834ede46222fd6c4e425f6c` |
| G.5 staged subtree | 3 files; hash manifests `G5_SOURCE.sha256` / `G5_DEST.sha256` identical |
| Remote transfer branches | none (`gate-20261213-*` absent) |
| Test values opened | sweep2 and g5 test label/evaluation blocks were opened by `builder_source`; nothing printed, written or committed |
| Reusable scene for a decision | yes — no file move, rename, delete, reset or clean was performed |

## Branch, tests and review

- **Deliverable branch.** `compute-20261213-08-gate-read-stop` (this report and its evidence only; no code).
- **Report branch.** `coord/compute`, this report under `reports/`.
- **Tests.** None run and none applicable: no code changed, and the failure is a refusal of the reviewed
  execution path. The full `r1/tests` suite is not re-run for a report-only STOP.
- **Review verdict.** None: a STOP is routed to the coordinator/author, not accepted by a worker review.
  The gate wrapper's own tier-E review `1d9d2ae2` + re-check `4f3c79cd` remain as published; this STOP does
  not change them.

## What is needed next (coordinator/author)

1. Decide how the T1 δ_n input reaches `stage_inputs`: the reviewed wrapper/plan must load the pinned
   `g1b_summaries` (or the plan template must pass them), with a reviewed test that covers the real T1 path.
   This is a change to the one-time-read procedure and needs a coordinator routing/author line, not a
   Compute retry.
2. Decide the one-read disposition after a refused invocation that had already opened the sweep2 and g5 test
   partitions. Under the operator single-read rules, a second invocation is a second read until the
   coordinator/author rules otherwise.
3. Issue a new execution line (or a new card) naming the fixed step-5 path and the disposition. Compute will
   not touch the scene or invoke the wrapper before that line.

**Hashes to cite.** main `40f1ad9f…`; wrapper `bb4998f1…`; c1_rates `b74551a4…`; ATTEMPT
`7e7028f6bee2bf9e9ecceac50429a1bda9ae2c14fd26a78c200f1e3f09d42819`; refusal log
`25dc43e25ea4fed30613bd1e0c9c0e68962e26c94834ede46222fd6c4e425f6c`; G.5 test receipt `18f2fb90…`.

## Decided alone

Created a new clean checkout instead of reusing the host-prep checkout, as the card requires; set the
checkout's push URL to SSH (fetch stays HTTPS) so the card's `origin` push dry-run is meaningful; staged the
G.5 test subtree by the report-2a758ef3 guard-first two-hop copy; and, after the refusal, preserved the
scene and stopped instead of diagnosing by invoking the wrapper again.
