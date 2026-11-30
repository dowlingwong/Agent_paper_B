# local/20261130-15 — Paper C (a) retry on deepthought2: runner fix + re-rendered note (R1-PAPERC-A-DT2, `main` `61f6f872`)

Author decision R1-PAPERC-A-DT2: retry (a) on deepthought2 using fewer than 64 of 128 cores. Current blockers in code: `paperC/src/paperc/incumbent_audits.py:216-218`
requires hostname `deepthought`, `1 <= workers <= 16`, affinity `>= workers + 10`, `free_cpu_floor == 10`; the launch script set no thread caps.
Implement, minimal:
1. Worker processes get `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=NUMEXPR_NUM_THREADS=1` set by the runner itself (not only the launch
   script), and the runner refuses to start if the effective affinity set is larger than 64 CPUs or smaller than `workers + 10`.
2. Host check: `deepthought2` (the signed host for the retry). Worker bound: allow up to 54 (64 − 10 reserve); **recommended workers = 48** on a 64-CPU
   set (e.g. `taskset -c 0-63` or whatever set compute finds idle), i.e. ≤ 58 busy cores.
3. Check whether one thread per worker reproduces the Sweep 1 numerics the plan compares against (what thread count did Sweep 1 workers have?); state it.
4. New authorization constants so the retry has its own note and row: note `docs/r1/authorizations/paperc_measure_a_20261130.md`, row
   `R1-PAPERC-MEASURE-A-RELAUNCH` (the first note/row stay as the record of attempt a01).
5. Re-render the note from the published one: new `paper_commit` (this unit's merge), host deepthought2, `workers`, the new `runtime_sha256` from
   `compute/20261130-12`, everything else unchanged (plan `3638543c…`, seeds, harness, outputs on fresh `/ceph` paths). `approved: false` in the draft.
Tests (Paper C + the seed checks), full suite base vs merge, tier-E review of code and note together. Report on `coord/local`; the coordinator publishes the note
with `signed_by` citing R1-PAPERC-A-DT2 and the new row, then compute relaunches. Priority: **third for Local**, after `-17` and `-16` (author, 30 Nov). Paper C keeps a parallel window, but Paper B desk work goes first.

**Update 12:10 (Compute `-11`/`-12`, merged at `449cbb15`):** cause confirmed = 40-thread BLAS/OpenMP pools × 16 workers; deepthought2 runtime byte-identical to
the signed runtime; single-thread timings 1.9–4.5 s per job. Compute proposes a **63-CPU set and 16 workers** (16 + 10 ≤ 63) — use that (it keeps `workers: 16`
unchanged in the note; my earlier 48-worker suggestion is withdrawn). The runner must set the four thread caps itself and check them.
**(b):** its workers need the same four caps. Do not change (b)'s signed code or note: the caps go into (b)'s launch environment and its launch receipt
(Compute), so (b)'s bindings stay as signed.
