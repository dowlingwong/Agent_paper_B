# D.3b attempt 04 preparation (resume at tag 08): independent tier-E review

**Reviewed.** `compute-20261209-d3b-attempt04-prep` @
`ce34109d96fd33dce061f22d067c4cd5ed729776`
(`docs/r1/reports/d3b_attempt04_prep_20261209/`). The branch records an "independent
pre-review ACCEPTED WITH MINORS". I treated that as unverified and re-derived everything
below from committed bytes.
**Base bytes.** Wrapper `d5120c4e…` and launcher `e51c777b…`, accepted in
`review-20261209-d3b-attempt03-conditions-claude` @ `ff2a3620`. Reviewed entry `ee80538c`.
**Attempt-03 facts used.** Reports 125–134 on `coord/compute` @ `6183df06a`: per-chunk held
hours, chunk seals, root seal `901cfe5e…`.
**Method.** Fresh clone, committed bytes only; nothing ran on a host.
- I regenerated both diffs against the base bytes.
- I ran the signed `check_retry_ledger` (`ee80538c`) on the captured tag-08 launch record.
- I compared the allowlist with the report seals and summed the held hours.

No metric, label or sealed payload was read.

## Coordinator requirements

| # | Requirement | Finding |
|---|---|---|
| 1 | `D3B_PRIOR_ROOT` crosses `env -i` | **Met.** `start_supervisor.sh` checks that it is an existing absolute directory and emits it into `supervisor_env.sh` and `launch-env-names.txt`. It also emits `D3B_PRIOR_HELD`, checked as a non-negative number. The wrapper refuses a `D3B_PRIOR_HELD` that differs from the prior root's `usage.json` (STOP 84). The dry run recorded `prior_held=7.368906`. |
| 2 | Expected-seal allowlist | **Met; closes my W1 gap.** For a start tag above 01, each earlier chunk is located in the current root or the prior root, must pass `sha256sum -c --strict`, and its `SHA256SUMS` digest must **equal** the entry in `expected_seals.json`. A missing file, a missing tag, a malformed entry or a different seal is STOP 84. `expected_seals.json` (`e27ad07e…`) lists full seals for tags 01–07, and **all seven equal the seals in reports 125–134**: `fc41de33…`, `f0767987…`, `18fd9a78…`, `5addb46c…`, `5153ea54…`, `f83b111f…`, `febd39fb…`. `chunk_roots.json` records `source` (`prior_root`/`current_root`), `run_root`, `seal_sha256` and `prior_root` for each tag. Dry-run evidence: the valid resume verified 7/7 against the allowlist, all from `prior_root` in attempt 03. The void a02 root was refused at tag 01 (`6d0d6a16…` ≠ `fc41de33…`). An allowlist with tag 07 removed was refused at tag 07. |
| 3 | Admission on any empty Ada card, wait and re-check, no walltime STOP | **Met, under the single-UUID reading, which I accept.** The launcher's `any any` mode picks the first card with no compute PIDs and at most 256 MiB used. When no card is empty, it logs each check and sleeps `D3B_CARD_WAIT_SECONDS` (default 60), with no STOP; the all-busy stub test shows the loop. The supervisor is still exec'd under `env -i` with that one UUID, so the reviewed job-CUDA check holds. At each chunk admission the wrapper now **waits on its pinned card** instead of STOP 79. It still flocks `gpu<N>.lock` on fd 9 and re-checks emptiness after the lock. It never touches other processes. The CPU lease (fd 8, 64–79), probe, `job_gpu` checks and scope are unchanged. Held time starts only after admission (`CHUNK_START_NS` follows `acquire_card`), so waiting is not counted as held time. The remaining STOP 79 cases are configuration faults (no UUID, UUID not on the host, lease file missing). **Reading:** PROTOCOL binds one leased UUID at exec, and `job_gpu` checks `/proc/<pid>/environ` across the job tree. Choosing a card per chunk would need a re-exec per chunk or an outer supervisor, which is a larger reviewed change not needed now. Choosing a card per attempt, at launch, satisfies the note's "any RTX 6000 Ada card that is empty at that chunk's admission" for the first live chunk. Later chunks wait for the same card. If that card stays busy for long, ending the waiting attempt between chunks (no lease is held then) and starting the next attempt is a coordinator decision. |
| 4 | Tag-08 retry ledger "if required" | **Not required, and inconsistent as prepared (D2).** The tag-08 ledger (`15c072be…`) is well-formed: the captured launch record passes the signed `check_retry_ledger` with `[a03 infrastructure_lost, a04 current]` for A5/`openml_credit_approval`. But attempt 03 **never admitted tag 08**: STOP 79 came before any card lease, launch record, probe or `campaign_chunk` job. The accepted convention (R5 of the attempt-01 review, adopted by the coordinator) is that a refusal before admission is not a chunk attempt for `infra_attempts`. Attempt 01 was not counted at tag 01 even though it got further (card admitted, entry started). Recording a03 at tag 08 would make `infra_attempts` inconsistent across chunks. The receipt's job record is also the run-level `driver.log`, not a job record for this chunk. |

## Nothing else changed

- **Wrapper diff** (`d5120c4e` → `294f0e7b`). It contains only:
  - the allowlist and `CARD_WAIT` variables;
  - the `expected_seal()` helper and the provenance fields in `record_chunk_root`;
  - the wait loop in `acquire_card` and its return-code mapping;
  - the `D3B_PRIOR_HELD` vs prior `usage.json` check and a `resume_provenance` log line;
  - the default-off `D3B_SKIP_ONLY` dry-run hook, which cannot cross `env -i` because it
    is not in the allowlist;
  - the seal-equality check in the skip branch;
  - the tag-08 ledger case.

  Unchanged: the preflight, code pin, CPU lease, PATH/HF exports, probe, proposer and
  sidecar guard, the `campaign_chunk` invocation, the scope, sealing, and the tag-01/02
  ledger cases (which never fire at start tag 08).
- **Launcher diff** (`e51c777b` → `f8f73281`). It contains only:
  - the `any any` selection and wait loop;
  - prior-root and prior-held validation and emission;
  - `D3B_CARD_WAIT_SECONDS`;
  - extra fields in `launch-env-names.txt`.

  The pinned mode, the allowlist and the sealed-root/session guards are unchanged.
- **Reviewed entry.** This branch touches no `r1/` code relative to its base. The host
  checkout is still required to be `ee80538c` (`checkout_pass head=ee80538c…` in the dry
  run), and `make_launch.py` stays at the accepted `2e1f2008`. Changes on main to
  `r1/c3/d3/{assemble,audit_launcher,d3b_audit}.py` are terminal-audit code and do not run
  in the pinned checkout.

## Held time and the 45-hour threshold

- **Prior total.** It is **7.368906 h, not ≈5.1 h**:
  - 0.616072 h for a01/a02;
  - plus a03 chunks 01–07: 0.910361 + 1.022522 + 0.844743 + 0.848597 + 1.187607 +
    1.088292 + 0.850712 = 6.752834 h. Chunk 05 is 5.429902 − 4.242295 from the reported
    cumulatives.
  
  This matches report 134 and the wrapper check against the attempt-03 `usage.json`.
  Tag 08 in a03 added nothing.
- **Threshold.** The wrapper starts `TOTAL_HELD` at 7.368906 and writes `THRESHOLD_45`
  when the cumulative reaches 45. That happens after **37.631094 h** of attempt-04 held
  time.

## Evidence gaps

- **D1 (manifest fails).** `SHA256SUMS` lists 43 files; **14 are missing** in a fresh
  clone. They are ignored `*.log`/`*.out` files (`.gitignore:3–4`) under
  `captures/{valid,void-a02,missing-entry}-resume/` (`driver.log`, `launch.out`,
  `launcher-card-wait.log`, `skip.out`), plus `captures/wait-all-busy.out` and
  `captures/wait-all-busy/launcher-card-wait.log`. Force-add them. This is the same
  defect as R1 earlier.
- **The wrapper's live wait/flock path was not exercised.** I inspected the code and found
  it correct. The launcher wait path was exercised with a stub. This is acceptable.

## Conditions before launch

- **D1.** `git add -f` the 14 captures so that `SHA256SUMS` verifies in a fresh clone.
- **D2.** Remove the tag-08 ledger. Delete the `08)` case from the wrapper and do not
  install `auth/retry-ledger-08.json`, so tag 08 gets the generated single-current ledger
  (`infra_attempts = 1`), consistent with the attempt-01 convention. **I accept in advance
  a wrapper whose diff against `294f0e7b` is exactly the removal of that 9-line case.**
  Record the new sha. If the coordinator instead wants a03 counted at tag 08, that is a
  change of convention: it must be decided explicitly and disclosed in the final report,
  and the bytes as committed then stand.
- **D3.** In the launch directory, the host copies must be: the wrapper (the D2 sha, or
  `294f0e7b` if D2 is waived) at mode 755, `start_supervisor.sh` `f8f73281…` at mode 755,
  and **`expected_seals.json` `e27ad07e…` next to the wrapper**. The wrapper does not log
  the allowlist hash, so record its sha in the launch report. `launch-env-names.txt` must
  show the wrapper sha, `prior_root=…/run-20261208a-attempt-03`,
  `prior_held=7.368906`, `start_tag=08`, `card_mode=auto`.

## Launch command (after D1–D3)

```bash
cd /data1/zli538/paperb_d3b_attempt04_prep_20261209/scripts   # wrapper (D2 sha) + start_supervisor f8f73281 + expected_seals.json e27ad07e
D3B_SESSION=d3b-prod-20261208-a-a04 \
D3B_PRIOR_ROOT=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 \
D3B_PRIOR_HELD=7.368906 \
bash start_supervisor.sh any any \
  /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04 a04 08
```

After launch, confirm in `driver.log`:
- the preflight passes;
- `resume_provenance prior_root=…attempt-03 prior_held=7.368906 start_tag=08`;
- seven `chunk_skip_sealed … source=prior_root` lines, with the seals above;
- `card_admitted` on the launcher's UUID;
- for tag 08, **no** `retry_ledger_install` line (under D2).

The per-chunk worker-success report and the zero-success halt rule still apply.

FINAL VERDICT: ACCEPTED WITH CONDITIONS D1–D3 (requirements 1–3 met: prior root/held cross env -i, exact attempt-03 seal allowlist closes W1 and rejects void a02, any-empty-card launch plus pinned-card wait with all isolation kept; prior held 7.368906 h verified, threshold after 37.631094 h more; entry ee80538c unchanged; D1 force-add 14 ignored captures; D2 drop the tag-08 a03 ledger as inconsistent with the pre-admission convention; D3 host copies incl. expected_seals.json) @ ce34109d96fd33dce061f22d067c4cd5ed729776
