# D.3b terminal-audit stage and launch — 10 December 2026

**Task.** `compute/20261208-01` (D.3b first priority: stage the accepted admission and
run the terminal audit) and `compute/20261209-01` (Step5 blinded dev test; smoke only,
then hold).

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; queue
`origin/coord/coordinator` `a676d354bb0f7d1029f69792a33a33734f90f1f5`.

**Authority.** Signed D.3b note
`docs/r1/authorizations/d3b_20261208.md` sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`; audit review
`docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` on published main; audit code
commit `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`; admission digest
`7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` (accepted after the
independent admission review and posted by the coordinator).

## Result

- **Stage PASS.** The 14 sealed production chunk trees were copied to
  `CAMPAIGNS/<ARM>__<node>__r0` on Ada, each original `SHA256SUMS` verified with
  `sha256sum --check --strict`, and every source seal equals its admission row. The
  stage projection was built at detached `eb85fff4` with the P.4 venv as
  `STAGE_PYTHON`; it exited 0 and sealed **3,453 files**, stage seal
  `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d`.
- **Transfer PASS.** The projection was streamed to deepthought through the Mac
  (Ada and deepthought have no direct SSH route), and its `SHA256SUMS` verifies
  **3,453/3,453** on the audit host; the seal digest is unchanged.
- **Audit attempt a STOP before any campaign.** With the plain SSH environment,
  `PATH` resolved `python3` to the system interpreter, so the signed worker-runtime
  gate stopped at `worker interpreter, versions, or package list mismatch`. The
  attempt is sealed (`STOP.json`, out root `...-a`): no `PREFLIGHT.json`, no campaign,
  no label or outcome value, held time 0. This was an operator PATH error, not a
  measurement result.
- **Audit attempt b RUNNING.** With `PATH=/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH`
  (the same environment the accepted D.3a audit used), the runtime gate passed and
  `PREFLIGHT.json` records the admission digest, the staging seal, 16 workers and the
  pinned harness. Job ID: tmux `d3b-terminal-audit-20261210b`, pane pid 3771644, on
  deepthought; output `.../out-d3b-terminal-audit-20261210-b`, scratch
  `.../scratch-d3b-terminal-audit-20261210-b`.
- **Step5 smoke PASS, then HOLD.** The reviewed checkout is clean at `7d77b4de`; the
  relay config is `c52a8902…`; `/home/dwong/STEP_API_KEY` is mode 600. The paid smoke
  returned `served_model=step-5`, `prompt_tokens=305`, `completion_tokens=74`,
  `total_tokens=379`, computed cost **CNY 0.003615**; no key, prompt or response text
  is recorded. No `infer` was run.

## Stage

| Item | Value |
|---|---|
| Campaign source | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-{03,04,05}/chunks` |
| CAMPAIGNS copies | 14/14 `sha256sum --check --strict` PASS; 0 symlinks; 205 MiB |
| Admission file (outside CAMPAIGNS) | `.../admission/ADMISSION.json`, sha256 `73287077…` |
| Audit checkout | `/data1/zli538/paperb_d3b_audit_20261210/code-eb85fff4`, HEAD `eb85fff4`, clean, `origin/main` `b6a7e461` |
| Stage interpreter | `/data1/zli538/paperb_p4_20261127/venv/bin/python` (3.12.10; numpy 2.4.4, scipy 1.17.1, pydantic 2.13.4, pandas 3.0.3, sklearn 1.8.0), no `PYTHONPATH`, `AR_HARNESS_ROOT` = Ada harness at `9bb41680` |
| Stage output | `/data1/zli538/paperb_d3b_audit_20261210/staged-d3b-audit-20261210-a` |
| Stage seal | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` (3,453 entries) |
| `STAGED.json` | sha256 `748d4965b54cbdec00a4686d114101df339cff2914a9c47ace00fc7a5202da6d` |
| `admission.json` in stage | sha256 `73287077…` (byte copy) |
| Stage log | `captures/stage-20261210a.log`, sha256 `1f90bd22958a39351854755d781439329e9465d6e5554611d6789d1d4629be14` |
| Transfer | streamed Ada → Mac → deepthought; deepthought rehash 3,453/3,453 PASS |

The stage command was:

```bash
cd /data1/zli538/paperb_d3b_audit_20261210/code-eb85fff4
unset PYTHONPATH
export AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness
export PYTHONDONTWRITEBYTECODE=1
/data1/zli538/paperb_p4_20261127/venv/bin/python -B -m r1.c3.d3.d3b_audit stage \
  --campaigns /data1/zli538/paperb_d3b_audit_20261210/campaigns \
  --admission /data1/zli538/paperb_d3b_audit_20261210/admission/ADMISSION.json \
  --admission-sha256 7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30 \
  --out /data1/zli538/paperb_d3b_audit_20261210/staged-d3b-audit-20261210-a
```

## Terminal audit

**Attempt a — sealed STOP at the runtime gate (operator PATH error).**

| Item | Value |
|---|---|
| Out root | `/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-a` |
| `STOP.json` | sha256 `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1` |
| Seal (`SHA256SUMS`) | sha256 `aa46977ecec8a9be7102b1706e082f38daca509e1d3d757328783343c1716e24` |
| Files | 2 (`STOP.json`, `SHA256SUMS`); no `PREFLIGHT.json`, no `parts/`, no `scratch/` |

The audit was launched from the runbook command but without prepending the audit
venv to `PATH`; `_runtime` probes the pinned worker command `python3 train.py` and
therefore saw the system interpreter. No campaign ran and nothing was read.

**Attempt b — RUNNING.**

| Item | Value |
|---|---|
| tmux / pane | `d3b-terminal-audit-20261210b` / pane `%0`, pid **3771644** |
| Host | deepthought, `dwong`, 40 CPUs, 16 audit workers |
| Code | `/work/dwong/d3b_audit_20261209b/code` detached at `eb85fff4`, clean; `origin/main` `b6a7e461` |
| Harness | `/work/dwong/d3-audit-harness-20261128` at `9bb416805175149eb87b71f28d77530572aa4bce`, clean |
| Python | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15); `PATH` prepended with that venv's `bin` |
| Staged | `/work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a` (seal `2d86db53…`) |
| Out / scratch | `.../out-d3b-terminal-audit-20261210-b` / `.../scratch-d3b-terminal-audit-20261210-b` |
| `PREFLIGHT.json` | sha256 `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca` |
| Preflight values | run `d3b-prod-20261208-a`; staged charged 5,012; staged failures 673; staging seal `2d86db53…`; 16 workers; worker python the audit venv |
| Log | `/work/dwong/d3b_audit_20261210/logs/audit-20261210b.log` |

Cotenancy samples during the run show 16 audit workers, load ≈16 on 40 CPUs, and
`free_for_others` ≈39; `ok=true`. No STOP or CAPACITY record exists while the audit
runs. The audit seal is **not yet produced**; the next round must collect it and
report it for independent review. No metric or terminal outcome value is recorded in
this record.

## Step5 blinded dev test — smoke only

| Item | Value |
|---|---|
| Checkout | `/ceph/dwong/qwen4_20261206/code-step5-air-outer-20261209-v2` @ `7d77b4de`, clean |
| Config | `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`, sha256 `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d` |
| Roster | `/ceph/dwong/qwen4_20261206/roster-decision-20261207` |
| Key | `stat` only: mode 600, owner `dwong`; loaded into the run shell's environment without display or logging |
| Output dir | `/work/dwong/step5_20261209` (fresh; `/work` had 735 GiB free) |
| `audit` | sha256 `e2552afec96ccaf8ee7329d0a3a6a338652ac8a25d5b791d7a130a3d4cfdab46` |
| `estimate` | sha256 `d626d931d4b427888be40b63bdf0e4735f5aad3832e468fc4ceb0ad3522db55b`; worst case CNY 13.772752, 364 requests, recommended cap with 20 % headroom CNY 16.53 |
| `smoke` | sha256 `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |
| Smoke result | `PASS`; `served_model=step-5`; 305 prompt / 74 completion / 379 total tokens; cost **CNY 0.003615**; `usage_complete=true` |
| Paid requests | 1 smoke request only; **0 infer requests** |
| Log | `/work/dwong/d3b_audit_20261210/logs/step5-smoke-20261210a.log`, sha256 `5eec4f0cb0d60e42ab21c8ca09b618a4a407dd7365faf0155a060ee4dfaeb86c` |

`infer` remains on HOLD until the author compares the relay's billed amount with the
smoke receipt and the coordinator posts the confirmation.

## Tests and checks

- CAMPAIGNS: 14/14 original seals `sha256sum --check --strict` PASS and equal to the
  admission `seal_sha256` rows; no symlinks.
- Stage: `stage` exit 0; output `sha256sum --check --strict` PASS, 3,453/3,453.
- Transfer: deepthought rehash PASS, 3,453/3,453; stage seal unchanged.
- Authority gate on Ada (m6): `_authority` PASS in the stage interpreter before
  `stage`; audit gate re-run inside the audit attempt b.
- Audit attempt a: runtime gate refused before `PREFLIGHT`; sealed STOP.
- Audit attempt b: `PREFLIGHT.json` written; 16 workers; no STOP/CAPACITY at the time
  of this record.
- Step5: `audit`, `estimate`, one paid `smoke`; no `infer`, no `freeze`, no `score`.
- No repository code changed on this branch; no code test suite is implicated by
  records-only captures.

## Review verdict

**Pending.** The audit seal must be collected and independently reviewed before
`FINAL_OUT`, `m3`, `finish`, `m4` and `m5` (C6 steps 9–14). The Step5 smoke is within
the already accepted protocol; no further paid request is made before the author's
billing check.

## Decided alone

- Used the P.4 venv as `STAGE_PYTHON` because m6 requires numpy, scipy and pydantic
  in the interpreter's own prefix and rejects the D.3a `PYTHONPATH` shim as an
  untrusted import path.
- Treated attempt a as an operator environment error and relaunched as attempt b in a
  fresh out/scratch path with the same signed code, staged bytes and admission, adding
  only the audit venv to `PATH` (the accepted D.3a command's environment). Nothing was
  relaxed or changed in the signed inputs.
- Transferred the projection through the Mac because Ada and deepthought have no
  direct SSH route; bytes were rehashed on arrival.

## Next

1. Wait for the audit (`d3b-terminal-audit-20261210b`) to finish; verify its
   `SHA256SUMS` and `COMPLETE.json` (252 campaigns, 2 groups), collect the seal
   digest, and report it for independent review.
2. After the audit-seal review: `m2 FINAL_OUT`, `m3`, `finish`, `m4` seed table only
   after finish seals, `m5` handoff.
3. Step5: HOLD for the author's relay-billing comparison before `infer`.
