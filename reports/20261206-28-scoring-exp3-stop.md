# Compute 20261206-28 — Exp 1/Exp 2 scoring PASS; Exp 3 STOP at the pinned worker sandbox

**for: coordinator**

**Task IDs.** `compute/20261206-03` + `compute/20261206-04` (frozen dev scoring; handoffs
`local/20261206-04`, `-05`, cleared at `local/20261206-29`) and `compute/20261206-05` (Exp 3
paired CIFAR-10 pilot). **Base SHA.** `origin/main` `6631a0b3808ebc65b7f5fceadb99e031232fe122`;
queue `origin/coord/coordinator` `d8e768e855ed117e70527719495606e59ee04c5e`. **Next action.**
Coordinator routes the scoring record and the Exp 3 STOP; Local consumes the aggregate scores
after review. Exp 3 cannot move without a reviewed harness fix/re-pin.

## 1. Exp 1 / Exp 2 frozen scoring — PASS (branch pushed, review pending)

Branch `compute-20261206-03-04-scoring` @ `2fe01d530c3d5d1168801f815e5c72860982d874`
(parent `6631a0b3`). Record:
`docs/r1/reports/qwen4_kev_scoring_20261206/` (`REPORT.md`, `COMMANDS.md`, `STATUS.txt`, three
aggregate JSONs, `MANIFEST.sha256` verifies 8/8 in place).

- **Host.** `deepthought`, CPU only, 0 GPU-hours; fresh checkout at the scoring base
  `f43b8e6b7a1167230f76da8b557a55d90cfc0dde`; Python 3.12.2 / NumPy 1.26.4. The private targets
  and per-proposal diagnostics stayed on the data host.
- **Exp 1 primary (124/181 rows, 21 starts).** Pooled `qwen4 − kev-0.8b = −0.013057`
  (95 % CI `[−0.021860, −0.001562]`), `qwen4 − kev-4b = −0.000512` (`[−0.004351, 0.003868]`),
  `qwen4 − train_mean = +0.004854` (`[0.003185, 0.006424]`); equal-task directions agree.
- **Exp 1 full-roster Kev sensitivity (181/181).** `kev-0.8b − kev-4b = +0.012616`
  (`[0.006928, 0.018073]`), `kev-4b − train_mean = +0.002732` (`[0.000179, 0.005268]`).
- **Exp 2 paired distillation (181/181, three seeds).** Mean seed `distill − direct = −0.000104`
  (95 % CI `[−0.000688, 0.000471]`); per seed `+0.000018`, `−0.000049`, `−0.000279`. Setup-inclusive
  training `distill − direct` per seed `−24.81`, `−25.06`, `−24.55 s`.
- **Hashes.** Private `exp1` `01fa832a…`, `exp2` `49a17a44…`, full-roster `51b28295…`; public
  `exp1-score.json` `9f038de1…`, `exp2-score.json` `6357cab4…`, `exp1-kev-full-roster.json`
  `f4d3ff6a…`; scorers `c8c8779d…` / `06b62af9…`; roster `dd10715a…`.
- **Tests.** `test_qwen4_pilot.py` + `test_kev_distill_pilot.py` → **11 passed**. No scorer,
  prediction, receipt, roster or target changed. Independent review required; not self-approved.

One attempt disclosure: the first tmux wrote Exp 1/Exp 2 then exited 22 because the full-roster helper
was not yet in the attempt directory; a second tmux ran only the full-roster check and sanitization.
No output was recomputed; the record says so.

## 2. Exp 3 CIFAR-10 pilot — STOP before the first baseline run (branch pushed, review pending)

Branch `compute-20261206-05-exp3-stop` @ `b2a7c1face4b4ac09da6a11ceb62873b34a26b9d`
(parent `6631a0b3`). Record: `docs/r1/reports/qwen4_cifar10_exp3_20261206/`
(`REPORT.md`, `SANDBOX_DEFECT.md`, `PREFLIGHT.json`, `attempt.json`, `pilot.log`, both server
receipts/commands/smokes/logs, `MANIFEST.sha256` verifies 15/15 in place).

- **What passed.** Qwen4-35B-A3B on Ada GPU 5 and Gemma 4 31B on GPU 6, both at the Exp 1
  llama.cpp `527b671` build (`4abcf320…`), context 32,768, q8_0 K/V, one sequence. Both endpoint
  smokes **PASS**. Isolation preflight `fa33cabe…` **17/17 PASS** (data-only train arrays, exact
  harness patch, worker GPU 7 empty, delegated 16 GiB cgroup, lock free).
- **STOP.** The first campaign attempt `qwen4_35b_a3b-33110101-a1` failed 2.4 s in, before any
  proposer call, candidate run, audit or baseline: `AR_ERROR isolation: worker sandbox setup failed
  at pivot_root: OSError(14, 'read-only root: Bad address')`; `search.calls=0`.
- **Cause.** The pinned harness `cbf7a003` calls the five-argument C `mount(2)` with **four**
  arguments at the final read-only-root remount in
  `src/autoresearch/trackg/node_lib/ar_isolated.py`
  (sha256 `37d99ab092c73d885b95daa443d0b145148f0b02a6ff464e055704c39e48b610`). The unset fifth
  argument is non-zero on Ada, so the kernel returns `EFAULT`. Every other mount call in the same
  function passes five arguments. The preflight cannot catch it because it never starts the sandbox.
- **No workaround taken.** I did not edit the pinned harness, add `no_worker_sandbox`, or launch a
  second attempt. Both servers were stopped after the STOP (`16:22:52Z`); Ada GPUs are free.
- **Cost.** 0 campaign GPU-hours; two server cards held `16:13:03Z`–`16:22:52Z` ≈ 0.33 GPU-hour
  held, smoke ≈ 0.007 active.
- **Route.** Reviewed harness fix (add the missing `None` data argument) + re-pinned
  `harness_base` / frozen-kit digest, then fresh preflight, smoke and campaign. A waiver is not
  recommended (the spec requires the worker sandbox). This is a change to a signed input, so it
  needs the coordinator/author, not Compute alone.

## 3. Prior round deliverables now on `coord/compute`

`coord/compute` was at `4ee6199f8`; this round first published last round's report
`7eaf4f928` (T1 addendum and Exp 1/Exp 2 record corrections), so the coordinator now sees them.
Branch tips:

- T1 `compute/20261206-07` addendum: `compute-20261206-07-t1-neg-inf-addendum` @
  `e160c505205462d7cf63160deacac310b069c92c`; manifest 7/7.
- Exp 1 record corrections: `compute-20261206-03-qwen4-exp1-run` @
  `9df84a374305e586b381458ad8992df336d97f52`; manifest 13/13.
- Exp 2 record corrections: `compute-20261206-04-kev-exp2-run` @
  `424439353a34a73c79b3eba42b7fb7e3da559d5c`; manifest 6/6.

These need the coordinator's review/re-check before merge.

## 4. C15 MINOR-1 — blocked, source log no longer exists

`compute/20261206-06` follow-up asks to force-add `synthetic-lane.log`
(sha256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206`). The run's generated
scratch directory `/tmp/c15_neg_inf_4921c787/synthetic/` is empty now; the blob is in no local or
remote ref (`git cat-file -t a5687f6e…` fails). I did not create a substitute file: a different log
would not verify against the released `MANIFEST.sha256`. **Blocked on the original host file or an
author decision to record the loss.** No rerun was made.

## Queue recheck and idle/running/blocked

Re-fetched `origin` at the end of the round. Newest Compute card is still `compute/20261206-07`
(addendum); no later Compute card. `origin/main` unchanged at `6631a0b3`.

- **Running elsewhere:** none from Compute. Exp 1/Exp 2 scoring finished; Exp 3 servers stopped;
  T1 and Paper C fork are closed. Journal has no pending `intent`.
- **Ready for review:** the three branch records above.
- **Blocked:** Exp 3 on a reviewed harness fix/re-pin; C15 MINOR-1 on the lost source log.
- **Idle:** no runnable Compute card remains in this round. Ada GPUs 0–7 free; TASL-2 untouched;
  no HTCondor job submitted.

**Decided alone.** Staged the Kev/Exp 2 inputs through the Mac because Ada and deepthought share
nothing; used `/ceph` on deepthought after `/work` refused new writes (quota); ran the frozen scorers
at the accepted base; used a delegated 16 GiB cgroup and a fresh attempt for Exp 3; stopped the
servers after the STOP. All public outputs drop proposal IDs; private targets and diagnostics remain
on the data host.
