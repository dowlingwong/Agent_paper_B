# D.3b official nine-case same-job smoke — attempt c **PASS** at `ee80538c`

**Task ID.** `compute/20261208-01` (D.3b first priority), card sections
"AUTHORIZED (8 Dec 17:10): run the D.3b official same-job smoke now" and
"RERUN NOW (8 Dec 19:30): official D.3b smoke at CODE_COMMIT =
`ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`".
**Base.** code `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`; `origin/main`
`dd1f1fe00f7abc1aa66fc5204d75bc8137864c35` (docs-only descendant: launch-commit
review 2); queue read at start `origin/coord/coordinator`
`0acd499b76d490834dde92732f0802f25e6f3e83`.
**Delivery branch.** `compute-20261208-01-d3b-smoke-pass` (docs-only; parent
`dd1f1fe00`). The attempts a/b STOP record in `RECORD.md` is preserved.

## Result (five lines)

- **PASS: all nine cases passed.** `SMOKE_EXIT=0`; the console line is
  `PASS d3b-smoke-eng-20261208c 3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac`;
  `receipt.json` has `status: PASS` and `cases_passed: [1,2,3,4,5,6,7,8,9]`.
  Its sha256 is the same `3774fc4e…` and `sha256sum --check --strict` on the
  driver's 49-entry `SHA256SUMS` is clean (`f933c273…`).
- **One attempt, no duplicate:** `d3b-smoke-eng-20261208c` on Ada card 2
  (`GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`), window
  `18:20:35Z–18:23:42Z`. Nothing was resubmitted when the worker round was
  interrupted; the run had already finished, its tmux session is gone and no
  second `-c`/`-d` process or run directory exists.
- **Token recording is positive per call:** one `llm_call` event,
  `prompt_tokens 535`, `completion_tokens 119`, `parse_ok true`,
  `charged_calls 1`; six tokenizers load offline with prompt counts
  477 / 501; the P.4 prompt equality is `2.78e-17` (E1) and `0.0` (fresh E2).
- **Capacity:** lease held 184.69 s (`0.0513` device-hour); synthetic campaign
  wall `5.229 s`, proposer `5.224 s`, worker `0.00023 s`, Kev sidecar GPU
  `14.271 s`; joint peak `31,768 MiB` of `49,140 MiB` with **0 co-tenants**,
  torch peak allocated `8.99 GB` / reserved `9.28 GB`. The synthetic campaign
  timing is an engineering figure, not a D.3b production-campaign projection.
- **No production campaign, no label/test read, and no launch authority.** The
  fixture is synthetic and `ENGINEERING_ONLY`. This receipt lets the launch
  note bind a PASS; the D.3b launch itself still waits for the author's launch
  line.

## Nine cases

| Case | Name | Status | Decisive evidence |
|---|---|---|---|
| 1 | `startup` | **PASS** | A3/A5 pins, six tokenizers, overlay, prompt hashes and positive token use checked |
| 2 | `a5_e1_e2` | **PASS** | E1 max abs error `2.78e-17`, fresh E2 `0.0`; 2 forecasts, 0 fallbacks |
| 3 | `a3_e1_e2` | **PASS** | E1 and fresh E2 max abs error `0.0`; 0 forecasts, 0 fallbacks |
| 4 | `delayed_response` | **PASS** | 1 forecast, 0 fallbacks, parity error `0.0` |
| 5 | `reply_failures` | **PASS** | HTTP 503 fallback recorded and charged; 1 forecast, 1 fallback |
| 6 | `process_loss` | **PASS** | sidecar loss detected; GPU PIDs and lease checked before/after |
| 7 | `wrong_digest` | **PASS** | `SidecarPinMismatch` on the all-zero digest |
| 8 | `accounting_boundary` | **PASS** | incomplete attempt `06-attempt-01` excluded; replay accounting consistent |
| 9 | `last_health_exit` | **PASS** | proposer exit 0; both sidecars exit 0; identity, lease, endpoint, model, `n_ctx 32768`, one slot all checked |

## Timings, tokens and capacity (from `receipt.json`)

| Item | Value |
|---|---|
| lease held | `184.688 s` = `0.05130` device-hour |
| proposer residency | `109.812 s` |
| sidecar residencies | `70.554 s` (pid 3831254), `33.994 s` (pid 3838249); both exit 0 |
| synthetic campaign wall | `5.2286 s` |
| proposer time | `5.2239 s` |
| worker time | `0.000231 s` |
| Kev sidecar GPU time | `14.2710 s` |
| sidecar torch threads | `16` (P.4 interpreter `3.12.10`, torch `2.6.0+cu124`, transformers `5.19.0`) |
| joint peak (reference phase, co-resident) | `31,768 / 49,140 MiB`; own PIDs `21,682 + 9,360 MiB`; co-tenants `0`; `18:22:34Z` |
| after exit | `713 MiB` used, `48,427 MiB` free, co-tenants `0`; `18:23:41Z` |
| torch peak | allocated `8,992,506,880 B`, reserved `9,279,897,600 B` |
| manager call | event `d1ba4522e3214790`, campaign `digits_mlp__s91001`, trial `…-trial-001`; 535 prompt / 119 completion tokens; `parse_ok true`; latency `4035.3 ms` |
| P.4 prompt equality | E1 `2.7755575615628914e-17`; fresh E2 `0.0` |
| tokenizer prompt counts | `laya-typed-decisions` 477; `startlux-0.8b-instant`, `startlux-2b-instant`, `startlux-4b-instant`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base` 501 each |

Prompt digests: E1 `2ff4674af630ce2da9aefd50305b379f1aec22763d00517f7dd76efd742b1f69`;
fresh E2 `e50d499c8e37a0bd82671d67ba6698f24d94a4eb863076f87a13a9ab3ae7a52b`.

## Preflight (all passed before dispatch)

Scratch clone `code-ee80538c`, clean at
`ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`; harness
`9bb416805175149eb87b71f28d77530572aa4bce`.

| Check | Result | Capture |
|---|---|---|
| P4 import (`yaml`, `torch`, `learned`, `d3b_smoke_reference`) | rc 0, torch `2.6.0+cu124` | `preflight-20261208c/p4-import.*` |
| `-m r1.c3.d3.learned --help` in the P.4 interpreter | rc 0 (`P4_ENTRY_RC=0`) | `preflight-20261208c/p4-entry.*` |
| Campaign import `r1.c3.d3.d3b_smoke` under shim:overlay | rc 0 (`CAMPAIGN_IMPORT_OK`) | `preflight-20261208c/campaign-import.*` |
| `test_d3_learned.py -k frozen_a5_uses_sft_input` in the P.4 venv | **1 passed, 10 deselected** (not SKIP) | `preflight-20261208c/torch-test.*` |
| `bash -n` on `run.sh` | rc 0 | `preflight-20261208c/bash-n.*` |
| `sha256sum --check --strict` on the 40-entry `STATIC.sha256` | **40/40 OK, rc 0** on the read-only recheck from the artefacts root | `captures/static-recheck-c.txt` |
| `load_a3` / `bind_a5` against the frozen record | A3 digest `a5ca8500…7bc0f523`, A5 digest `a27ed3f1…4caea0e`; verify-seeds PASS | `captures/d3b-smoke-eng-20261208c/check-learned-A3.log`, `…/check-learned-A5.log` |
| offline A5 load | 426/426 weights loaded | `captures/d3b-smoke-eng-20261208c/a5-offline.log` |

**Disclosed preflight rc anomaly:** the preflight wrapper ran the static check
from `/data1/zli538/paperb_arms_frozen_20261208/staging-20261208a`, not from
the artefacts root, so `sha256sum` could not open the 40 manifest entries and
returned `STATIC_RC=1`; see the erratum below. A read-only re-run from
`/data1/zli538/paperb_arms_frozen_20261208/artefacts` gives 40/40 `OK` and
`STATIC_RECHECK_RC=0` (`captures/static-recheck-c.txt`). The preflight wrapper
is committed verbatim at `captures/preflight_20261208c.sh`.

**m2 wording:** the receipt field `artifact_manifest_sha256` is
`ca28927a525e7efae7dea6f6c5f5889e27ff10967b076114e5f3cd98de366d7f`; it is the
SHA-256 of the committed
`docs/r1/proposals/d3b_same_job_smoke_20261208/staging.json`, not a value the
driver recomputed. The artefact rehash evidence is case 1's `a5_files` hashes
in the receipt and the committed `check-learned` A3/A5 digests.

## Erratum — preflight capture integrity (8 Dec 2026; review m1/m2)

The committed `preflight-20261208c/static.out` and `static.err` were not the
bytes the inner 17-entry `preflight-20261208c/SHA256SUMS` recorded. The wrapper
(`captures/preflight_20261208c.sh`) ran
`sha256sum --check --strict STATIC.sha256` from the manifest's own directory,
`/data1/zli538/paperb_arms_frozen_20261208/staging-20261208a`, instead of from
the artefacts root its paths are relative to. It therefore set `STATIC_RC=1`
with stdout
`bfca3cb2896dcae9b47f4b513db717b5d45650d7673c2d911e2c4b6f903fd25a`
(3,868 bytes) and stderr
`8d50c629b22ae8221c48d9c23c60b10850c97a5ce94d91576e4af917d77be23e`
(4,602 bytes). About eight seconds after the inner manifest was written, the
read-only recheck overwrote both files with its own 40/40 `OK` output
(`f4c4f846…` and the empty-file hash `e3b0c442…`), and the outer manifests were
made from those replacement bytes.

The original files did not survive as files on Ada, but their inputs are
unchanged and the command is deterministic: re-running it from the same
directory reproduces both hashes exactly. This commit restores those original
bytes, so `preflight-20261208c/SHA256SUMS` now verifies 17/17. The corrected
recheck stays separate in `captures/static-recheck-c.txt`
(`STATIC_RECHECK_RC=0`). The cause is the wrapper's working directory, not a
manifest mismatch; the nine-case PASS is unaffected because `verify_receipts`
does not read these captures and the driver checks the frozen artefacts itself.
The wrapper is committed verbatim from the round; do not re-run it in place,
because it recreates `preflight-20261208c/`.

## Frozen bindings

| Item | Value |
|---|---|
| code commit / published main at launch | `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` |
| receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| run `SHA256SUMS` | `f933c2735872eee4737ad71a139d699126929f32d707f4952f056044dc851909` (49 entries, strict clean) |
| console log | `eb1571e0bcce4fe2026a82d796a0d69a05aa7af7044660b72edfb9786590514f` |
| arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| fixture | `53f126747d29523aeadc9d42fc059db121309b6c3e20c13426b0727e0c3c97c5` |
| deployment draft | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| pre-declaration | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| artifact manifest (`staging.json`) | `ca28927a525e7efae7dea6f6c5f5889e27ff10967b076114e5f3cd98de366d7f` (file hash, not a rehash) |
| campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| schema / label | `r1_d3b_same_job_smoke/v1` / `ENGINEERING_ONLY` |
| Ada host | `ucrtasl` / `zli538`; driver `545.23.08`; RTX 6000 Ada 49,140 MiB |
| lease | card 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`; CPUs 64–79; `gpu2.lock` + `cpus-64-79.lock` |

## Journal and reconciliation

| Event | Key | Remote evidence |
|---|---|---|
| intent | `d3b-smoke-eng-20261208c` | recorded 18:20:27Z before launch |
| submitted | `d3b-smoke-eng-20261208c` | tmux pane_pid `3821536`; run dir `/data1/zli538/paperb_d3b_smoke_20261208/d3b-smoke-eng-20261208c`; console log; card 2 |

The coordinator's 19:25/19:30 restart note was honoured: the first act this
round was a read-only reconciliation. At `18:39:39Z` Ada had **no**
`d3b-smoke`/`paperb` tmux session, the run directory existed, and the console
showed `SMOKE_EXIT=0`. No new intent, submission or output directory was
created. At the final check cards 0–2 carried another user's processes
(`jzhan744`, PIDs `3937844`, `3949745`, `3949746`); cards 3–7 were empty;
every `gpu0–7` and `cpus-64-79` lock was free; no Compute tmux was present.
The foreign processes were not touched.

## Checks, review and limits

- The receipt is written by the driver; the driver `SHA256SUMS` verifies in
  full (49/49), and the console PASS line names the receipt digest.
- Case evidence is synthetic (`ENGINEERING_ONLY`); no T1/G.5 label, test
  proposal, sealed tree or private prediction vector was read or printed.
- **Independent review:** `D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md`
  (on main), **ACCEPTED WITH MINORS** @
  `85be524fd09927acb9356e1caa9182fb87b2b474`. m1 and m2 are addressed by the
  erratum above; m3 is a capacity reading in the review's Part 2 and does not
  change this record's figures. Compute does not self-accept.
- No production campaign, proposer budget or sidecar forecast outside the
  nine synthetic cases was consumed. GPU-hour figure: `0.0513` device-hour,
  far below any reporting threshold.

## What happens next

1. **Coordinator:** the independent review is in (ACCEPTED WITH MINORS @
   `85be524fd`; m1/m2 now addressed). The D.3b launch note may bind
   `CODE_COMMIT ee80538c…` and smoke receipt `3774fc4e…` (the launch-commit
   review at `ee80538c`, sha256 `8a342033`, is already on main).
2. **Author:** the D.3b launch line remains the author's; this record grants
   no launch authority.
3. **Compute:** no further smoke on `ee80538c`; no rerun, no new ID. Ada cards
   3–7 and deepthought are available. Deepthought at `18:44Z`: 40 CPUs, load
   `0.81`, 471 GiB available, four TITAN X idle (`12,288 MiB` each), pool
   `630` slots (`594` claimed, `31` unclaimed) — usable for the D.3b terminal
   CPU audits when authorised.
4. The a/b FAIL receipts and `RECORD.md` stay as the historical STOP record.

## Decided alone

Reconciled the interrupted run from live remote state instead of resubmitting;
did not create a new attempt ID; ran only read-only checks (receipt/manifest,
static recheck, host state) and copied captures; disclosed the `static.rc`
capture anomaly and re-verified the manifest from the correct root.
