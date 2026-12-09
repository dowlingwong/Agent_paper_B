# D.3b terminal audit seal: independent review (Claude, tier E)

Code-Commit: e8442778705bbfb1097a309280921df410cb3b15
Verdict: ACCEPTED

The acceptance carries pre-`finish` conditions S1–S4 below.

**Reviewed.** Branch `compute-20261210-d3b-audit-seal` @ `e8442778705bbfb1097a309280921df410cb3b15`, one commit on main
`b6a7e461`. It adds `docs/r1/reports/d3b_terminal_audit_20261210/`:

- `RECORD.md`, `summary.json` and `capture_remote.sh`;
- 22 captures, with `captures/SHA256SUMS` = `6946bb96…`.

I also read two Compute reports on `coord/compute`:

- the stage/transfer report `reports/20261210-157-d3b-audit-stage-running-step5-smoke-pass.md` and its capture;
- the seal report `reports/20261210-158-d3b-audit-seal.md`.

**Method.** I worked from committed bytes only, in a scratch clone. I read no metric or outcome value. The captures
contain paths, hashes, counts, cotenancy aggregates, `PREFLIGHT.json` (environment, bindings and the pinned G2
σ_node constants) and `COMPLETE.json`. They contain no `Y_*`, `cache.jsonl` or `g7_rows.jsonl` content. I checked
`captures/SHA256SUMS` (22/22) and the report-level `SHA256SUMS.txt`. I recomputed the audit seal digest from the
committed `captures/audit-SHA256SUMS`. I checked everything against the audit code at `eb85fff4`, the bound
R1-D3B-TERMINAL-AUDIT-B commit.

**Audit seal accepted: `d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780`** (`out/SHA256SUMS`, 6,298
entries, attempt b).

## Checks

### 1. Attempt a and the fresh attempt b

**Where attempt a stopped.** `d3b_audit._run` runs its steps in this order:

1. create `out`;
2. `_inputs` (staged roster and transfer check);
3. read the D.3a pins;
4. constants and σ;
5. `shared._runtime`;
6. only then create `scratch` and write `PREFLIGHT.json`, then `_run_groups`.

Attempt a stopped in step 5. `sweep_audit.worker_runtime` probes each node's worker command through `PATH`. The system
`python3` came first, so it raised "worker interpreter, versions, or package list mismatch". `_stop` then sealed
`STOP.json` and `SHA256SUMS`, and nothing else.

**What attempt a produced.** The captured attempt-a seal (`aa46977e…`) lists only `STOP.json` (`579bea6d…`). There is
no `PREFLIGHT.json`, no `parts/` and no scratch. No audit seed ran and no audit cache row was written, so nothing could
be reused.

**Why attempt b is allowed.**
- The audit runbook requires "new disjoint output and scratch paths for each authorized attempt". Attempt b uses
  `out-…-b` and `scratch-…-b` and starts a new `cache.jsonl`.
- The only change from attempt a is `export PATH="$VENV/bin:$PATH"` and calling `$VENV/bin/python3`. I diffed
  `attempt-a/run_audit.sh` (`844dfaa4…`) against `run_audit_b.sh` (`7d828bc7…`) to confirm this.
- This is exactly the D.3a precedent: `docs/r1/runbooks/D3A_TERMINAL_AUDIT_20261130.md` lines 87–88 and
  `d3a_terminal_audit_20261201/captures/run.sh` line 20.
- The D.3b runbook (`D3B_TERMINAL_AUDIT_20261208.md`, lines 98–105) leaves out that line. That is a runbook gap, which
  I missed in my 052aa576 review (S4).

**Disclosure.** Attempt a is disclosed in `RECORD.md`, in `summary.json` and in both reports. It is an environment
refusal before dispatch. It is not a §7.2 seed STOP, it took no measurement and it held no time (S1).

### 2. Stage file count: 3,453 vs 3,452

The two reports do not disagree. Report 157 counts files; report 158 counts seal entries.

- **Report 157.** Its "3,453 files" is the launcher's `STAGE_SEAL_PASS files=$(find … -type f | wc -l)`. That count
  includes `SHA256SUMS` itself. The audit launcher line shows the same convention: `AUDIT_SEAL_PASS files=6299` for a
  6,298-entry seal. The staged seal therefore has 3,452 entries.
- **Report 158.** The capture script runs `sha256sum --check --strict` and counts `: OK` lines. `source_binding.txt`
  gives `staged_entries 3452`, `staged_ok 3452`, `staged_failed 0` and seal `2d86db53…`.
- **The mislabel.** Report 157's "3,453/3,453 PASS" for the transfer applies the file count to the check result. The
  real check has 3,452 entries.
- **Proof that no file is missing or extra.** Attempt b passed `_inputs`. That step runs `shared._check_transfer`,
  which requires the staged tree's regular files, other than `SHA256SUMS`, to equal the seal entries exactly. It also
  refuses symlinks. Then `PREFLIGHT.json` recorded `staging_seal_sha256 = 2d86db53…`. So there are 3,452 sealed files
  plus `SHA256SUMS` = 3,453 files.

### 3. PREFLIGHT binding

`PREFLIGHT.json` (`efc52ecd…`) contains:

- `run_id d3b-prod-20261208-a`;
- `workers 16`;
- `staging_seal_sha256 2d86db53…`;
- `staged.audit_commit eb85fff4…`, `note_sha256 3410b8dd…`, `manifest_sha256 e3a6db2b…`, and `review_sha256 f80c066d…`
  (the published B review);
- `staged.admission` = sha256 `73287077…`, completion receipt `922f5ae7…`, 5,012 charged runs and 673 worker failures;
- 14 chunk seals.

The chunk seals for tags 01–08 equal the a05 allowlist `a065e22f…`. The tag-12 seal `8ee5b913…` equals the one Compute
verified.

The runtime block has harness `/work/dwong/d3-audit-harness-20261128` @ `9bb41680…`. The worker is
`/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, with numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0 and scipy 1.17.1.
The audit Python is 3.13.15 and `uv.lock` is `dd42d018…`.

The `harness`, `harness_commit`, `python_versions`, `worker` and `basis` blocks are byte-equal to the D.3a terminal
audit's `PREFLIGHT.json`. The only `runtime` field that differs is the descriptive `worker_path` (the full `PATH`
string): D.3b's has extra user directories after the two venv directories (n1).

`source_binding.txt` records that the checkout was clean at `eb85fff4`, origin/main was `b6a7e461` and the harness was
clean at `9bb41680`. The `AUDIT_START` line names that HEAD, that main and the venv `python3`.

### 4. COMPLETE and the audit seal

- **Completion.** `COMPLETE.json` (`a934a004…`) = `{"campaigns": 252, "groups": 2, "run_id": "d3b-prod-20261208-a",
  "status": "complete"}`. This is exactly what `_verify_audit` requires. `STOP.json` and `CAPACITY.json` are absent,
  both from the seal and from the directory listing.
- **Digest and check.** The committed `captures/audit-SHA256SUMS` recomputes to `d99f0cee…`. It has 6,298 unique,
  well-formed entries. The on-host check returned exit 0 with 6,298 OK and 0 failed. The same digest appears in the
  launcher line.
- **File set.** The file set is exactly what the audit code produces:
  - **Top level.** `COMPLETE.json`, `PREFLIGHT.json`, `Y_final.jsonl`, `Y_w.jsonl`, `Y_keep.jsonl`, `g7_rows.jsonl`,
    `cache.jsonl` and `cotenancy.log`, plus the merged `b/` tree. There is no scratch path and no extra top-level
    file.
  - **Parts.** `parts/{A3,A5}/r0/<instance>/` holds exactly the 126 expected instances per arm (7 nodes × seeds
    6201–6218), 252 in total.
  - **Per part.** Each part holds g6's `SHA256SUMS`, `Y_final.jsonl`, `Y_w.jsonl`, `Y_keep.jsonl` and `g7_rows.jsonl`
    (252 of each). It also has `cache_additions.jsonl` (208 of them; the cache writes one only when a part adds runs)
    and the per-point records under `b/<arm>/r0/{w<k>,keep/<run>,final/w<k>}/<instance>.json`.
  - **Merged tree.** The merged `b/` tree has 2,411 files. It equals the union of the parts' `b/` records with
    identical hashes, which is `_merge` for stage b.
- **Line counts.** `Y_final` has 252 lines, one per campaign. `Y_keep` has 1,406, equal to the number of keep records.
  `g7_rows` has 2,658 = 252 final + 1,406 keep + 1,000 w-point records. The counts are consistent with no row missing.
  I checked counts only; I read no values.
- **Cotenancy.** 415 samples. The minimum `free_for_others` was 32.2 of 40, with no sample below 10 and no not-ok
  sample. At most 16 of our workers ran. No audit process was left running at capture.

## Conditions before `finish`

- **S1. Disposition of attempt a.** The coordinator records it in the card or PLAN log as an environment refusal before
  dispatch. That means no PREFLIGHT, no seed, no measurement and 0 held time, not a §7.2 STOP, and superseded by fresh
  attempt b under the runbook's new-paths rule. Attempt a's output stays sealed and is never passed to `finish`.
- **S2. Keep the bindings unchanged.** The staging record and PREFLIGHT bind the published review digest `f80c066d…`
  and audit commit `eb85fff4`. `finish` recomputes that binding through `_authority`. Do not edit
  `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` or the `R1-D3B-TERMINAL-AUDIT-B` row on main before
  `finish`. Run `finish` from the same detached `eb85fff4` checkout.
- **S3. Read-only deepthought checks** right before m2/m3/`finish`. All must pass. They write nothing into the
  staged or audit trees:

  ```bash
  ROOT=/work/dwong/d3b_audit_20261210
  ST=$ROOT/staged-d3b-audit-20261210-a; OUT=$ROOT/out-d3b-terminal-audit-20261210-b
  CODE=/work/dwong/d3b_audit_20261209b/code; H=/work/dwong/d3-audit-harness-20261128
  # sealed trees: digest, strict check, exact file sets, no symlinks
  test "$(sha256sum "$OUT/SHA256SUMS" | cut -d' ' -f1)" = d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780
  test "$(sha256sum "$ST/SHA256SUMS"  | cut -d' ' -f1)" = 2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d
  (cd "$OUT" && sha256sum --check --strict --quiet SHA256SUMS) && (cd "$ST" && sha256sum --check --strict --quiet SHA256SUMS)
  for d in "$OUT" "$ST"; do
    test "$(find "$d" -type l | wc -l)" = 0
    diff <(cd "$d" && find . -type f ! -path ./SHA256SUMS | sed 's|^\./||' | sort) \
         <(sed 's/^[0-9a-f]\{64\}  //' "$d/SHA256SUMS" | sort)
  done
  test ! -e "$OUT/STOP.json" && test ! -e "$OUT/CAPACITY.json"
  test "$(sha256sum "$OUT/COMPLETE.json" | cut -d' ' -f1)" = a934a004cf456e30d0d490a0702c7ab18cdfeed6add8cdd17d5ebd7d8443b997
  test "$(sha256sum "$OUT/PREFLIGHT.json" | cut -d' ' -f1)" = efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca
  # code, published main, review digest, harness
  git -C "$CODE" fetch origin main
  test "$(git -C "$CODE" rev-parse HEAD)" = eb85fff43947efcdb124ac4a19e2b30a8b761ec7
  test -z "$(git -C "$CODE" status --porcelain --untracked-files=all -- r1)"
  test "$(git -C "$CODE" rev-parse refs/remotes/origin/main)" = "$(git -C "$CODE" ls-remote origin refs/heads/main | cut -f1)"
  test "$(git -C "$CODE" show origin/main:docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md | sha256sum | cut -d' ' -f1)" = f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad
  test "$(git -C "$H" rev-parse HEAD)" = 9bb416805175149eb87b71f28d77530572aa4bce && test -z "$(git -C "$H" status --porcelain)"
  # no audit still running; FINAL_OUT (m2) unused and disjoint
  ! pgrep -u "$USER" -f 'r1.c3.d3.d3b_audit' && test ! -e "$FINAL_OUT"
  ```

  The `diff` lines compare names only. They do not open any record. If the B row has a later published edit, also run
  the S2 gate preflight (`d3b_audit._authority`, as in m6) in the `finish` interpreter.
- **S4. Runbook gap.** Before `finish`, add the D.3a-precedent line `export PATH="$VENV/bin:$PATH"` to the D.3b audit
  runbook's `run` block, or record it as an erratum. `finish` does not call `_runtime`, so `finish` itself does not
  depend on it.

**Order still stands:**

1. S1–S3.
2. m2: record the single durable `FINAL_OUT`.
3. m3: in the same deepthought interpreter and checkout, reproduce the D.3a-only report and confirm exact equality of
   `families["D.3a"]`.
4. `finish`, with `--audit` set to the attempt-b output and `--audit-sha256 d99f0cee…`.
5. m4 seed table, only after `finish` has sealed.
6. m5 final handoff.

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR.**
- S1 (record the disposition).
- S4 (the runbook PATH line).
- Report 157's "3,453/3,453" check count is mislabelled. The correct figures are 3,452 entries plus `SHA256SUMS` =
  3,453 files. It should be corrected or annotated in the report.

**NIT.**
- **n1.** Attempt b's `PATH` keeps the user's anaconda and other directories after the venv directories. The worker
  gate pinned the interpreter, versions and package list identical to D.3a, so this does not matter. A minimal `PATH`
  would be cleaner next time.

FINAL VERDICT: ACCEPTED (audit seal d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780; conditions S1–S4 before finish) @ e8442778705bbfb1097a309280921df410cb3b15
