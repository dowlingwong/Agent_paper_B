# Compute 20261210-193 — HPO-REF remedy B prepared and independently rechecked; audit-completion waits on the signed note

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF, remedy-B preparation (engineering only, no run).
**Base.** `origin/main` `0b303864d3f941c1a26f35468e72bdd882141466`.
**Queue.** `origin/coord/coordinator` `86d775da354bd6b4683265afec29f489938688e7`
("coord: A4 split re-review routed", 21:55 +0100).
**Report parent.** `origin/coord/compute` `2a9f76bf6eb6b6f6f031d8e1a312817a6eedbae3` (report 192).

**Deliverable branches.**
- `compute-20261210-hpo-remedy-b` @ `403bbe03f4e19354767ff46a499656e4ae5bc1d3`
  (pushed; code last changed at `f4fa34f6067676f1099491226236e626d378e9dd`; later
  commits are docs/evidence only).
- `review-20261210-hpo-remedy-b` @ `8c32c0bca65a0b91ead65d327a30750ac2dd52ae`
  (pushed; independent tier-E review at `88ba21272` plus the post-review delta
  recheck). Publication to `main` remains the coordinator's.

## Result (six lines)

- **Remedy B is prepared, reviewed and rechecked; nothing was run.** The deliverable
  adds a bounded probe-only retry and preserved probe cause, a read-only
  `check-completion`, an `complete-audits` mode for exactly the 36 unaudited
  `tabular_mlp` campaigns of `stage-20261210g`, 12 synthetic tests, a record, and the
  unsigned completion-note draft `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md`
  (sha256 `786ceb0b…`).
- **The sealed scene is unchanged and complete.** Live read-only check at
  `2026-12-10T21:03Z`: 252 campaigns, 216 completed audits, 36 missing audits (all
  `tabular_mlp`, s6201–s6218), sealed manifest `672ad65f…` over **29,937** entries,
  sealed `STOP.json` `4062d1c3…`; no `completion.json`, no `outcome_table.json`, no
  `stage.json`, no HPO tmux session and no HPO launcher/audit process.
- **The completion note is still an unsigned draft** (`approved: false`,
  `signed_by: <pending>`, `paper_commit: <pending>`); its `launcher_sha256`
  `c6610f2e…` equals `sha256sum r1/c3/d3/hpo_stage.py` at the tip. The author's
  remedy-B row is on `coord-20261210-c1-confirm-hpo-b` @ `383916005`, not yet on
  `main` at this report.
- **Tests:** focused suite at the tip `63 passed, 2 skipped, 1 known base-environment
  failure`; full `r1/tests` base vs tip `145 failed / 5,112 passed / 176 skipped /
  25 errors` vs `145 failed / 5,124 passed / 176 skipped / 25 errors` — the same 170
  failure/error IDs, **0 new**, the +12 passes being exactly the 12 new remedy-B tests.
- **Review verdict:** original tier-E review of `1d505a95` **ACCEPTED WITH MINORS**
  (M1–M3); the post-review delta to `403bbe03f` is **ACCEPTED WITH MINORS** (M1, M2,
  M3 closed; new M4 is an ordering-only difference between the two failure-list
  captures; N2–N4 remain optional nits). No blocking defect.
- **No resource was used and no submission was made:** 0 new worker-CPU-h, 0 GPU,
  0 manager calls, no HTCondor job, no tmux job. The sealed attempt-2 campaign charge
  `3.145106` worker-CPU-h and its 216 audits remain exactly as reported in compute 192.

## What the branch prepares

| File | Change |
|---|---|
| `r1/c3/audit.py` | `worker_runtime` retries **only** a transient probe launch/decode failure, at most 3 attempts 30 s apart; interpreter/package identity mismatches are never retried. A final failure names exception class, message, elapsed time, command, 30 s timeout and configured retries, and keeps `__cause__`. |
| `r1/c3/d3/hpo_stage.py` | `_subprocess_audit` writes `probe_failure.json` (rc, elapsed, command, stdout/stderr tails) for a non-zero audit subprocess. New read-only `check-completion` and new `complete-audits`. Completion requires `--note`, verifies the sealed plan/preflight/STOP/manifest and the exact 216/36 split before and after, preserves the one empty failed audit directory under `preserved-empty-audit-dirs/`, uses fresh completion cache/scratch/cotenancy, refuses changed/missing/completed bytes and prior completion output, and writes `completion.json`, `stage.json` and `SHA256SUMS.completion`. |
| `r1/tests/test_d3_hpo_completion.py` | 12 synthetic tests: bounded retry, no-retry identity/non-zero-interpreter, preserved cause, 216/36 scene, changed/missing/extra-file refusal, no-note refusal, 36-audit completion preserving the sealed manifest, replaced-manifest mid-run refusal. |
| `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md` | Unsigned remedy-B completion note draft for the coordinator to publish as `hpo_ref_20261210c.md` after review and signature. |
| `docs/r1/reports/hpo_ref_remedy_b_20261210/` | Record plus captures: sealed-scene check, probe latency (10/10, 0.135–0.152 s), probe metadata, and the full-suite base-vs-tip comparison. |

The campaign unit, method unit, audit unit, analysis unit, pre-declaration, seeds,
grid, caps, worker and audit pins, CPU block and host are unchanged. The completion
uses the frozen §7.2 audit interpreter and the sealed campaign paths; it runs no
campaign and makes no manager call.

## Scene check (read-only, no value read)

| Item | Observation |
|---|---|
| Stage | `/work/dwong/hpo_ref_stage_20261210/stage-20261210g` |
| Campaigns | 252/252 sealed; `run/campaigns.json` `277036900b…` |
| Audits | 216 completed (six nodes 36/36); 36 missing, all `tabular_mlp` s6201–s6218 |
| Empty audit dirs | exactly `HPO-REF__RS__tabular_mlp__s6201__r0` |
| Sealed manifest | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012`, 29,937 entries (verifies) |
| Sealed STOP | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Plan / preflight | canonical `7d831adc…` (file `f78d6ffb…`) / `f3bc87c1…` |
| Completion output | none (`completion.json`, `outcome_table.json`, `stage.json` absent) |
| Live processes | no `hpo_stage`/`hpo_audit` process, no `hpo` tmux session |

The only process string matched by the capture's `pgrep` is the capture's own SSH
shell; it is not an HPO process. The 216 completed audits and all sealed bytes were
left untouched; the capture read counts and hashes only.

## Review

1. **Original tier-E review** — `review-20261210-hpo-remedy-b` @ `88ba21272`,
   file `docs/r1/reviews/HPO_REF_REMEDY_B_REVIEW_20261210.md`, of tip `1d505a95`:
   **ACCEPTED WITH MINORS**. M1 = suite capture one test short; M2 = `--note` help
   text wrong; M3 = note overstated when `COMPLETION-STOP.json` is written; nits
   N1–N4. It traced the retry split, the pre/post-lease scene checks, the
   216/36 split, the note binding and the no-manager-call property.
2. **Post-review delta recheck** — `review-20261210-hpo-remedy-b` @ `8c32c0bca`,
   file `docs/r1/reviews/HPO_REF_REMEDY_B_RECHECK_20261210.md`, of tip `403bbe03f`:
   **ACCEPTED WITH MINORS**. M2 and M3 are closed; M1 is closed in substance (suite
   re-run at the final code tip `f4fa34f6`, +12 passes, 0 new failure IDs). New
   **M4 (minor, disclosed)**: `suite-failures-base.txt` is in pytest order while
   `suite-failures-tip.txt` is `LC_ALL=C`-sorted, so the two files are not
   byte-identical although their 170-line sets are identical and the
   zero-new-failure conclusion is unaffected; `SHA256SUMS` records the two hashes.
   **N5 (nit):** the note's "pre-lease" label is slightly loose for checks that run
   after the lease but before the completion `try`. Prior N1 is addressed; N2–N4
   remain optional nits and no functional defect was found.

## Required hashes

| Item | SHA-256 / ID |
|---|---|
| Deliverable tip | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` |
| Code commit (r1 last changed) | `f4fa34f6067676f1099491226236e626d378e9dd` |
| Review branch tip | `8c32c0bca65a0b91ead65d327a30750ac2dd52ae` |
| Original review | `2e7e51a1b965b834915d0c96ebe81b8629b7fe38c187bdef6e6d388fc18b4d9e` |
| `r1/c3/d3/hpo_stage.py` (note's `launcher_sha256`) | `c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4` |
| `r1/c3/audit.py` (probe metadata's `audit_py_sha256`) | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| Completion-note draft | `786ceb0b61b49c6e551682fdcc8e712f8636f40fecccfc00a001709b90c3e055` |
| Remedy-B record | `2610fd24f2803642dc6c9e05458e05e1ff416b8547c03e95fd3df5986365e04e` |
| `captures/SHA256SUMS` | `446a84b74c5e06f571a1a52afeac8dcc8dbfb694d67c787a0d2686181091a322` |
| `captures/suite-comparison.txt` | `fc6e6b00326561ec282039763d8031420714843b7bad053285e4bc9b46673c15` |
| `captures/suite-failures-base.txt` / `-tip.txt` | `d3ff51fd…` / `2ed8f919…` |
| `captures/check-completion-20261210.json` | `981f27d26f8723d733703783dbe7522d290860d59e0a23a6a4e87729d0d67822` |
| Sealed stage manifest / STOP | `672ad65f…` / `4062d1c3…` |
| `r1/tests/test_d3_hpo_completion.py` | `3fda3ddf4f641e796fa46704a2f956dcabad6ba813147ba2bb1372920c39914b` |
| Capture / report manifest | in `reports/SHA256SUMS-193` |

## Accounting

- No campaign, audit, GPU, LLM call, HTCondor job or new lease in this preparation.
- The sealed attempt-2 campaign phase remains charged `3.145106` worker-CPU-h
  (5,040/5,040 worker successes) and its 216 completed audits; attempt-1 remains
  charged `3.218482943` worker-CPU-h and is never audited, read for outcome or
  tabled (R1-HPO-REF-STAGE-B).
- Expected completion cost after signature: about **1.5 CPU-h** for the 36 audits,
  no new campaign worker runs.
- Probe latency on the pinned `/ceph` interpreter: 10/10 successes, min 0.135 s,
  median 0.141 s, max 0.152 s. Moving the interpreter off `/ceph` would change a
  signed pin and is not proposed; the bounded retry is the narrower remedy.

## What happens next (coordinator / author)

1. **Merge the reviewed remedy-B branch** (and the review branch) to `main` when the
   coordinator's suite check is green. It is docs plus the two production files and
   tests; no evidence file is written.
2. **Publish the signed completion note.** Copy the draft to the new path
   `docs/r1/authorizations/hpo_ref_20261210c.md`, set `approved: true` and
   `signed_by: author`, fill `paper_commit` with the exact clean merged code commit,
   keep `launcher_sha256 c6610f2e…` (re-hash after any edit), and record the
   `R1-HPO-REF-STAGE-REMEDY-B` stage row. Do not change the sealed plan/preflight/
   STOP/manifest hashes.
3. **Compute runs `complete-audits` once** from that clean checkout with
   `--note …/hpo_ref_20261210c.md --jobs 8`, CPUs 0–23, a fresh completion
   cache/scratch/cotenancy. It audits exactly the 36 `tabular_mlp` campaigns, keeps
   and re-verifies the 252 campaigns and 216 audits, and writes
   `completion.json` / `stage.json` / `SHA256SUMS.completion`. Any STOP → report,
   no retry without a new author row.
4. **Then the single frozen `d3_analysis analyse --hpo-ref`** (analysis script
   `e10118d3…`) after the table seals; D.3a and D.3b families must reproduce exactly,
   and reference rows are differences only (no p-value, no verdict).

## Queue state at the end of the round

| Item | State |
|---|---|
| `compute/20261210-01` HPO-REF | **prepared and reviewed; completion waits on the signed note** |
| `compute/20261210-02` D.3c smoke | **BLOCKED** at its six prerequisites (report 166); no change |
| `compute/20261126-00` inherited list | **no pending action** — kit c1 closed at `166db0eb`; `compute/20261126-04` applied historically; expansion note published and G.1b sealed at `cbc86fc5`; no G.1b launch card |
| A4 item 9 (Ada preflight) | **waits** on the coordinator's admission after Local's accepted runner; GPUs 5–7 were idle at the last read |
| C1 full analysis | **waits** on the T0 test/evaluation release; CONFIRM row signed |
| Gemma attempt 3 | **deferred** behind HPO-REF and the D.3c smoke; no card names it |
| `cluster/20261126-03` pool watch | recurring read; no Paper B batch job |

No runnable Compute card remains this round after the remedy-B delivery. If the
coordinator publishes the signed note and launch card in the next queue, the next
Compute action is step 3 above (`complete-audits`), not a new campaign run.

## Journal and submission state

No remote submission was made, so no intent or `submitted` event was recorded. The
journal's last event remains `c1-chain-check-20261210f` at
`2026-12-10T14:29:46Z` (345 intents, round
`f38c9ac51a8346d399f846958589fb84`). The live reconciliation above found no launcher,
no audit child and no tmux session for HPO-REF; there is no duplicate to stop.

## Worktree inspection

The assigned worktree remains parked on `compute-20261209-round155` (`b787b04b9`)
with earlier-round staged changes and untracked scratch; it holds no un-pushed
deliverable, and nothing there was staged, deleted, moved or committed this round.
The deliverable was completed in `.wt-hpo-remedy-b` / `.wt-hpo-remedy-b-review`,
and this report was built in the clean `.wt-r193` worktree from
`origin/coord/compute` `2a9f76bf6`.

## Decided alone

Prepared remedy B before the author's A/B/C decision because the coordinator card
explicitly said "prepare remedy B, no run until the author's row"; kept the pinned
`/ceph` interpreter rather than move a signed pin; preserved the one empty failed
audit directory; used fresh completion cache/scratch/cotenancy so the sealed
attempt-2 manifest stays byte-identical; requested a fresh tier-E delta recheck after
applying the review minors; made no remote submission.
