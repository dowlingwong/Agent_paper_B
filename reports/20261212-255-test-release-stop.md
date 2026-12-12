# Compute 20261212-255 — `compute/20261212-01` T0 test release: STOP at the sweep-1 published-authority check; no test partition written

**for: coordinator**

**Task ID.** `compute/20261212-01` — P0: run the signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main `70ba7fce`).
The signed card says: run `sweep1` → `sweep2` → `g5`; on **any** refusal stop that release,
preserve the check/receipt, report, and do not retry without new authorization.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec, signed test rows).
`origin/coord/coordinator` `eff33b7573d383296ad937019daf5460343d0cdf` (12:13, "Compute release runs
carded"). `origin/coord/compute` `770463d55` (report 254). Report-parent branch
`compute-20261212-01-test-release`, created from `origin/coord/compute` at round start.

**Next action stated before the work.** Take `compute/20261212-01`: preflight both test rows and the
full prerequisite proof from a clean published checkout, then run `test` for `sweep1`, `sweep2`
(T0) and `g5` (T1) in that order, printing no label or outcome values and running no analysis.

## Result (five lines)

- **STOP: the sweep-1 source-integrity check refused with `ValueError`, before any test partition
  or receipt was written.** The release step reported only
  `ReleaseStop: STOP: integrity check failed for sweep1 (ValueError)`.
- **The exact cause is a published-authority mismatch on `docs/r1/PLAN.md` in the legacy sweep-1
  audit checkout:** `ValueError: published origin/main differs from evidence authority:
  docs/r1/PLAN.md` (`r1/c3/dataset.py::_verify_published`, reached from
  `audit.evidence_plan` → `evidence_classification`).
- **The full read-only test-release preflight passed** (T0 and T1): both rows parse, the signed
  supersession `74a001f2…` and A4 supplementary record `2a47a64e…` bind, C1 unit 5 is committed
  (576/576 campaigns), gate `a3f7d002…` and builder `0feed789…` match the row.
- **No retry was made, and `sweep2` and `g5` were not started** because the signed run order is
  `sweep1 → sweep2 → g5` and the card forbids a retry after a refusal. No test label value,
  evaluation value or gate/C1 number was printed.
- **What is needed:** coordinator authorization for a fresh attempt after maintaining the sweep-1
  audit authority. In that checkout `HEAD` is `3522e59b` (23 Nov), `origin/main` is now `70ba7fce`,
  and `docs/r1/PLAN.md` is tracked-modified; its worktree/HEAD/published hashes are all different.
  The signed path should use the clean published checkout as `--paper-root` (its tracked sweep-1
  index and classification files are byte-identical to the legacy root's) and set
  `AR_HARNESS_ROOT` to the audited harness; the coordinator can authorize the fresh attempt on that
  basis. The failed attempt stays preserved; no retry was made.

## Preflight (PASS, no partition opened)

Checkout `/work/dwong/test_release_20261212/paper`, detached at
`70ba7fcee49eb864c6e2a22463c60bade2f50821`, tracked clean, `origin/main` equal to `HEAD`,
`origin/c1-chain-checkout-20261210` fetched (`3c5d3597…`), interpreter
`/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (Python 3.13.15).
`r1/c3/release.py` sha256 `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`,
byte-identical to the signed implementation commit `7afb2cfc`; `r1/c3/release_prerequisites.py`
sha256 `0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7`.

Command (both tiers, run before production):

```
python -B -m r1.c3.release_prerequisites --tier T0 --stage test --repo-root "$PWD"
python -B -m r1.c3.release_prerequisites --tier T1 --stage test --repo-root "$PWD"
```

Both exited 0. T0 facts: row commit `70ba7fce…`; gate `a3f7d002…`; builder `0feed789…`;
G.5 code-pin supersession bound at
`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md` sha256
`74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655`; A4 supplementary record
`docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` sha256 `2a47a64e…`, PRE-SELECT `15c33271…`;
units 3 and 4 are recorded omissions; unit 5 bound with the C1 chain check committed
(576/576 campaigns). T1 preflight ran on TASL-2 in a fresh checkout at the same published main
(`/home/dowling/r1_tracks/t1_tasl/release-checkout-20261212-test`) and returned the same bindings with
the T1 row; it opened no T1 partition.

The train/dev receipts and their input bindings were checked read-only before production:
`sweep1` proposals `b713c423…` and label block `cdae9c3f…`; `sweep2` proposals `379b17ca…` and
label block `9ab3cb26…`; each equals its receipt and no `test` output directory existed.
G.5 traindev was verified too: proposals `e00dcaaa…`, label block `1e7b7b71…`, no evaluation block
or test output, sealed root present — it was not run because of the order.

## The refusal

Session `test-release-t0-20261212a` (deepthought, pane pid `2590378`; driver
`/work/dwong/test_release_20261212/run_t0.sh` sha256 `034b75f1…`; log
`/work/dwong/test_release_20261212/driver.log`). Start `2026-12-12T11:49:33Z`; exit
`DRIVER_EXIT=1`. The `sweep1` command was the documented production invocation:

```
python -B -m r1.c3.release --stage test --source sweep1 \
  --table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
  --audit /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output \
  --out /work/dwong/s2_release_20261123/release_sweep1_traindev \
  --paper-root /work/dwong/s2_audit_20261122/paper \
  --index /work/dwong/s2_audit_20261122/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json \
  --classification /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep_classification_20261028.json
```

`release.py` recorded only the exception type. A read-only diagnostic (`diag_sweep1.py`, no output
written, no value decoded) called the same `release_checks.sweep1_integrity` and reproduced:

```
ValueError: published origin/main differs from evidence authority: docs/r1/PLAN.md
```

at `r1/c3/dataset.py::_verify_published`, from `evidence_plan` → `evidence_classification` in
`audit.verify_evidence_completion` (`r1/c3/audit.py:1420`). The audit root is the legacy sweep-1
checkout `/work/dwong/s2_audit_20261122/paper`:

| Item | Value |
|---|---|
| `HEAD` | `3522e59bf52e738c92981a1ffde67527059f071b` (23 Nov) |
| `origin/main` | `70ba7fcee49eb864c6e2a22463c60bade2f50821` (fetched; remote equal) |
| worktree `docs/r1/PLAN.md` sha256 | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` (tracked `M`) |
| `HEAD:docs/r1/PLAN.md` sha256 | `2331de67d7894d82e0f3ef3207515760c46b4aaf5f652d5da3885a3ee8a4ddb6` |
| `origin/main:docs/r1/PLAN.md` sha256 | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |

`_verify_published` requires the audit checkout's `PLAN.md` bytes to equal published `main`'s.
They do not: the checkout predates the current signed main and its PLAN is locally modified. This is
the whole refusal; the check stopped before `_parse`, so no label row and no evaluation row was
decoded. `release()` had read the proposals and label-block **bytes** only to bind their hashes.

### Read-only check of the root the signed path expects

A second read-only diagnostic used the **execution checkout itself** as `--paper-root` (its
`results/r1/pilot/C3_sweep_index_20261028T033315Z.json` and
`results/r1/evidence/C3_sweep_classification_20261028.json` are tracked and byte-identical to the
legacy root's). It passed the authority comparison and then stopped in the v2-builder replay with
`RuntimeError: harness src not found at …; set AR_HARNESS_ROOT`, wrapped as
`ValueError: the sealed v2 builder replay failed`. The documented production environment sets
`AR_HARNESS_ROOT` to the audited harness. This shows the refusal is an audit-root/environment setup
issue, not a mismatch in the sealed table; it does not turn the first attempt into a pass, and no
production retry was made.

## Scene and what was not done

- No `sweep1/test`, `sweep2/test`, `g5/test`, `.partial` directory or `RECEIPT.json` exists on
  either host. No test receipt was created.
- `sweep2` and `g5` were **not** started (signed order; STOP rule). No A4, gate, C1 or analysis
  read was run.
- No label value, evaluation value, per-split label-kind count, gate number or C1 number is in this
  report or in the committed evidence.
- The traindev receipts, sealed inputs and audit root were left unchanged; the only new host state
  is the read-only checkout, driver/logs and the control-side journal. The failed attempt's driver,
  status and log are preserved at `/work/dwong/test_release_20261212/`.

## Inherited takeover check

`compute/20261126-00` names kit c1 first and G.1b second; both are closed on `main` (kit c1
`166db0eb`; expansion G.1b `cbc86fc5`, 460/460 determinism PASS). `compute/20261126-04` was not
applied and neither was restarted, as in reports 239–254. No stale Compute card is runnable: the
only `20261212-*` Compute card is this release-run card.

## Journal and checks

| Field | Value |
|---|---|
| Intent/submitted key | `test-release-t0-20261212a`, host `deepthought`, kind `tmux` |
| Remote id | `tmux:test-release-t0-20261212a pane_pid 2590378` |
| Session | ended, exit 1; `DRIVER_EXIT=1` |
| Scheduler | `condor_q` for `dwong`: 0 jobs before the run; no session was started elsewhere |
| Tests | `release_prerequisites` T0 and T1 exit 0 (above). No code was changed, so no suite run was due. |
| Independent review | not applicable to a stopped run; the coordinator should route this STOP. |

**Decided alone:** used a detached `tmux` on deepthought (CPU-only release step) and a fresh clean
published checkout; recorded the STOP in place rather than retrying after the refusal. **Not
decided alone:** changing the legacy audit checkout's authority bytes or re-creating the audit root
to get past the refusal — that is the coordinator/author's call and needs a fresh attempt
authorization.

## Evidence files

`reports/20261212-255-test-release-stop/evidence/`:

| File | sha256 |
|---|---|
| `driver.log` | `a426f465779ec689f7a1b1a34bcc67d31fc6c5ca831fb5954869840764521fc0` |
| `status.txt` | `d6887538a184a7ab94dbab6ffc72ec3e4768bca8861bb639662a1c026f0d5a54` |
| `preflight.json` | `f01cb8804023da9995308760000e26d6b69dc7964ab1ccf5180be38740e55ced` |
| `run_t0.sh` | `034b75f1e63cce1fef81ef1151ea89554efa1129419941265e178b28c2ef1a26` |
| `diag_sweep1.py` | `637729753eca652efa650fd71de26463bdb2c5d04d48aa94e43c99be417bf796` |
| `diag_sweep1.out` | `b1e6e07d7bc238a02438d978d78ef9bad1c183885560eb38d2fcb7e61eb4f479` |
