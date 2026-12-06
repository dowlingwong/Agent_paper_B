# Compute 20261206-26 — T1 train/dev rerun under `neg_inf`: PASS (703 released rows); `main` can unfreeze

**for: coordinator**

**Task ID.** `compute/20261206-07` — T1 train/dev release rerun on TASL-2
(`R1-G5-S8-READINGS-AMENDMENT` + `R1-G5-P11-C15-NEG-INF`, driver accepted @ `57f763eb`).

**Base SHA.** `origin/main` = `83803af7b8ffd3bf6954673251f4e695ccb39e85` (the card's
`PUBLISHED`; still `origin/main` at report time). Queue
`origin/coord/coordinator` = `3c4865df2506756d5b8ad614d381fb9065f0bb54`.
Report parent `origin/coord/compute` = `078bf938c671233195f96a535c83481ceb1725a4`.

**Result (five lines).**

- **PASS, one production attempt, no STOP or rerun.** `status.txt` `DRIVER_EXIT=0`;
  `summary.json` non-empty (3,340 B); `receipt.stderr` empty; `readers.stderr` empty.
- **Release counts.** 703 released label rows = **487 train + 216 dev**; 629 test rows remain
  sealed; `evaluation_rows=0`; receipt integrity `g5_assemble.verify_evidence` PASS.
- **One attempt only.** tmux `t1-traindev-release-20261206-neg-inf-a1`, pane pid `31791`;
  fresh checkout `release-checkout-20261206-neg-inf-a1` at `83803af7`; fresh driver dir; ran
  `2026-12-06T14:52:11Z` → `14:52:49Z` (≈39 s) as `dowling` on TASL-2 with Python 3.12.16.
  Preflight was run first and PASSed; no HTCondor job, GPU card or other host used.
- **Deliverable pushed.** Task branch `compute-20261206-07-t1-neg-inf-rerun` @
  `e0d49ad8ca029195780b23db644922c6f65b9ca5`. The publish set is `status.txt`,
  `summary.json`, `readers-before.json`, `readers-after.json`, `private-sha256.txt`,
  `MANIFEST.sha256` and `REPORT.md` under
  `docs/r1/reports/t1_traindev_neg_inf_20261206/`. Raw preflight/assembly/release logs, reader
  logs, receipt and label block stayed private on TASL-2.
- **Review verdict: independent review required; not yet reviewed, not merged.** Compute does
  not self-approve. After the independent review accepts, merge this branch and **unfreeze
  `main`**; then Local's downstream T1 release consumers (A3/A5, P.4 phase 2, arms freeze,
  D.3b) can proceed.

**Required hashes.**

| Artifact | SHA-256 |
|---|---|
| `status.txt` | `dd190149f7e842807c48ba43305c910a69562ee2e9970f01f7a8d1f17bc4378b` |
| `summary.json` | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| `readers-before.json` | `e1d3313918bc53fc6e461e813601f9eae015acef2319bb757fcfe1f203bbae75` |
| `readers-after.json` | `a656296a1b28f04506f8ddbe917ab419f936bf08944cc84eae2363bfc01be3eb` |
| Release `RECEIPT.json` (private) | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| Release label block (private) | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` |
| Receipt decision / split | `554cb59a…9e18` / `4dd46796…6ae53a` |
| Tails amendment / gate / prereg | `edcd696a…f57fd1d` / `a3f7d002…09cf23` / `aa1a961b…7d7cc5` |
| Task branch tip | `e0d49ad8ca029195780b23db644922c6f65b9ca5` |

Reader fingerprints: main run before 4,267 B / 6 lines / `fc9427b6…` → after 65,886 B / 92
lines / `2649f619…`; Titanic addendum before absent → after 12,611 B / 18 lines /
`1c20fba4…`. Raw logs are private; the JSON fingerprints are published.

**Tests.** Inert `--preflight` PASS on the fresh published checkout (C15 cell `70bc8238…`,
sealed-reader row `bf62e64d…`, exact eight-node release row, `neg_inf` amendment `6c7c2156…`,
all eight node-spec digests, Python 3.12.16). Production asserted
`HEAD == origin/main == 83803af7` and a clean tree. Post-run checkout clean. No repository
code changed, so no `r1/tests` suite applies. `MANIFEST.sha256` re-verified **PASS** in a
fresh clone of the pushed branch (`e0d49ad8c`).

**Decided alone.** Ran the reviewed attempt on TASL-2 only (the card reserves it); used fresh
checkout/attempt paths; kept every private file on the host; did not touch GPUs, TASL-7, Ada
or HTCondor; did not publish or unfreeze `main`.

## Queue recheck after the task

Fetched `origin` at `14:58Z`. Newest Compute card remains `compute/20261206-07`; no later card.
`main` unchanged at `83803af7`. The remaining ready Compute work is the **record corrections**
on `compute/20261206-03` (Exp 1: M1 all-row token totals, M2 exact `llama-server` command /
context field, m7 lease record, m1 response-handling tests; optional dev-only raw-text
diagnostic) and `compute/20261206-04` (Exp 2: M3 force-add `gpu-lease.jsonl`, m5 training
tokens, m6 timing wording), plus `compute/20261206-05` Exp 3 collection. Exp 3 servers were
not running at the 14:51Z check (Ada tmux empty); its remaining setup/smoke is the next
runnable GPU item after the T1 record and the Exp 1/2 corrections. No duplicate T1 attempt or
session exists; the 5 December attempt remains consumed and must not be rerun.
