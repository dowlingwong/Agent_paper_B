# Compute 20261211-216 — round close: A4 still blocked on the unpublished `tr` fix; D.3c prerequisites absent; runner operand audit clean

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(`build-inputs` → `measure` → `admit` → `preflight` → train/dev dry-run);
`compute/20261210-02` — D.3c engineering smoke. This is a round-close and a
read-only audit, not a new attempt and not a scientific result.

**Cutoff.** Final fetch and live checks at `2026-12-11T10:47Z`.

**Base.** `origin/main`
`673d5ff6317fa18571ceb20ade4dfe83d49727b6`; coordinator queue
`00a1b21dd5de8bb7577ad3fba9040bd9e772aab9`; report parent
`origin/coord/compute` `12a039470b31cd0302662790121793618f75ba5b`
(report 215).

**Deliverable branch.** `compute-20261211-round216`, based on
`origin/coord/compute` @ `12a039470`. Its tip is the commit adding this report,
its captures and `reports/SHA256SUMS-216`; the full tip is stated in the round
delivery line. `coord/compute` is advanced by fast-forward; no history is
rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4 is blocked at Local's
  unpublished `tr` fix; D.3c is blocked at named prerequisites. Nothing was
  submitted, no lease was taken and no Paper B job is live.
- **`main` and the queue have not moved past 11:25.** `origin/main` is
  `673d5ff63` and `origin/coord/coordinator` is `00a1b21dd`; the only movement that
  bears on Compute after report 215 is Local's D.3c fixture and its review,
  neither merged.
  `r1/c3/a4_run.py` on `main` still hashes `2c3d7c1c…` and still contains the
  four bad `tr` calls, so `measure` would STOP again exactly as in report 215.
- **The independent operand audit found no second defect.** All 20
  subprocess/`_run_checked` sites in `r1/c3/a4_run.py` were inspected: the four
  `tr "\0" "\n" /proc/<pid>/{cmdline,environ}` calls are the only commands that
  pass a file operand to a stdin-only filter; `ss`, `nvidia-smi` and
  `sha256sum` are operand-correct, `a4_freeze.py`'s only subprocess call is
  `git`, and `a4_contract.py` has none. The failure was reproduced on a second
  host (deepthought, GNU coreutils 8.30): file operand rc 1 `extra operand`,
  stdin form rc 0. This confirms report 215's defect and adds no new one.
- **D.3c has advanced but is still not startable.** C4 `6210b29a2` is accepted
  (`bb349135f`) and the fixed fixture `b8081b6a4` is accepted at
  `2fc387b066`; neither is an ancestor of `main`. The pre-declaration remains
  `approved: false` / `frozen: false` with every pin `<pending>`; the smoke spec
  is `approved: false`; there is no D.3c engineering authorization on `main`;
  the G.5 completion and cross-host receipts are still pending. Compute's
  C5/C6/C8 cannot start against absent interfaces or without the smoke scope.
- **The host scene is clean for Paper B.** Ada has only the old `hfup`, `perm`,
  `perm2` tmux sessions, no `a4_*`, `llama-server` or A4 process, and all eight
  cards are busy with foreign work. deepthought has no tmux session, load 1.94,
  no Paper B process, and `condor_q -submitter dwong` shows 0 jobs (one other
  user's job is running in the pool). No job ID is live for this round.
- **The inherited kit c1 / G.1b / REL-T1-G1B / survey / houseprice / screening
  cards remain closed.** kit c1 and its launch path merged `166db0eb`; G.1b is
  460/460 determinism PASS. No rerun and no new evidence read occurred.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free Ada steps | **BLOCKED (P0)** | Step (1) `build-inputs` PASS (report 215, manifest `ab6d8239…`). Step (2) `measure` STOPs at the four `tr` file-operand reads; `admit`/`preflight` follow only after a PASS. Owner: Local to publish the fix with a real-process regression test; Coordinator to review/merge and update the A4 run-note binding; Compute then reruns `measure` → `admit` → `preflight` as attempt `i` from a fresh full detached checkout. |
| `compute/20261210-02` — D.3c engineering smoke | **PENDING / BLOCKED (P1)** | C4 and the fixed fixture are accepted but unmerged; C5–C9, the sidecar adapter/head/calibration digests, the seed-namespace check, the filled pre-declaration pins, the smoke-spec approval and a separate engineering authorization are absent. Owner: Coordinator (merge), Local/Design (units and pins), Compute (C5/C6/C8 after the interfaces). |
| Inherited kit c1 / `compute/20261126-04`, G.1b, REL-T1-G1B copy, survey, houseprice, screening | **CLOSED** | kit c1 and launch path `166db0eb`; G.1b 460/460 PASS; seven-node copy, redacted survey, houseprice three-attempt PASS and 10,164/10,164 screening published. No rerun. |
| HPO-REF stage | **CLOSED** | Final record on `main` `a8371656`; completion attempt 2 PASS (252/252 audits); single analysis reproduced D.3a/D.3b exactly. No further run. |
| Theory diagnostics P1/P2 | **CLOSED** | Record on `main` `8df52bf7`; addendum `af46ec21` accepted; Writer appendix reviewed. No Compute run remains. |

## Independent runner audit (read-only)

Source: `origin/main` `673d5ff63`; capture `runner-audit.txt`.

| Site | Command | Operand assessment |
|---|---|---|
| `a4_run.py:622` | `ss -ltnp "sport = :<port>"` | correct: one filter expression, no file operand |
| `a4_run.py:688/781/868/936` | `nvidia-smi --query-…` | correct: option/value arrays |
| `a4_run.py:740-742/769/1005/1009/1013` | `sha256sum <file>` | correct: `sha256sum` takes file operands |
| `a4_run.py:746` | `tr "\0" "\n" /proc/<pid>/cmdline` | **faulty**: `tr` reads stdin only |
| `a4_run.py:750` | `tr "\0" "\n" /proc/<pid>/environ` | **faulty** |
| `a4_run.py:914` | `tr "\0" "\n" /proc/<pid>/environ` | **faulty** |
| `a4_run.py:1017` | `tr "\0" "\n" /proc/<pid>/cmdline` | **faulty** |
| `a4_freeze.py:236` | `git -C <root> <args>` | correct: explicitly an option/value array |
| `a4_contract.py` | none | — |

Host reproduction (`tr-behaviour.txt`):

```text
deepthought, tr (GNU coreutils) 8.30
tr "\0" "\n" /proc/self/cmdline   -> rc=1, tr: extra operand '/proc/self/cmdline'
tr "\0" "\n" < /proc/self/cmdline -> rc=0
```

Ada's GNU coreutils 8.32 gave the same rc 1 in report 215. The defect is
deterministic and host-independent; it is not a host loss.

## Jobs and recorded IDs

**Nothing is live for Paper B.** Read-only checks at `2026-12-11T10:47Z` are in
`ada-state.txt` and `deepthought-state.txt`.

| Job / stable name | Host | State at cutoff |
|---|---|---|
| `a4-build-inputs-20261211f` | Ada `ucrtasl`, `zli538` | complete rc 0 (report 215); tmux gone |
| `a4-preflight-20261211g` | Ada | rc 7 operator picker bug; sealed, no host effect |
| `a4-preflight-20261211h` | Ada | rc 2 STOP at `server command line`; server stopped, scene at `/data1/zli538/a4_preflight_20261211h/` |

Recorded IDs the next round must **not** rerun or treat as live:
`a4-build-inputs-20261211c` (publication guard), `-d` (operator rc 4), `-e`
(split equality), `-f` (complete), `a4-preflight-20261211g`/`h`,
`a4-valuesfree-20261211a`/`b`, `hpo-completion2-20261211b`,
`hpo-ref-analyse-20261211a`, `hpo-final-verify-20261211a`,
`theory-diagnostics-20261211a`/`b`.

The journal has no live ID for this round and no `intent`/`submitted` event
was written because nothing was submitted.

## Tests and review

- This report branch is docs/evidence only. `git diff --check` passes; it adds
  the report, four text captures and `reports/SHA256SUMS-216`. No code, test,
  pin, note, signed file, label, sealed path, model or host state was changed.
- The runner audit is a read-only grep plus one host reproduction; it does not
  patch or shim `a4_run.py`.
- **Review verdict: not applicable to this round-close/audit.** The `tr` fix is
  a code unit: it needs an independent tier-E review, a regression test that
  exercises the production command path against a live spawned process, and a
  matched full-suite comparison. Compute did not patch the runner or work
  around the STOP.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `673d5ff6317fa18571ceb20ade4dfe83d49727b6` |
| Coordinator queue at the cutoff | `00a1b21dd5de8bb7577ad3fba9040bd9e772aab9` |
| Report parent (`coord/compute` 215) | `12a039470b31cd0302662790121793618f75ba5b` |
| `r1/c3/a4_run.py` on `main` | `2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056` |
| `r1/c3/a4_freeze.py` on `main` | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/a4_contract.py` on `main` | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| D.3c C4 candidate | `6210b29a261a793b731bc7a079ffd044fedaec33` |
| D.3c C4 review | `bb349135fba1ce84caebfc92d97013ad3203e680` |
| D.3c fixture candidate | `b8081b6a4477dc9cb045430a935b90f085ec245f` |
| D.3c fixture review | `2fc387b06687635e0628de583919391b2e664462` |
| A4 attempt `f` manifest (report 215) | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` |
| A4 attempt `h` log (report 215) | `d0b64128716ff75b553070cee36fe4b26f4276a3bbd1c264bdcece88ddf8b6d7` |

Capture hashes are in `reports/SHA256SUMS-216`.

## What happens next

1. **Local (blocking A4):** publish the `tr` fix (read `/proc/<pid>/cmdline`
   and `/proc/<pid>/environ` in Python, or on stdin) at all four sites, with a
   regression test that runs the production `_default_command` against a live
   spawned process. Keep the hash-before-parse and all other checks unchanged.
2. **Coordinator:** review and merge the fix; update the A4 run-note binding
   (`a4_run.py` is not pinned by the signed amendment), then tell Compute the
   reviewed execution commit.
3. **Compute, after the merge:** attempt `i` from a fresh full detached
   checkout of the reviewed commit runs `measure` → `admit` → post-load
   `preflight` on one leased RTX 6000 Ada. The train/dev dry-run still waits for
   the signed `R1-A4-PREDICT-ONLY` note.
4. **D.3c:** merge C4 and the fixture; then Local/Design publish C5–C9, the
   sidecar digests, the seed check, the filled pre-declaration pins and the
   engineering authorization. Compute then starts C5/C6/C8; do not start the
   smoke before that.
5. **Do not rerun** A4 attempts `c`–`h`, HPO-REF, theory diagnostics or the
   values-free counts. No test/evaluation value was read.

**Decided alone:** treated both cards as blocked at their named external
dependencies; performed only read-only diagnostics (runner command audit and a
second-host `tr` reproduction) rather than patching the runner or submitting an
attempt that would STOP again; wrote only this close, its captures and
checksums. No job, lease, pin, model or host state was changed.

**Worktree hygiene.** The assigned worker worktree is a preserved Dec-9
checkout (staged additions absent from the working tree, many untracked
entries); it was not modified, cleaned or reset. This close and its captures
were assembled in the isolated worktree
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver216`.
