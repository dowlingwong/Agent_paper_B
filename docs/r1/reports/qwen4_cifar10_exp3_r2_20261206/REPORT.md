# Exp 3 rerun — Qwen4-35B-A3B versus Gemma 4 31B, paired CIFAR-10 proposer pilot (sealed)

Task `compute/20261206-05` (rerun under the re-pinned SPEC). Development evidence only.
Base `origin/main` `e4bce8410f4e839e15cefcd07edcd014cab99761`; spec published at `282b8574`.
The sealed predecessor STOP at spec `af183c8c…` is preserved on
`compute-20261206-05-exp3-stop` (`b2a7c1fa`), untouched.

## Result (five lines)

- **PASS, sealed.** 16 of 16 campaigns completed `rc=0` with no `stop` and no `PILOT_STOPPED`;
  8 of 8 registered starts form complete Qwen4/Gemma pairs (10 audit seeds each, 160 audits in
  total). `pilot-pub.status` is `EXIT=0 STEP=gemma4_31b/33110108`; `pilot-pub.log` ends
  `PILOT_DONE 2026-12-06T22:12:43Z`.
- **Primary readout.** Mean paired audited gain difference (Qwen4 − Gemma 4) is
  **−0.0528625**, 95 % percentile interval **[-0.1030152, -0.0014775]** over 10,000 paired-start
  resamples (seed `33130001`); Qwen4 is higher on 2 of 8 starts. Negative favours Gemma 4 on this
  sample. This is descriptive development evidence, not a gate or an arm-freeze input.
- **Proposal diagnostics.** Qwen4: 194 calls, 171 valid, 160 executed, 11 duplicates, 0 inert.
  Gemma 4: 360 calls, 156 valid, 146 executed, 10 duplicates, 0 inert. Three Gemma campaigns
  reached the 80-call cap before 20 runs; every Qwen4 campaign reached 20 runs. Both arms parsed
  100 % of their calls; Qwen4 has the higher valid rate (171/194 = 88.1 % vs 156/360 = 43.3 %)
  but the lower audited gain, while Gemma issued more calls.
- **One bound runtime.** All 16 attempts carry one `spec_sha256`
  `d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016`, one data manifest
  `ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f`, one preflight
  `0f8a4d37…`, one worker environment `888dfcff…` and one server binary `4abcf320…`; the
  per-arm server receipts are `d42de2ae…` (Qwen4) and `37bc44ad…` (Gemma).
- **Cost.** The worker card was held **15,701.05 s (4.361 GPU-h)** across 642 worker runs
  (16 setup, 306 candidate, 320 audit); the actual active run time inside those runs was
  **9,798.29 s (2.722 GPU-h)**. The two proposer cards were held `17:45:13Z`–`22:13:39Z`,
  **8.948 GPU-h** held. The preserved a1 STOP cost 0.327 held GPU-h. Total held
  ≈ **13.64 GPU-h**, well under the 21.3 + 21.3 + 2.43 projection. Active and held time are
  reported separately, as PROTOCOL requires.

## Primary readout

Estimand (SPEC): mean paired (Qwen4 audited final-minus-start validation accuracy) minus
(Gemma 4 audited final-minus-start validation accuracy), paired within start, over the eight
registered starts `33110101`–`33110108`. Audits are outside search, ten joint fresh validation
seeds per start.

| Start | Qwen4 gain | Gemma 4 gain | Difference (Q − G) |
|---|---:|---:|---:|
| 33110101 | 0.13508 | 0.27346 | −0.13838 |
| 33110102 | 0.31452 | 0.32846 | −0.01394 |
| 33110103 | 0.33694 | 0.31816 | +0.01878 |
| 33110104 | 0.24272 | 0.30694 | −0.06422 |
| 33110105 | 0.34034 | 0.26912 | +0.07122 |
| 33110106 | 0.19992 | 0.28580 | −0.08588 |
| 33110107 | 0.14184 | 0.30524 | −0.16340 |
| 33110108 | 0.23020 | 0.27728 | −0.04708 |
| **Mean (8 pairs)** | | | **−0.0528625** |

Missing pairs: none. `readout.json` (sha256
`7a4d81d54206d876ec315d527b890f652c3cd918939c40e65c6ed79f620195cd`) is the exact
`readout` output over the 16 committed `attempt.json` files. The interval is the 2.5/97.5
percentile of 10,000 paired-start resamples; no p-value is claimed.

## Search diagnostics (per arm, from the 16 sealed attempts)

| Arm | Calls | Parsed | Valid | Executed | Duplicate | Inert | Prompt tok | Completion tok | Campaign s (card held) | Active s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen4-35B-A3B | 194 | 194 | 171 | 160 | 11 | 0 | 273,026 | 125,379 | 6,224.09 | 5,089.77 |
| Gemma 4 31B | 360 | 360 | 156 | 146 | 10 | 0 | 483,569 | 153,950 | 9,476.96 | 4,708.52 |
| **Total** | **554** | **554** | **327** | **306** | **21** | **0** | **756,595** | **279,329** | **15,701.05** | **9,798.29** |

"Campaign s" is `attempt.json["seconds"]`, the whole search-plus-audit wall time during which the
worker card was held (it includes proposer latency). "Active s" is the sum of
`elapsed_seconds_info_only` over the 642 executed run records (328 Qwen4, 314 Gemma); it is
strictly smaller and reverses the per-arm ordering. All 554 calls carry prompt and completion
token usage; none is missing. Gemma's eight campaigns spent 360 calls for 146 runs (40.6 %
executed/call), Qwen4's spent 194 for 160 (82.5 %). The call cap checks the manager's call budget
in the same way for both arms; the run cap is 20.

## Cost and resources

| Item | Value |
|---|---|
| Host | Ada `ucrtasl`, RTX 6000 Ada, driver as recorded in `WORKER_ENVIRONMENT.json` |
| Proposer cards | Qwen4 GPU `GPU-5357dc5f-…` port 18081; Gemma GPU `GPU-3b36edea-…` port 18082 |
| Worker card | GPU 7 `GPU-3719bd35-…`, exclusive `gpu7.lock`, 16 GiB cgroup |
| Worker card held (campaign wall) | 15,701.05 s (**4.361 GPU-h**) across 642 runs (16 setup, 306 candidate, 320 audit) |
| Worker active run time | 9,798.29 s (**2.722 GPU-h**), sum of `elapsed_seconds_info_only` over the 642 executed run records |
| Proposer cards held | 17:45:13Z–22:13:39Z = 4 h 28 min 26 s per card = **8.948 GPU-h** (2 cards) |
| Failed a1 STOP | 0.327 held GPU-h (2 cards, 16:13:03Z–16:22:52Z); preserved, not counted as evidence |
| Total held (this rerun + a1) | ≈ **13.64 GPU-h** |
| Preflight / smoke | 17/17 preflight PASS; sandbox smoke `ok` 0.5094; both endpoint smokes PASS |

The pilot used Ada because the task card forbids deepthought2 GPUs while the signed Paper C fork
holds card 0 and keeps TASL-2 free for the T1 release. The two servers were stopped after
`PILOT_DONE`; GPUs 5 and 6 verified free after the stop.

## Bindings, sandbox fix and artifacts

- SPEC sha256 `d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016`; harness
  base `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`; validation patch sha256
  `a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322`; the five patched files
  match the SPEC. The accepted dev-only 5-argument `libc.mount(..., None)` read-only-root fix is
  present (the sandbox smoke and every campaign started through it).
- Preflight `PREFLIGHT.json` sha256 `0f8a4d37…`: 17/17 checks PASS (spec/seed namespace,
  data-only training arrays and original manifest, exact harness patch, empty worker GPU and
  class, both distinct served GPUs, worker lock, 16 GiB delegated cgroup).
- `WORKER_ENVIRONMENT.json` sha256 `888dfcff…`; `SANDBOX_SMOKE.json` sha256 `f2e7fec8…`
  (`outcome.kind=ok`, value 0.5094); sandbox run record committed.
- Server receipts: Qwen4 `servers/qwen4/server-receipt.json` sha256 `d42de2ae…`; Gemma
  `servers/gemma/server-receipt.json` sha256 `37bc44ad…`. Both record the same binary
  `4abcf320…`, spec settings (context 32,768; max 4,096; temperature 0.2; thinking off;
  q8_0 K/V; one sequence; no prompt cache), the model file hashes from the SPEC, distinct GPU
  UUIDs, the shared worker UUID, and `synthetic_smoke_pass=true`.
- Every attempt directory contains `attempt.json`, `manager_charges.jsonl`,
  `worker_charges.jsonl`, the full `search/campaign_ledger.jsonl`, one `run_record.json` per
  proposer call (including invalid/duplicate/unexecuted calls), and one `run_record.json` plus
  determinism/result-channel records per audit run. `work/` trees are not committed; every
  result can be re-read from the records and the pinned harness.
- `scripts/` carries the exact preflight, smoke, server-launch, server-receipt and pilot drivers;
  `COMMANDS.txt` gives the reproducible commands and the stable job keys.
- `MANIFEST.sha256` verifies every committed file in place (`find … | sort` order).

## Tests

- Campaign: 16/16 `rc=0`, `stop=None`, 10 audits each; final readout validates both search
  limits, the joint audit-seed blocks and the single data manifest and raises no mismatch.
- `AR_HARNESS_ROOT` at harness `cbf7a003` (local `~/.paperb-coordinator/harnessa3`):
  `pytest -q r1/tests/test_qwen4_cifar_pilot.py` → **7 passed**. This is a docs/records-only
  branch; no repository code, spec, harness or pin changed.

## Review

Independent review: **ACCEPTED WITH MINORS** at `76d197460f9a97d75dc90ea7dad290ed64d06fd2`, by a
fresh agent that did not produce the run. The reviewer independently reproduced the manifest
(2,262/2,262 OK), the seal (16/16, 320 audit records, both caps), the readout (byte-identical
`readout.json`), the diagnostics, the bindings and the 7/7 focused tests, and found no blocking
issue. Three minors are addressed in this record: (m1) active run time is now reported separately
from worker-card wall/lease time; (m2) the proposal statement now reports the valid rate, not
"parses more"; (m3) the uncited disk observation is removed. The review text is in `REVIEW.md`.
No value above is used until this accepted review is published; publication belongs to the
coordinator.

## Decided alone

Ran the rerun exactly under the re-pinned SPEC on Ada, on fresh cgroups/attempt IDs, with the a1
scene untouched; reconciled the three recorded job keys instead of resubmitting; ran the final
readout only after all 16 `attempt.json` files existed and verified each hash; stopped only our
two server sessions after `PILOT_DONE` and verified both cards free. Did not edit the spec,
harness, patch, pins or any other agent's process; did not report or use a partial readout.

## What happens next

Independent review of this record and its manifest; then the coordinator decides publication and
carries the result to the author as development evidence. The author/coordinator decide whether
any of Exp 1–3 changes the canonical plan or the Qwen4/Kev promotion question. No production
proposer switch follows from this branch.
