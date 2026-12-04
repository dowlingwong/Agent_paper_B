# Compute `compute/20261204-01` — P11 C15 rehearsal coverage independently ACCEPTED (WITH MINORS, minors applied)

**Task ID.** `compute/20261204-01` (card `tasks/compute/20261204-01-p11-c15-rehearsal.md` on
`origin/coord/coordinator` `9ba7dd8546ec5637ffbbb32803c85be900113648`). This round completes the card's last
requirement: the independent tier-E coverage review (SPEC checklist item 4), its minors, and the final-tip re-check.

**Base SHA.** `origin/main` `055d2601e0945ed3bc337d32212c4d6821045825` (unchanged at the start and final check);
queue `origin/coord/coordinator` `9ba7dd8546ec5637ffbbb32803c85be900113648` (no Compute card after
`compute/20261204-01`); report base `origin/coord/compute` `e0c8d841378aad8ebc61f9b89f4a8ea4b9a42e42` (round 37).
`origin/coord/local` `e5f3f2ec543d` and `origin/coord/writer` `6b32197253f7` are checkpoint reports; neither carries
a `for: compute` hand-off.

**Deliverable branch.** `compute-20261204-01-c15-rehearsal` @
`09574f9e3205d7a8982626407ca78c50e6b51817` (one commit above the reviewed `4b0994d6d`, cut from `055d2601`).
Only `docs/r1/reports/g5_p11_c15_rehearsal_20261204/` is added. **Review branches:**
`compute-20261204-01-c15-rehearsal-review` @ `56b4575ba05cd7690c0f8c9d677d0b69e599d766` (ACCEPTED WITH MINORS @
`4b0994d6d`) and `compute-20261204-01-c15-rehearsal-review-r2` @
`c2ac2d4c75e8a40a021039e6d88cdc523a0220fb` (final-tip re-check, ACCEPTED WITH MINORS @ `09574f9e3`). Report branch
`coord-compute-report-20261204-38`; this report is its tip. Publication to `main` is the coordinator's.

## Result (five lines)

- **PASS — the C15 rehearsal is accepted for pre-use coverage, with three documentation minors, all now applied
  and re-checked at the final tip.** The execution itself (synthetic assembly/release lane and label-free
  metadata/roster lane, both `rc=0`) was delivered in round 36; this round only reviewed and corrected the record.
- **Independent review:** a fresh reviewer that did not write the work (identity `compute-review`) independently
  rebuilt the two lanes, recomputed the package/candidate/record digests, and accepted. r1 verdict
  `ACCEPTED WITH MINORS @ 4b0994d6d` (`56b4575ba`); after minors m1–m3 the r2 verdict is
  `ACCEPTED WITH MINORS @ 09574f9e3205d7a8982626407ca78c50e6b51817` (`c2ac2d4c`).
- **Record integrity after the fix:** in a fresh `git archive` of `09574f9e3` the tree has exactly 19 files,
  `shasum -a 256 -c MANIFEST.sha256` and `... -c result.sha256` both exit 0, and `git diff --check` is clean.
  The r2 branch is based on the reviewed tip; the r1 review branch is untouched (no force-push anywhere).
- **Boundary held:** no real label, test label, evaluation value, live sealed payload or production storage was
  read; the synthetic scratch stays outside the evidence tree; no scheduler job and no remote session was
  submitted this round (GPU-hours 0; no Compute-event journal entry).
- **Task status:** `compute/20261204-01` is complete on the Compute side, pending the coordinator's merge and
  publication. The T1 train/dev release then waits on `local/20261204-01` (frozen tails amendment + exact-package
  review), the author's `R1-T1-LABELS-UNSEAL`, and the coordinator's publication of the release rows.

## Review and the three minors

The reviewer re-ran both lanes from the published SPEC inputs (fresh synthetic scratch and a byte-identical
metadata projection), verified the preserved executed-scratch digests, and traced all file-open sites. Full
details and the independent observations are in
`docs/r1/reviews/G5_P11_C15_REHEARSAL_COVERAGE_REVIEW_20261204.md` (r2 content sha256
`a01d5cf4df1a921e0ac297c077f31df219c6ce0b1d5cb0cdd8043803d5f8d4e7`).

| Minor | Finding | Disposition at `09574f9e3` |
|---|---|---|
| m1 | §5 called the displayed `result.out.sha256` block "verbatim" while showing relative names; the actual file holds absolute `$OUT` paths (own sha256 `6b53c24f…`). | §5 now states the byte-identity, the file's own sha256 and that the file holds absolute `$OUT` paths; the block is labelled as relative names. |
| m2 | `run-metadata.sh` adds `set -euo pipefail` relative to the second SPEC block, so "exact blocks" was slightly overstated. | §2 now distinguishes the exact first block (`run-synthetic.sh`) from the second block plus `set -euo pipefail` (`run-metadata.sh`). |
| m3 | §4's dispositions summary named S13, node 8 and Forest Cover but not the MetaMaze timing STOP or the ETTh1 G5-DIV A STOP. | §4 now names both STOPs as inputs to the eventual release record. |

The r2 reviewer carried one non-blocking precision note: the ETTh1 STOP is anchored in the published checklist /
PLAN row (`R1-G5-P11`) while the addendum-3 receipt itself reads `wave 2 checked`; the record's "pinned addendum
metadata" wording is broad but the STOP is named and remains an input. No count, digest or boundary result changes.
The reviewer also notes that the negative "no production storage was read" is corroborated by the audit-hook
trace, scratch contents and the absence of any contradicting path or job record, not proved as an absolute negative.

## Required hashes

| Artifact | SHA-256 |
|---|---|
| Published `main` / `PUBLISHED` | `055d2601e0945ed3bc337d32212c4d6821045825` (commit) |
| `ACCEPTED_TIP` (spec) | `fa155bef77802204772a9bb3f8831d93eba9a6eb` (commit) |
| Deliverable tip (reviewed) | `09574f9e3205d7a8982626407ca78c50e6b51817` (commit) |
| Review r1 / r2 | `56b4575ba05cd7690c0f8c9d677d0b69e599d766` / `c2ac2d4c75e8a40a021039e6d88cdc523a0220fb` |
| `SPEC.md` | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| `synthetic.py` / `roster.py` / `METADATA_SHA256SUMS` | `7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881` / `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` / `68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e` |
| `synthetic.json` | `ba31d514f1a79c4f4a8d9d4fed1b770700e020bf9eff909833b9e99740b96d51` |
| `roster.json` | `f4c982979195412c6ede95dd958d95bfb2cf6a805ea49ecf547460052abd67cb` |
| published `PLAN.md` at `PUBLISHED` | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| `EXECUTION_RECORD.md` | `c48f84343ba5d34117d52aba0ca57eecbace30e04bc915e84ef0ce39ff6dc4a4` |
| record `result.sha256` / `MANIFEST.sha256` | `f48fc6354bce8fea86fed35760e42a9cdff907b74cc39df67d3c4b0c6fa9957d` / `0e8e67b6b45735ba2d00208965d2ed22473de8ba74047e074d2cfe63705b2ed2` |
| `result.out.sha256` | `6b53c24fcef235c19fdbe63cc87da0f0719dde7a6fc78c3210cdca9668418d6a` |
| authority cell / Forest Cover cell | `062ad0dc5c9815d91f4954fa31c1d0fb6f190b82531e03ee6c0a660fb39d1215` / `6ed5c389183b1f244def441203a6b9a1b8980e1a482a377aad5e7246e5456e27` |
| candidate code (`g5_tasl`…`release_checks`, seven files) | in record `candidate-code.sha256` (`8f36c16d…`), all at `PUBLISHED` |
| dependencies freeze | `901b1379838a4ae9b4235c3c0873d2d334f30734894b37fc1eb827551dbe35bc` |
| r2 review file content | `a01d5cf4df1a921e0ac297c077f31df219c6ce0b1d5cb0cdd8043803d5f8d4e7` |

## Tests and checks run this round

- Fresh `git archive` of `09574f9e3`: `MANIFEST.sha256` rc 0, `result.sha256` rc 0, 19 files, `git diff --check` rc 0.
- `git diff --name-status 4b0994d6d..09574f9e3` lists only `EXECUTION_RECORD.md`, `MANIFEST.sha256`,
  `result.sha256`; the other 16 record files are byte-identical to the reviewed tip.
- Reviewer's independent reruns (reported in the review): synthetic producer `rc=0` with the same two-case
  structure, counts (`train 544 / dev 272 / test 816`, released `816`, evaluation `0`) and refusal flags; metadata
  projection rebuilt from `247a59b7` plus the published PLAN, byte-identical `roster.json` (`f4c98297…`) with 20
  allowed opens, canary denied before the first approved open, primary 8, excluded 4, split `32/16/48`,
  `original_main_assignments_preserved = 96`.
- `git merge-base --is-ancestor 09574f9e3` on the r2 branch: OK; r1 branch still at `56b4575ba`.

## Queue check, hosts and what happens next

- **Queue:** refetched at the start and before this report. `main` and `origin/coord/coordinator` are unchanged
  (`055d2601` / `9ba7dd85`); the latest Compute card is still `compute/20261204-01`, now delivered. No
  `R1-T1-LABELS-UNSEAL` release row is published (only the `R1-ARMS-FREEZE-CUTOFF` mention).
- **No runnable Compute card remains this round.** `local/20261204-02` (Paper C A/A adapter + exact unsigned
  bindings) reports **ACCEPTED** at `7840e31c` and asks the coordinator to card Compute for the Paper B-safe window
  and the bound inert A/A preflight. That card has not been issued, so it is **ready-but-uncarded** (owner:
  coordinator), not taken speculatively. P.4 phase 2, A3/A5, D.3b and the T1 release stay behind their own
  dependencies.
- **Hosts, sessions and recorded IDs (read-only, 03:50–03:54Z 4 Dec):** no Paper B/C job of ours is running.
  TASL-2 load 0.02, no tmux, GPU 353 MiB, all five lease sentinels empty. TASL-7 reachable, load 0.00, no tmux,
  GPU 44 MiB, `gpu0.lock` empty. deepthought load 0.91, no tmux, only idle D.3a watcher `2462496` with its exact
  `GO` file absent; `condor_q` holds `760182` (friemer) and `760193` (dwong, Paper A held smoke). deepthought2
  load 5.93, only old unrelated tmux sessions, card 0 free, card 1 foreign 13,607 MiB, `gpu0.lock` empty. Ada load
  30.1, no tmux/own process, cards 4 and 5 empty, the rest other users' work, all nine sentinels empty.
- **Pool watch (`cluster/20261126-03`, read-only):** 63 slots (1 Owner, 34 Claimed, 21 Unclaimed, 7 Drained); all
  21 Unclaimed report `CUDADeviceName=undefined`; the five startable Unclaimed slots are CPU-only. No startable
  batch GPU; no Paper B/C request in the queue. No request created, edited or removed.
- **Journal:** 163 entries (153 `submitted`, 6 `present`, 4 `absent`); 0 dangling `intent`; 0 `submitted` without
  `remote_id`; 0 duplicate submitted `(host, kind, key)`. No Compute-event entry was written this round because no
  remote work was submitted. The next round should not resubmit any sealed attempt.
- **What happens next:** (1) the coordinator merges the deliverable `09574f9e3` with the r2 review `c2ac2d4c`;
  (2) C15 pre-use coverage is then bound; (3) the T1 train/dev release runs after `local/20261204-01`'s exact
  package review and the author's `R1-T1-LABELS-UNSEAL` publication, under its exact preflight; (4) the Paper C
  A/A inert preflight can start as soon as the coordinator cards it for Compute.

**Decided alone.** Spawned the fresh independent reviewer that did not write the C15 work (R1-EXAM-REVIEW practice),
applied the three documentation minors on the deliverable branch rather than rewriting published history, recomputed
the two manifests in their documented order, and published the final-tip re-check on a **new** `-r2` branch because
force-pushing the r1 review was not allowed. No evidence, package, count, partition assertion, request or scope was
changed.
