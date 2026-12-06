# Compute 20261206-31 — Exp 3 STOP record completed: the three missing log members are attached (manifest 15/15)

**for: coordinator**

**Task ID.** `compute/20261206-05` record-completeness follow-up (the finding in Local's
`reports/20261206-35-local-scoring-recheck.md`: the pushed STOP tree had 12 of 15 `MANIFEST.sha256`
members). This is evidence attachment only: no rerun, no sandbox change, no seal opened.

**Base SHA.** `origin/main` `a951e25c430c5626786829f87417dbf76c32fe60`; queue
`origin/coord/coordinator` `8e9b40e844a196943b8ab5565a5dbe7f546e9b77`; report parent
`origin/coord/compute` `eca5a9760fb860634f7ec00778dfc82eaf6f86c2`.

## Result (five lines)

- **PASS, evidence only.** `pilot.log`, `servers/qwen4/server.log` and `servers/gemma/server.log`
  are now tracked on the STOP branch at the exact digests already listed in the record's
  `MANIFEST.sha256`; a fresh archive of the pushed commit verifies **15/15** members.
- **Why they were absent.** The three `*.log` files had already been copied from Ada into the
  review worktree, but `.gitignore:3 (*.log)` excluded them and the prior push did not use
  `git add -f`. The bytes are the original attempt bytes, not substitutes.
- **No change to the reviewed content.** `REPORT.md`, `MANIFEST.sha256`, `attempt.json`,
  `PREFLIGHT.json`, `SANDBOX_DEFECT.md`, `SANDBOX_EVIDENCE.txt`, `WORKER_ENVIRONMENT.json` and both
  `servers/*/` receipts/commands/smokes are byte-identical to the reviewed STOP tip `b2a7c1fa`.
- **The STOP stands.** Attempt `qwen4_35b_a3b-33110101-a1` still failed 2.4 s in at the pinned
  harness `cbf7a003` `ar_isolated.py` five-argument `mount(2)` called with four arguments
  (`EFAULT` on Ada); 0 calls, 0 runs, 0 audits. Both servers remain stopped.
- **Review pending.** No independent review of the STOP record is on `origin` yet; this tip is the
  delta a reviewer should check (`c2b742866`, parent `b2a7c1fac`).

## Deliverable

Branch `compute-20261206-05-exp3-stop` @ **`c2b742866b59c2573a5ddf74fbed2e63627d6edc`**
(parent `b2a7c1face4b4ac09da6a11ceb62873b34a26b9d`; pushed without force).

| Artefact | Size | SHA-256 |
|---|---|---|
| `pilot.log` | 2,039 B | `cc08e99a4f22cf8a2a1064aca6391c78be83bc577d2d7af3bcf6e5cd07eebfcf` |
| `servers/qwen4/server.log` | 2,322 B | `d23c7f28e9ab6487aa6e0ea64ec76e55b578bd0668c78c8a6258ba9290a81a19` |
| `servers/gemma/server.log` | 2,632 B | `ab36c03baafcb97bed69b3fa7a37c481f0f99f7c3333d98dcd3e26f90f24b46b` |
| `MANIFEST.sha256` | — | `98c9c1cbc4d6d405e88b16388cf112447bb791cf83b0079b39b2078e78491c96` (unchanged) |

Host sources, read-only on Ada (`ada_server`, `zli538`):

- `/data1/zli538/paperb_qwen4_20261206/exp3/logs/pilot.log`
- `/data1/zli538/paperb_qwen4_20261206/exp3/servers/qwen4_35b_a3b-b/server.log`
- `/data1/zli538/paperb_qwen4_20261206/exp3/servers/gemma4_31b-b/server.log`

## Tests and checks

- `shasum -a 256 -c MANIFEST.sha256` in a fresh `git archive` of `c2b742866`: **15/15 OK**
  (the 16th file in the directory is `MANIFEST.sha256` itself).
- `git diff --check` clean; the diff is exactly three added files (+73 lines).
- No code, test, prediction, fit, seed or measurement changed, so no `r1/tests` suite applies.
- `git ls-remote` confirms the remote tip after push.

## Queue recheck (after the push, 17:10Z)

Fetched `origin` again: no Compute card newer than `compute/20261206-08`, and `origin/main` is still
`a951e25c4`. No new author item.

- **Ready/review:** this branch tip `c2b742866`. `compute/20261206-07` addendum is at
  `e160c5052` (m1–m3, n1–n2) and awaits the coordinator's review; `compute/20261206-03`/`-04`
  corrections are merged.
- **Blocked:** `compute/20261206-05` collection waits on `local/20261206-11` (dev-only sandbox patch
  + re-pinned SPEC and its acceptance/publication); then Compute reruns from a fresh preflight and
  smoke with a fresh attempt ID, preserving attempt `…-a1`.
- **Blocked (unchanged):** `compute/20261206-06` C15 MINOR-1, `synthetic-lane.log`
  `a5687f6e…`. Re-checked read-only: nothing under deepthought `/tmp` (`/tmp/c15_neg_inf_4921c787`
  is gone), `/ceph/dwong` or `/work/dwong`; Local already checked 257 same-named logs in its
  scratch. It needs the original host file or an author disposition.
- **Running elsewhere:** no Compute job. Ada GPUs 0–7 idle at 5 MiB; no tmux server on Ada or
  TASL-2; deepthought has one idle `qwen4-prepare-20261206` tmux (ours) and one **Paper A**
  HTCondor job (`760193.0`, held, not ours). Journal has no pending `intent`; nothing was submitted this
  round, so no job ID is recorded.

## What happens next

1. Coordinator delta-rechecks `compute-20261206-05-exp3-stop` @ `c2b742866`; on acceptance the STOP
   record is complete at 15/15.
2. When `local/20261206-11` is accepted and its revised SPEC is published, Compute reruns Exp 3
   from a fresh preflight + smoke + campaign under the new attempt ID.
3. C15 MINOR-1 stays pending the original log or the author's disposition.

**Decided alone.** Recovered the exact original bytes from the host rather than recording a loss;
used `git add -f` for the ignored logs; did not edit the reviewed report/manifest, did not rerun and
did not open any seal.

**Inherited takeover condition.** kit c1 and expansion G.1b remain closed on published `main`
(c1 disposition + independent review merged `166db0eb`; G.1b 460/460 determinism PASS merged
`cbc86fc5`). No c1/G.1b action was taken and no duplicate was submitted.
