# Compute 20261211-215 — A4 build-inputs PASS; `measure` STOP on a deterministic runner defect; no admission/preflight/dry-run

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(build-inputs → measure → admit → preflight → train/dev dry-run);
`compute/20261210-02` — D.3c engineering smoke remains blocked.

**Base.** `origin/main`
`673d5ff6317fa18571ceb20ade4dfe83d49727b6`; coordinator queue
`ee19f980a46ae810c2b91f735524624fc0c72338`; report parent
`origin/coord/compute` `6d59d067934a9fabc56e3205574abea46da2a6bf`
(report 214).

**Deliverable branch.** `compute-20261211-round215`, based on
`origin/coord/compute` @ `6d59d0679`. Its tip is the commit adding this
report, its capture, the preserved attempt evidence and
`reports/SHA256SUMS-215`; the full tip is stated in the round delivery
line. `coord/compute` is advanced by fast-forward; no history is rewritten.

## Result (six lines)

- **Step (1) `build-inputs` PASSED** from attempt `f` on the merged A4
  split fix. The manifest has `n_predictions=6658`,
  `proposal_ids_sha256=9ebc6139…` (the A5 roster digest), and exactly
  `dropped_forbidden_fields={"g5":{},"sweep1":{"metric":4999},"sweep2":{"metric":5012}}`.
  The manifest SHA-256 is `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23`.
- **Step (2) `measure` STOPped at the reviewed runner before any model
  call** (attempt `h`, rc 2):
  `{"kind":"infrastructure","pass":false,"reason":"server command line: command failed","schema":"r1_c3_a4_stop/v1"}`.
  This is **not** a host failure: `a4_run.py` invokes
  `tr "\0" "\n" /proc/<pid>/cmdline` with the file as an operand; GNU
  coreutils 8.32 `tr` takes only two operands and exits 1 with
  `extra operand`. The pattern is deterministic on every host.
- **The same defect blocks `preflight`.** Four call sites use the same
  file-operand form: `r1/c3/a4_run.py` lines 746 and 750
  (`_measurement_identity`, cmdline and environ), 914
  (`_recheck_isolation`, environ) and 1017 (`preflight`, cmdline). The
  stdin form (`tr "\0" "\n" < /proc/<pid>/cmdline`) works (rc 0), so the
  fix is local to those four reads, but it changes the reviewed execution
  bytes.
- **No admission, post-load preflight or train/dev dry-run ran.** The
  measurement server loaded the pinned GGUF and then was stopped; no
  measurement receipt exists, the lease has no measurement pin, and no
  attempt directory, model call, label read or prediction was created.
  Held device time is about **0.04 GPU-hours** (one card, ~2.2 min model
  load; zero forecast calls), far below the 8-hour reporting threshold.
- **One Compute operator error preceded the STOP.** Attempt `g` exited
  rc 7 in Compute's card-picker (`subprocess.run(...).stdout` was `None`
  without `capture_output=True`); it selected no card, started no server
  and touched no GPU. It is disclosed and preserved; attempt `h` fixed
  only the picker and then hit the runner defect.
- **No other Compute card is runnable.** D.3c is still blocked at its
  named prerequisites; HPO-REF, theory diagnostics and the inherited kit
  c1/G.1b cards are closed. This round ends with no live job and no
  prediction run.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free Ada steps | **BLOCKED / STOP** | Step (1) PASS. Step (2) `measure` cannot pass with the reviewed `a4_run.py`: the `tr` file-operand bug at four sites makes every measurement/preflight STOP. Owner: Local to fix with a production-host regression test; Coordinator to review/merge and update the A4 run-note binding; Compute to rerun measure → admit → preflight in a new attempt `i`. No prediction run before the signed `R1-A4-PREDICT-ONLY` note. |
| `compute/20261210-02` — D.3c engineering smoke | **PENDING / BLOCKED** | C4 is accepted but unmerged; C5–C9, the fixed fixture, the sidecar adapter/head/calibration digests, the seed-namespace check, the filled pre-declaration pins/signature and the engineering-scope authorization are absent. Owner: Local/Design; Compute's C5/C6/C8 follow. |
| HPO-REF stage | **CLOSED** | Final record on `main` `a8371656`; single analysis reproduced D.3a/D.3b exactly; all STOPs preserved. No rerun. |
| Theory diagnostics P1/P2 | **CLOSED** | Record on `main` `8df52bf7`; addendum `af46ec21` accepted; Writer appendix reviewed. No Compute run remains. |
| Inherited kit c1 / `compute/20261126-04`, G.1b, REL-T1-G1B copy, survey, houseprice, screening | **CLOSED** | kit c1 and its launch path merged `166db0eb`; G.1b 460/460 determinism PASS; seven-node copy, redacted survey, houseprice three-attempt PASS and 10,164/10,164 screening run published. No rerun. |

## Jobs and recorded IDs

**Nothing is live for Paper B.** Ada `ucrtasl` was checked after the
STOP: no `a4-*` tmux session, no `llama-server` for this model, loopback
port 18080 free. No HTCondor job was submitted.

| Job / stable name | Host | Started (UTC) | State at cutoff |
|---|---|---|---|
| `a4-build-inputs-20261211f` | Ada `ucrtasl`, user `zli538` | `2026-12-11T09:25:50Z` | **complete rc 0** at `09:55:23Z`; manifest `ab6d8239…`; tmux gone |
| `a4-preflight-20261211g` | Ada | `2026-12-11T10:06:15Z` | **rc 7**, operator picker bug before any card/server action; sealed |
| `a4-preflight-20261211h` | Ada | `2026-12-11T10:08:28Z` | **rc 2 STOP** at `server command line`; server stopped; scene preserved at `/data1/zli538/a4_preflight_20261211h/` |

The journal records `intent` and `submitted` for `g` and `h` with the
stable keys above. It has no live ID for this round because the attempt
`h` job has exited and its remote scene is preserved by path and hash.
The next round must look up these keys and the attempt directories, not
resubmit them.

Recorded IDs the next round must **not** rerun or treat as live:

| Job/run | State |
|---|---|
| `a4-build-inputs-20261211c` | STOP rc 2 at the publication guard (report 209); sealed |
| `a4-build-inputs-20261211d` | rc 4 operator failure before `build-inputs`; sealed |
| `a4-build-inputs-20261211e` | STOP rc 2 on the split equality (report 210); sealed |
| `a4-build-inputs-20261211f` | complete rc 0 (this report); inputs are the bound bundle |
| `a4-preflight-20261211g` | rc 7 operator failure (this report); no host effect |
| `a4-preflight-20261211h` | STOP rc 2 runner `tr` defect (this report); sealed |
| `a4-valuesfree-20261211a` / `b` | `b` complete rc 0 (report 206); `a` superseded rc 3 |
| `hpo-completion2-20261211b` / `hpo-ref-analyse-20261211a` | complete and closed |
| `hpo-final-verify-20261211a` | complete read-only seal check |
| `theory-diagnostics-20261211a` / `b` | complete and accepted |

## Tests and review

- This report branch is docs/evidence only. `git diff --check` reports one
  trailing space inside the byte-preserved attempt `f` log (a captured
  `review_scope` line); the evidence is kept byte-identical rather than
  edited. The branch adds the report, a text capture, the preserved
  attempt `f`/`h` evidence and `reports/SHA256SUMS-215`. No code, test, pin, note,
  signed file, label, sealed path, model or host state was changed.
- The defect was reproduced on the same Ada host:
  `/usr/bin/tr "\0" "\n" /proc/<pid>/cmdline` exits 1 with
  `extra operand`; the stdin form exits 0. GNU coreutils is 8.32.
  The reviewed `a4_run.py` is byte-identical to the bound
  `2c3d7c1c…`.
- **Review verdict: not applicable to this docs-only STOP.** The runner
  fix is a code unit: it needs an independent tier-E review, a
  regression test that exercises the real `_default_command` against a
  live spawned process (the synthetic-only review missed this), and a
  matched full-suite comparison. Compute did not patch the runner or
  work around the STOP.
- The attempt `f` numbers were re-derived from the committed manifest
  bytes; the two code hashes and the signed amendment hash were rechecked
  in the full detached checkout before the preflight started.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `673d5ff6317fa18571ceb20ade4dfe83d49727b6` |
| Coordinator queue at the cutoff | `ee19f980a46ae810c2b91f735524624fc0c72338` |
| Report parent (`coord/compute` 214) | `6d59d067934a9fabc56e3205574abea46da2a6bf` |
| Reviewed A4 execution commit | `c04ffc2aeba790d4dd75382d16e298504229363d` |
| Independent review commit | `35e29160521be08307cfcfedf1d9f9f6c96357bb` |
| `r1/c3/a4_run.py` at the reviewed tip | `2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Attempt `f` inputs manifest | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` |
| 6,658-ID roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| P3 split v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |
| Attempt `h` log | `d0b64128716ff75b553070cee36fe4b26f4276a3bbd1c264bdcece88ddf8b6d7` |
| Attempt `h` measure STOP JSON | `590645acac493ff4694296516a6e6f06f8a2afa358bcb2860f8168f0eac39011` |
| Attempt `h` server log | `b690a36a3f6e2b2941e5189715d4dc420671151b4cb911d8cfdd52f802300a50` |
| Attempt `h` runtime | `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` |
| Attempt `h` lease | `a26db37443bbb0bfac72997a79eea2ed62350b75221de323d149abe636c24762` |
| Leased card | `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` (Ada index 1, RTX 6000 Ada, 39,328 MiB free at selection) |
| Capture | `reports/20261211-215-capture.txt` (hash in `reports/SHA256SUMS-215`) |

## What happens next

1. **Local (blocking A4):** fix the four `tr`-with-file-operand reads in
   `r1/c3/a4_run.py` (lines 746, 750, 914, 1017) so the NUL-separated
   `/proc/<pid>/cmdline` and `/proc/<pid>/environ` bytes are read without
   a file operand (read the bytes and translate NULs in Python, or feed
   the file on stdin). Add a regression test that runs the production
   `_default_command` against a live spawned process for both paths; keep
   the hash-before-parse and every other check unchanged. Push for
   independent review; full suite.
2. **Coordinator:** review/merge the fix. Because the A4 run authorization
   draft binds the execution commit and `a4_run.py` SHA-256, update the
   draft binding (the signed amendment does not pin the runner) and
   re-route the note. No signed prediction run exists yet.
3. **Compute, after the merge:** new attempt `i` (fresh full detached
   checkout of the new execution commit) runs measure → admit → post-load
   preflight on one leased RTX 6000 Ada, then reports the values-free
   receipts. The train/dev dry-run (`predict`/`replay`/`score`) still
   waits for the signed `R1-A4-PREDICT-ONLY` note and its `code_commit`
   binding.
4. **D.3c:** keep pending; re-run the prerequisite check only when C4 is
   merged and C5–C9, the fixture, the sidecar digests, the seed-namespace
   check, the filled pre-declaration and the engineering authorization
   are published.
5. **Do not rerun** attempts `c`/`d`/`e`/`f`/`g`/`h`, HPO-REF, the HPO
   completion, theory diagnostics or the values-free counts. No test or
   evaluation value was read.

**Decided alone:** treated the `tr` failure as a deterministic runner
defect, not a host/infrastructure loss, and did not patch or shim the
runner to get past it; preserved the attempt `h` scene and stopped the
measurement server; chose GPU 1 by largest free memory at admission
(shared card, memory fits); used a new stable key and new attempt
directory for the retry after the operator picker error; wrote only this
close, its capture, the preserved evidence and the checksum file.

**Worktree hygiene.** The assigned worker worktree is a preserved Dec-9
checkout (staged additions absent from the working tree, many untracked
entries); it was not modified, cleaned or reset. This round's report and
captures were assembled in the isolated worktree
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver215`.
