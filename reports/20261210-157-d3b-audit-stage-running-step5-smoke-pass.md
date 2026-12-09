# Compute 20261210-157 — D.3b audit stage PASS; audit attempt b running; Step5 smoke PASS

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority: stage the accepted admission
and run the terminal audit) and `compute/20261209-01` (Step5 blinded dev test; smoke
only, then hold). The historical takeover card `compute/20261126-00` has no pending
action: kit c1 closed at `166db0eb` and expansion G.1b sealed at `cbc86fc5`, so
`compute/20261126-04` and the G.1b launch card are not current.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; queue
`origin/coord/coordinator` `a676d354bb0f7d1029f69792a33a33734f90f1f5`; report parent
`origin/coord/compute` `40b32969b2e4fa443ed129eb0fbccb4f988aa142` (report 156).

**Deliverable branch.** `compute-20261210-d3b-audit-stage` @
`72433b919270e8c20fd814d1a90e3975c2a2fb48`, branched from `origin/main` `b6a7e461`
and pushed to `origin/compute-20261210-d3b-audit-stage`. It carries the stage/audit
record and captures under `docs/r1/reports/d3b_audit_stage_20261210/`. No signed
file, production byte, wrapper, launch, chunk record or outcome changed.

## Result (five lines)

- **D.3b stage PASS.** The 14 sealed chunk trees were copied to
  `CAMPAIGNS/<ARM>__<node>__r0` on Ada; every original `SHA256SUMS` verifies with
  `sha256sum --check --strict` and every seal equals its admission row. The stage at
  detached `eb85fff4` exited 0 and sealed **3,453 files**, stage seal
  `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d`.
- **Transfer PASS.** The projection was streamed Ada → Mac → deepthought (no direct
  host route) and rehashes **3,453/3,453** on the audit host with the same seal.
- **Terminal audit attempt a STOP before any campaign.** The plain SSH environment
  left the system `python3` on `PATH`; the signed worker-runtime gate stopped at
  `worker interpreter, versions, or package list mismatch`. It is sealed
  (`STOP.json`; no `PREFLIGHT.json`, no campaign, held 0). This was an operator PATH
  error, not a measurement.
- **Terminal audit attempt b RUNNING.** With the audit venv prepended to `PATH` (the
  accepted D.3a environment), `PREFLIGHT.json` was written with the admission digest,
  staging seal, 16 workers and the pinned harness. Job ID: tmux
  `d3b-terminal-audit-20261210b`, pane pid **3771644**, deepthought; output
  `/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b`.
- **Step5 paid smoke PASS, then HOLD.** Clean checkout `7d77b4de`, relay config
  `c52a8902…`, key mode 600 and loaded without display: `served_model=step-5`,
  305 prompt / 74 completion / 379 total tokens, cost **CNY 0.003615**, status
  `PASS`. No `infer`, `freeze` or `score` request was made.

## D.3b stage and transfer

| Item | Value |
|---|---|
| CAMPAIGNS | `/data1/zli538/paperb_d3b_audit_20261210/campaigns`; 14/14 sealed copies, 0 symlinks, 205 MiB |
| Admission | `/data1/zli538/paperb_d3b_audit_20261210/admission/ADMISSION.json`, sha256 `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Stage checkout | Ada `/data1/zli538/paperb_d3b_audit_20261210/code-eb85fff4`, HEAD `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`, clean, `origin/main` `b6a7e461` |
| Stage interpreter | `/data1/zli538/paperb_p4_20261127/venv/bin/python` (3.12.10; numpy 2.4.4, scipy 1.17.1, pydantic 2.13.4, pandas 3.0.3, sklearn 1.8.0), no `PYTHONPATH` |
| Stage output | `/data1/zli538/paperb_d3b_audit_20261210/staged-d3b-audit-20261210-a`, 3,453 files |
| Stage seal | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| `STAGED.json` | sha256 `748d4965b54cbdec00a4686d114101df339cff2914a9c47ace00fc7a5202da6d` |
| Stage log | sha256 `1f90bd22958a39351854755d781439329e9465d6e5554611d6789d1d4629be14` |
| Transfer | deepthought `/work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a`; seal unchanged; 3,453/3,453 PASS |

Stage command (Ada, detached `eb85fff4`):

```bash
unset PYTHONPATH
export AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness
export PYTHONDONTWRITEBYTECODE=1
/data1/zli538/paperb_p4_20261127/venv/bin/python -B -m r1.c3.d3.d3b_audit stage \
  --campaigns /data1/zli538/paperb_d3b_audit_20261210/campaigns \
  --admission /data1/zli538/paperb_d3b_audit_20261210/admission/ADMISSION.json \
  --admission-sha256 7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30 \
  --out /data1/zli538/paperb_d3b_audit_20261210/staged-d3b-audit-20261210-a
```

The D.3a `PYTHONPATH` shim is rejected by the current provenance check as an
untrusted import path, so the P.4 venv supplies numpy/scipy/pydantic inside its own
prefix (m6). No code or input was edited.

## Terminal audit

**Attempt a (sealed STOP at the runtime gate).**

| Item | Value |
|---|---|
| Out root | `/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-a` |
| `STOP.json` | sha256 `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1` |
| Seal | sha256 `aa46977ecec8a9be7102b1706e082f38daca509e1d3d757328783343c1716e24` |
| Contents | `STOP.json` and `SHA256SUMS` only; no `PREFLIGHT.json`, `parts/` or `scratch/` |

The runbook command was used without prepending
`/ceph/dwong/r1_prepare_20261025/venv/bin` to `PATH`; `_runtime` probes the pinned
worker's `python3`, found the system interpreter, and refused before any campaign.

**Attempt b (running).**

| Item | Value |
|---|---|
| tmux / pid | `d3b-terminal-audit-20261210b` / pane `%0`, pid **3771644** |
| Host | deepthought, `dwong`, 40 CPUs, 16 audit workers |
| Code | `/work/dwong/d3b_audit_20261209b/code` detached at `eb85fff4`, clean; `origin/main` `b6a7e461` |
| Harness | `/work/dwong/d3-audit-harness-20261128` at `9bb41680`, clean |
| Python / PATH | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15); venv `bin` first on `PATH` |
| Staged | `/work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a` (seal `2d86db53…`) |
| Out / scratch | `.../out-d3b-terminal-audit-20261210-b` / `.../scratch-d3b-terminal-audit-20261210-b` |
| `PREFLIGHT.json` | sha256 `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca`; staged charged 5,012, staged failures 673, staging seal `2d86db53…`, 16 workers |
| Log | `/work/dwong/d3b_audit_20261210/logs/audit-20261210b.log` |

Latest cotenancy sample at 21:44Z: 16 ours, load 17.46 on 40 CPUs,
`free_for_others` 38.54, `ok=true`; no STOP or CAPACITY record. The audit seal is not
yet produced. **Do not resubmit or duplicate attempt b.** No terminal outcome, label
or test value is included in this report.

## Step5 blinded dev test

| Item | Value |
|---|---|
| Checkout | `/ceph/dwong/qwen4_20261206/code-step5-air-outer-20261209-v2` @ `7d77b4de`, clean |
| Config | `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`, sha256 `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d` |
| Roster | `/ceph/dwong/qwen4_20261206/roster-decision-20261207` |
| Key | mode 600, owner `dwong`; loaded into the run-shell environment only; never displayed, logged or copied |
| Output dir | `/work/dwong/step5_20261209` (fresh; `/work` 735 GiB free) |
| `audit` | sha256 `e2552afec96ccaf8ee7329d0a3a6a338652ac8a25d5b791d7a130a3d4cfdab46` |
| `estimate` | sha256 `d626d931d4b427888be40b63bdf0e4735f5aad3832e468fc4ceb0ad3522db55b`; worst case CNY 13.772752, 364 requests, recommended cap CNY 16.53 |
| `smoke` | sha256 `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |
| Smoke receipt | `PASS`, served model `step-5`, usage 305/74/379, cost **CNY 0.003615**, `usage_complete=true` |
| Paid requests | one smoke request; **0 infer** |
| Log | sha256 `5eec4f0cb0d60e42ab21c8ca09b618a4a407dd7365faf0155a060ee4dfaeb86c` |

`infer` stays on HOLD for the author's relay-billing comparison and the coordinator's
confirmation.

## Tests and checks

- CAMPAIGNS: 14/14 `sha256sum --check --strict` PASS; each source seal equals its
  admission `seal_sha256`; 0 symlinks.
- Stage: exit 0; output seal verifies 3,453/3,453; `STAGED.json` and `admission.json`
  hashes above.
- Transfer: deepthought rehash 3,453/3,453 PASS; seal unchanged.
- Ada m6 authority gate: PASS before `stage`; audit attempt b re-ran the authority and
  wrote `PREFLIGHT.json`.
- Audit attempt a: sealed STOP before `PREFLIGHT`; attempt b: 16 workers, no
  STOP/CAPACITY at report time.
- Step5: `audit`, `estimate`, one paid `smoke`; no `infer`/`freeze`/`score`.
- No code changed; records-only captures, so no repository code suite is implicated.

## Review verdict

**Pending.** The audit seal needs the independent audit-seal review before C6 steps
10–14 (`FINAL_OUT`, `m3`, `finish`, `m4`, `m5`). The Step5 smoke is within the already
accepted protocol; no further paid call is authorized.

## Required hashes

| Binding | SHA-256 |
|---|---|
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Audit code commit | `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` |
| Admission | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Stage seal | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| `STAGED.json` | `748d4965b54cbdec00a4686d114101df339cff2914a9c47ace00fc7a5202da6d` |
| Audit attempt-a `STOP.json` | `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1` |
| Audit attempt-b `PREFLIGHT.json` | `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca` |
| Step5 relay config | `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d` |
| Step5 smoke receipt | `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |

## What happens next

1. Wait for `d3b-terminal-audit-20261210b`; verify its `SHA256SUMS` and
   `COMPLETE.json` (252 campaigns, 2 groups); report the audit seal for independent
   review. Do not start `finish` before that review.
2. After acceptance: `m2 FINAL_OUT`, `m3`, `finish`, `m4` seed table only after
   `finish` seals, `m5` handoff.
3. Step5: HOLD until the author's billing comparison and the coordinator's `infer`
   confirmation.

## Idle, running elsewhere and blocked

- **Running here:** the terminal audit `d3b-terminal-audit-20261210b` on deepthought
  (pid 3771644; out root `...-b`). It owns the 16-worker CPU lane.
- **Journal / remote IDs:** `d3b-audit-stage-20261210a` (Ada, exited 0),
  `d3b-terminal-audit-20261210a` (deepthought, sealed STOP), and
  `d3b-terminal-audit-20261210b` (deepthought, running; remote_id in the journal).
  Step5 smoke `step5-audit-estimate-smoke-20261210a` exited 0.
- **Running elsewhere:** no Paper B HTCondor job; no other worker job of ours.
- **Idle:** Ada card lane (only other users' processes), TASL-2, TASL-7.
- **Blocked:** the audit seal review (coordinator); Step5 `infer` (author billing
  check); no other ready compute card.
- **Next round should check:** (a) the audit's `COMPLETE.json`/`SHA256SUMS` and seal
  digest; (b) that no duplicate audit is submitted; (c) Step5 key/billing hold.

## Capture

`reports/20261210-157-capture.txt`; the full captures and `SHA256SUMS` are on
`compute-20261210-d3b-audit-stage` @ `72433b919270e8c20fd814d1a90e3975c2a2fb48`.
