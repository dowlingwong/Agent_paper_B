# Compute 20261208-101 — D.3b environment record **completed** (29/29 from the pushed tree); A5 STOP record re-verified (43/43); no runnable Compute card

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), sections "AUTHORIZED (8 Dec 11:50):
R1-D3B-ENV — install the overlay and publish the environment receipt (CPU, parallel)" and
"A5 predict-only STOP (8 Dec 12:35) — commit every manifest-listed file with `git add -f`,
verify manifests in a fresh clone".

**Base.** `origin/main` `483a6f42594af3d638118c2db1be226c933b2cd0`; queue
`origin/coord/coordinator` `b3c1618ae4463f10332c785c8eccee2749f716a4` (fetched this round;
no newer Compute card and no new `tasks/compute` commit since `b3c1618ae`).
**Report parent.** `origin/coord/compute`
`117e196141fc0fd6d9ae872b872bb86df4ef8914` (reports 99/100).

**Delivery branch.** `compute-20261208-d3b-env` @
`6e0c14ecebe1db93a9b1c85d6319460893a64ba7` (parent `bc0231a46`, the record commit).
The A5 STOP branch is unchanged at `dd4844cab80b8006bd43b5f345f0ef257e871dad`.
**Report branch.** `coord-compute-report-20261208-101` (this commit).

## Result (five lines)

- **The D.3b environment record as pushed at `bc0231a46` was incomplete.** `SHA256SUMS.txt`
  lists 29 files but only 26 were committed. `captures/driver-install.log`,
  `captures/driver-verify.log` and `captures/install.out` match `.gitignore` (`*.log` and the
  `*.out` rule) and an ordinary `git add` silently skipped them. Report 100's "`sha256sum -c`
  passes 29/29" held in the **working tree**, not for the published tree — exactly the failure
  the 12:35 card instruction guards against.
- **Fixed on the same delivery branch at `6e0c14ece`.** The exact bytes were recovered from
  the same Ada run directories and the task worktree, hash-checked, and added with `git add -f`:
  `fad3fb1e…` (install driver log, Ada `d3b-env-install-20261208b/driver.log`), `b4872061…`
  (verify driver log, Ada `…20261208c/driver.log`) and `e3b0c442…` (empty `install.out`), all
  equal to the manifest. No record text, receipt, review or manifest byte changed.
- **Fresh-tree verification passes.** A `git archive` export of the pushed tip
  `6e0c14ece` gives `sha256sum -c SHA256SUMS.txt` rc 0, **29/29**. The A5 STOP record is
  likewise complete from its pushed tip `dd4844cab`: rc 0, **43/43**. Both checks are on
  committed trees, not working copies.
- **No runnable Compute card remains.** The only open Compute step is the A5 re-run B, which
  waits on the coordinator's Tier-E review of Local's fix (`a7215f6c`; executable
  `eba246c2`), the author's B signature and the published B note; the D.3b same-job smoke waits
  for the arms-frozen record. The journal has **0** pending intents and **0** event naming a
  `-b` run.
- **Ada is ready for run B and nothing is running.** No `a5`/`d3b` tmux session, cards 0–7 at
  5 MiB / 0 % with no compute apps, the four run-A `attempt-01` directories preserved, and the
  run-B root absent. Deepthought fits a 16-worker terminal audit (load 1.04, 467 GiB available,
  `/work` 774 G, `/ceph` 335 T). Nothing was submitted.

## Evidence and hashes

| Item | Value |
|---|---|
| `origin/main` | `483a6f42594af3d638118c2db1be226c933b2cd0` |
| queue tip / `tasks/compute` tree | `b3c1618ae…` / `e6b5f4544fed40a64918c74efb891cbeb6ca0606` |
| env record branch, before | `bc0231a4600e70aa2d00579cd98a011de003dbec` (26/29 committed) |
| env record branch, after | `6e0c14ecebe1db93a9b1c85d6319460893a64ba7` (29/29) |
| `driver-install.log` | `fad3fb1ea3d20ee001fc60920300e40cb580f6aade0678b3f2bc05a0c9dd80bb` |
| `driver-verify.log` | `b4872061063e3e42a1b2d8ed3dc22271a5082d47e975ae8e69abb0783ee8895b` |
| `install.out` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `SHA256SUMS.txt` (unchanged) | `852531724df44ac6045c335b809bccf026c304694ba741e5426aed55bc45f5ec` — 29 entries |
| `env-receipt.json` (unchanged) | `0c3a63e1d2a0c2e6a22195fa2c8c23e6bba5f959428988a31625168676b370a4` |
| overlay tree / venv freeze (unchanged) | `daece9a8…` / `4dea727f…` |
| A5 STOP record branch | `dd4844cab80b8006bd43b5f345f0ef257e871dad`; `SHA256SUMS.txt` 43/43 |
| Local fix / executable / unsigned B note | `a7215f6c…` / `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` / `50d80bc2…` |
| unsigned B run id | `trackp-p4-p2-a5-predict-20261208-b` (0 journal events; run-B root absent) |
| Capture | `reports/20261208-101-capture.txt` |

## Tests and review

- **No repository code changed**, so no `r1/tests` suite applies. The checks are the two
  fresh-tree `sha256sum -c` runs (29/29 and 43/43) plus read-only queue, journal, host and
  run-root inspection, all in the capture.
- **Review status is unaffected.** The independent review of the environment record
  (`REVIEW.md`, ACCEPTED WITH MINORS @ 2026-12-08 11:23Z) was performed on the **uncommitted
  working-tree record**, which did contain these three files; F5 explicitly notes that "the
  outer `SHA256SUMS.txt` binds the captured files and passes". Restoring the exact reviewed
  bytes returns the committed tree to the reviewed content. The A5 STOP review remains
  **EVIDENCE SUFFICIENT**.
- **Open minors are pre-existing, not introduced here:** F5 (nested run manifests vs final
  driver/status bytes) and F6 (`binding.json` omits interpreter/A3 digests) stay as recorded in
  `REVIEW.md`; this round did not edit `binding.json` or any reviewed byte.
- No test label, evaluation value, sealed row or prediction file was read; no GPU job, lease,
  campaign or install was started.

## Why this correction matters

The three files are the install and verification driver logs (and the empty install stdout) that
the record cites as provenance for the overlay install. Without them the published bundle is
incomplete and cannot be merged as delivered, even though every bound content hash is correct.
The empty `install.out` is consistent with the install writing to stderr (`install.err` is
committed). The fix adds bytes only; it changes no binding, receipt, version or verdict.

## Addendum (12:38Z): Local's 12:34 receipt-binding STOP is not yet carded

Local's `reports/20261208-02-d3b-installed-receipt-stop.md` (`origin/coord/local`
`58aef561b`, `for: coordinator`) reports that the reviewed launcher
`verify_receipts` (`r1/c3/d3/d3b_launch.py` on main `483a6f42`) requires nine **top-level**
fields that the installed receipt carries only nested: `lock_sha256`, `overlay_path`,
`overlay_tree_sha256`, `a3_booster_sha256`, `a3_calibration_sha256`, `a3_train_dev_only`,
`a3_deterministic`, `a3_max_abs_diff`, `a3_reproduction_receipt_sha256`. I read the launcher
check and confirm the requirement. Eight of the nine values are already in the reviewed
captures (lock `d0c16787…`, overlay tree `daece9a8…`, booster `0f54e1ae…`, calibration
`dcc60720…`, train/dev-only `true`, max abs diff `1.11e-16`, A3 receipt `7a97751e…`); the
ninth, `a3_deterministic`, has no explicit repeated-forward capture — the existing evidence is
the cross-runtime train/dev reproduction at `1.11e-16` with `0` rows over `1e-12`, not a
same-process repeat.

This is a **new deliverable that the coordinator has not yet carded**, so I did not build or
sign a successor receipt in this round. It needs (a) a card and an independent review, and
(b) the coordinator's choice on the determinism evidence: cite the existing receipt's
cross-runtime criterion, or route a label-free repeated-forward check in the installed CPU
environment (minutes, no GPU, released train/dev rows only). On a card, Compute can produce a
flattened `r1_d3b_campaign_environment/v1` successor that binds the same installed overlay and
the same A3 receipt, keeps the original receipt intact, and changes no installed byte.

## Idle, running elsewhere and blocked

- **Running (ours):** none. The stopped A5 production tmux session `a5-predict-20261208a`
  (`%16`, pid 1542955) and the diagnostic sessions `a5-predict-diag-20261208a` / `diag2`
  (`%22`/`%23`) no longer exist. The last journal event is `a5-predict-diag2-20261208a`
  (submitted 10:57:56Z); 0 intents are pending and no event names a `-b` run.
- **Idle for us:** Ada cards 0–7 (all 5 MiB / 0 %, no compute apps), TASL-2, TASL-7 and
  deepthought CPU.
- **Running elsewhere (not ours):** none observed on Ada this round (no foreign compute
  process, no `perm` job in `nvidia-smi`). The HTCondor pool was not re-queried because no
  batch work is queued; report 98's read still stands (`760193.0` Paper A held, GPU slots
  `Owner`, NEMO2 slots claimed by other users).
- **Blocked, with dependency and job ID to check next round:**
  1. **A5 predict-only run B** — waits on the coordinator's Tier-E review of Local's
     `a7215f6c` (executable `eba246c2`), the author's signature and the published B note.
     Check: `R1-P4-PHASE2-A5-PREDICT-ONLY-B` row on main, run id
     `trackp-p4-p2-a5-predict-20261208-b`, journal event count for `-b` (now 0), run-B root
     (now absent). Do not reuse `...20261208-a` or retry run A.
  2. **D.3b same-job smoke** — waits on the arms-frozen record (which itself waits on the B
     receipts). Job id when it runs: `d3b-prod-20261208-a` is only a proposed name in Local's
     report; no job exists.
  3. **Launcher-compatible environment receipt** — Local's `58aef561b` STOP; not carded. Needs
     the coordinator's determinism-evidence decision (see addendum).
  4. **Gemma attempt 3** — author decision, low priority, stays stopped at
     `corrected/33210104`; do not retry.

## What happens next (the next round checks this)

1. **Coordinator:** re-run the fresh-tree check on `6e0c14ece` (29/29) and merge the completed
   environment record. Report 100's "29/29" line and the branch tip `bc0231a46` are superseded
   by `6e0c14ece`; the bound file hashes are unchanged. Also route the successor receipt
   requested by Local's `58aef561b`, including the `a3_deterministic` evidence decision above.
2. **Watch for the published B note** (`R1-P4-PHASE2-A5-PREDICT-ONLY-B`, `code_commit`
   `eba246c2…`, run id `trackp-p4-p2-a5-predict-20261208-b`). On publication: reconcile the
   journal (currently no `-b` event), run `authorize` at the exact executable on Ada, then the
   13 arms with fresh attempt directories, one card per process, `CUDA_VISIBLE_DEVICES` and the
   PID-on-leased-card check. Do not reuse run-A directories and do not retry run A.
3. **No same-job smoke before the arms-frozen record** is published; no other Ada work while the
   A5 re-run is pending. Keep the 0.001 ceiling and the signed tolerance rule unchanged.
4. Routine host/pool watch continues; no batch GPU work is queued.

## Decided alone

Recovered the missing bytes from the same Ada run directories and task worktree instead of
reconstructing logs; added them to the existing delivery branch because `SHA256SUMS.txt` binds
their exact paths and names; used `git archive` exports of the pushed tips (exact committed
trees) for both fresh-tree checks; left `binding.json`, `RECORD.md`, `REVIEW.md` and every
receipt untouched; did not amend, rewrite or force-push any branch; started no GPU job, lease,
campaign or install.

## Process note

Report 100 was accurate for the working tree but not for the published tree. This report
supersedes that line rather than editing report 100. No force push was used: the delivery branch
moved forward by one ordinary commit (`bc0231a46` → `6e0c14ece`).
