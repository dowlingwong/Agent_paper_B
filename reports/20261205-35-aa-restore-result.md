# Compute `compute/20261205-02` — Paper C A/A restore: completed run, verified seal, independent review ACCEPTED

**Task.** `compute/20261205-02` under `R1-PAPERC-AA-RESTORE-LAUNCH` (Paper B first).
**Result.** **PASS — 12/12 references and 12/12 continuations**, driver `rc=0`, final seal verified,
independent review **ACCEPTED** at the result tip. No `STOP`, `DEFER` or `FIDELITY_STOP`.

| Item | Value |
|---|---|
| Launch branch / tip | `compute-20261205-02-paperc-aa-launch` @ `5417ef2bcd857b83250b0222ef1e02a9dfadbe8c` |
| Result branch / tip | `compute-20261205-02-paperc-aa-result` @ `269ef1be995c2f6df94cda4ff2cdfcb834c31836` |
| Review branch / tip | `review-20261205-02-paperc-aa-result` @ `c08c975b1f2b495725962d10c1348decff400ee7` |
| Review file | `docs/r1/reviews/PAPERC_AA_RESTORE_RESULT_REVIEW_20261205.md` sha256 `460285cfafc0d6c867fbe4bd394da779bbdad17b307990e35f52f2ed418fc839` |
| Review verdict | `ACCEPTED @ 269ef1be9…` (fresh independent reviewer; first pass `NOT ACCEPTED @ 446ccc709`, B1/B2 fixed and closed) |
| Attempt | `20261204T0000Z-aa01` |
| Host / job key | `deepthought2` / tmux `aa-restore-20261204T0000Z-aa01-c`; runner pid `3515121`, server `3512901`, watcher `3514264` |
| GPU | L40S `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa` (card 0, 46,068 MiB), exclusive `gpu0.lock` |
| Output / sealed root | `/ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01` / `/ceph/srv/dwong/paperb/paperc_digits_e2_aa/20261204T0000Z-aa01` |
| Elapsed / GPU-hours | 1 h 04 m 24 s = **≈1.073 GPU-h** on one L40S; the note binds call/CPU ceilings, not a GPU-hour figure |
| Charges | 350 manager calls / 362 CPU executions against ceilings 1,920 / 492 |

## Required hashes

| Object | sha256 |
|---|---|
| Signed note | `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| Spec (also captured `spec.json`) | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| Final seal `SEAL_RECEIPT.json` (3,266 files) | `a39abd4448267735ffa1afbaea3c78ab76da516ca705ec93cbf140698b827081` |
| Roster seal `sealed_reference/SEAL_RECEIPT.json` (1,593 files) | `91366dc7724c48881c90d07901da74a16f43ee7900a597a1f80a665a96e3d84d` (= `selection.reference_seal_sha256`) |
| `stage_summary.json` | `532337db3a151d956e7f84ff7d61743bb1cc855661c0e166eeb351cfc26d0f4d` |
| `selection.json` | `4146c88062ba0cb839dfa624085a80aeaa43cf05a46b5f69c95faa6ee29ff560` |
| `reference/charges.jsonl` (492 lines) | `104537a67188e851a846f2dee1e9395fef5ceba4dd506e32e4e697bf08b90efa` |
| `continuation/charges.jsonl` (220 lines) | `b7610bceba085d4f380912ae6491b3e2f28c6752b1a9a8035b62f09f46c8b67c` |
| Final `driver.log` | `8ba16c110298fd54c6368ee8f63f5baae56bc1b2d72ed29b675cc95bbd31b88d` |
| `admission.json` | `1ca30906cf8b35a98077a9b87e04e9c6d113f0b8ba8d72408a9166c629788a0f` |

## Evidence and checks

- **Coverage.** `stage_summary.json` `"verdict": "PASS"`; all twelve roots `s54060`–`s54071` complete;
  all twelve `(root, trial)` continuations present; `PARITY_SUMMARY.json` 12/12 `PASS`, terminal reason
  `candidate_run_cap`.
- **Selection.** Twelve points `54060:6, 54061:15, 54062:7, 54063:15, 54064:13, 54065:5, 54066:17,
  54067:5, 54068:10, 54069:11, 54070:20, 54071:6`; each equals its parity record's `trial`. `s54070`
  has no nonzero continuation charge (selected at the run cap, zero-charge replay); the aggregate is
  unaffected.
- **Charges.** Reference 240 calls / 252 CPU (12 starts + 240 candidate runs, exactly the reference
  ceiling); continuation 110 calls / 110 CPU; aggregate **350 / 362**, headroom 1,570 / 130. The
  ledgers have 492 and 220 lines; `charge` is a running index, not a unit count.
- **Seal.** Final receipt hashes 3,266 files; roster receipt 1,593. Captured `spec.json` equals the
  signed spec; output-root metadata hashes equal the sealed copies (`captures/final/output_root_metadata.sha256`).
- **Captures.** `captures/CAPTURES_SHA256SUMS` verifies **57/57**; launch `SHA256SUMS.launch` verifies
  **25/25**. Both charge ledgers and the final `driver.log` are force-added (they are covered by
  `.gitignore`).
- **Cleanup.** `run_signed.rc` 0; `PORT_CLOSED`; card 0 back to 0 MiB; foreign process `847292`
  (13,598 MiB, card 1) untouched; all three canonical roots `PRESENT`; post-run check at 19:27:33Z found
  no runner/server/watcher and no `gpu0` lock held.
- **No code change**, so no `r1/tests` run belongs to this task; the checks above are the evidence tests.

## Review history

First independent review at `446ccc709` returned **NOT ACCEPTED**: B1 both `.gitignore`d charge
ledgers were absent from the tree (manifest 51/54), and B2 the final `driver.log` was absent. Both were
force-added; M1 (output-root hash agreement) and M2 (process/lock evidence) were captured; m1–m3 were
addressed in the record. The same reviewer re-checked the delta and returned **ACCEPTED at
`269ef1be9`**, with one residual non-blocking wording note in `LAUNCH_RECORD.md` (the launch snapshot
sentence predates the final-log capture).

## What happens next

- The coordinator owns the merge of the launch and result branches to `main`; the result feeds the
  Paper C A/A reference compilation with the signed inputs.
- No further `20261204T0000Z-aa01` attempt is needed or permitted; a new attempt needs a new author
  decision.
- No remote submission was made in this round, and no scheduler request is outstanding.

## Decided alone

Waited for the signed driver to exit instead of interrupting it; verified the seal, selection, parity,
charges and cleanup from the host read-only; force-added the ignored captures after review B1/B2;
recorded the post-run captures; did not rerun, resume, or extend the attempt. No campaign metric is
reported here; the captured driver log contains development-run worker lines, and none of their values
is quoted. The launch record's launch-time observations stand unchanged.
