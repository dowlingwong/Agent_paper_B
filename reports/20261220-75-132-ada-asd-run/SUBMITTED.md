# compute/20261219-75 add. 132 step 5 · Ada CPU-only A/S/δ run · SUBMITTED (detached)

The one Ada CPU-only measurement run of add. 129 item 1 / add. 130 order step 3, on the final code.

| Field | Value |
|---|---|
| Host | ada_server |
| Kind / key | tmux `pbc-20261220-75-r178-ladder-01e23e4cc` (job dir of the same name under the b4f scratch area) |
| Remote ID | **tmux:pbc-20261220-75-r178-ladder-01e23e4cc 2944624** |
| Submitted | 2026-12-20T17:42:40Z (epoch 1797788560); intent recorded before, `submitted` after; spacing guard ok (last contact 12,483 s earlier), contact stamped |
| Code | `01e23e4ccfa5002f765b8bd9b762d991933b9725` (r1/ and tools/ by `git archive`; 898 files, each verified against git objects before sending) |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce` (depth-1 git, reset in the job dir) |
| Payload | SHA-256 `e16a0aba067390fc26e205452f564f4c52b1dba38149810b38f3dee1605e013c` (9,572,873 bytes); `launch.sh` `69fb2d1c0b77accf5595132dc305149ad99d2083fb8e2ec1e4d2a0a4fb88d471`; `cpu.sh` `6736af8a…1089`; `stage_caches.py` `55406e5f…643c` |
| Link | round link and fresh health link equal (`issues: []`) |

**Scope:** no GPU (`CUDA_VISIBLE_DEVICES` empty), no lease, no card, no lane, loopback only, no network fetch; scratch job
dir only; the real b4f roots (lanes, leases, lane-markers, proofs) are listed read-only before and after and compared.
Charges nothing to any GPU ledger.

**Measures** (`tools/b4f_ladder_measure.py`): staging (code + harness), OpenML cache staging from files already on Ada,
**S** (fsynced settlement write set ×100; real controller over real unit processes ×5), **δ** (real
`Controller.supervise` against a stalled loopback endpoint ×10 with KILL escalation, and a TERM-ignoring child ×5,
group-empty confirmation), **A** (production audit path per staged task, 5 × 10 fits, fresh cache per repetition),
then the summary with `bounds_from_measurement` and the ×1.00 / ×1.25 ladder table (search margins 405.348 s and
676.185 s before startup).

**Next:** read the result in the next turn (one contact, ≥ 5 min spacing), then report A, S, δ and the startup fit
to Science. Add. 133/134 (clock map, CPU only) follows. One uncommitted test-only change (r3 matched fields, add. 129
item 7) stays in the private clone, not discarded.
