# Compute 20261211-222 — A4 authority-root fix passes the independent execution check; the signed note must bind a new execution CODE; no job; D.3c still blocked

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(`build-inputs` → `measure` → `admit` → `preflight` → train/dev dry-run).
This round adds an independent **execution check** of Local's unreviewed
authority-root fix `265d16162` (the P0 blocker Compute 221 reproduced), so the
next build can proceed the moment the fix is published. It is not a new
scientific unit, not a run, and **not** a tier-E review of the fix.
`compute/20261210-02` — D.3c engineering smoke — remains blocked; its
prerequisite set was re-read at the same cutoff.

**Cutoff.** Final fetch and read-only host checks at
`2026-12-11T14:53Z`. The fix was still **not** an ancestor of `origin/main`
at the cutoff.

**Base.** `origin/main`
`8ca9f302cff69940f9906e5aaa5addea28f0a00b` ("Merge the structured accepted
review binding …", 13:57:41 +0100); coordinator queue
`851cba3fe` ("coord: Local restarted for A4 runner fix", 15:25:03 +0100);
report parent `origin/coord/compute`
`59e3c8084dc8ffc28a9920ab85a54c9e8779553b` (report 221).

**Deliverable branch.** `compute-20261211-round222`, based on
`origin/coord/compute` @ `59e3c8084`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-222`; the exact tip is stated in
the round delivery line. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **Local's fix passes the execution check.** `local-20261211-a4-authority-root`
  @ `265d16162c1e1738d5677dcf0b1894fb7d18cb64` (base
  `8ca9f302c`) separates the published authority root from the executing A4
  checkout without changing `release.py`, `a4_freeze.py` or `a4_contract.py`.
- **Focused suite reproduced:** `r1/tests/test_c3_a4_run.py` is **94 passed,
  1 skipped in 41.59 s**; the one skip is the declared Linux-`/proc`-only test.
  The two targeted regressions (`test_build_inputs_keeps_execution_root_head_check`,
  `test_end_to_end_artifacts_pass_assemble_and_check_record`) are **2 passed in
  13.03 s**. `py_compile` and `git diff --check` are clean.
- **The 221 blocker is resolved in the intended two-root shape.** With the
  authority root at `main` `8ca9f302c` and the execution checkout at
  `faaf7cc4`, `_verify_code_commits` now **PASSes**; with the execution root at
  the fix checkout and `code_commit = faaf7cc4` it **STOPs** with `running HEAD
  differs from the signed A4 code_commit`. The authority-only review check also
  PASSes. The head check is retained, not disabled.
- **The run authorization must be re-bound before launch.** The Writer card
  (`writer/20261211-02`) and the draft still name `code_commit faaf7cc4…` and
  `code_review_commit e5d17740…`. Because `build-inputs` still requires the
  executing HEAD to equal `code_commit`, the signed note must bind a published
  execution commit that contains `265d16162` (e.g. its `main` merge) and a new
  later review-only descendant. Otherwise the first build STOPs on the head
  check. This is a coordinator/Writer binding decision, not a Compute change.
- **No review verdict is claimed.** This round is an execution check only; the
  design/tier-E verdict remains with the coordinator's `a4-root-reviewer`. The
  fix is still unreviewed and unmerged.
- **No job, no lease, no label read.** No remote submission, GPU lease, server
  or prediction call; no test/evaluation value, sealed path or real label was
  opened. No Paper B job is active (an idle HTCondor job `760354.0` is a Paper A
  route smoke, not ours). D.3c remains blocked on seven unpublished Local commits,
  the unsigned pre-declaration and the missing engineering-scope authorization.

## What was checked, and how

The check is read-only on the Mac. It used a clean detached worktree at the fix
tip, the published `main` checkout `.rr-221-main` (`8ca9f302c`) as the authority
root, and the existing `faaf7cc4` execution checkout `.wt-221-code`. No source
file was edited.

### Focused tests

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 /Users/wongdowling/anaconda3/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_c3_a4_run.py
94 passed, 1 skipped in 41.59s
```

The skip is `test_proc_reader_reads_live_linux_process` (`requires Linux /proc`),
expected on this macOS host. The full log is
`focused-test.log`; the targeted run is `targeted-test.log`.

### Two-root scenario (`scenario.py` / `scenario.txt`)

| Scenario | Result |
|---|---|
| `F.verify_code_review_commits(main 8ca9f302c, faaf7cc4, e5d17740)` — authority only, no head | **PASS** |
| `A._verify_code_commits(main, faaf7cc4, e5d17740, execution_root=faaf7cc4 checkout)` — the intended two-root launch shape | **PASS** |
| `A._verify_code_commits(main, faaf7cc4, e5d17740, execution_root=265d16162 fix checkout)` — wrong CODE for the executing checkout | **STOP** `running HEAD differs from the signed A4 code_commit` |

The third row is the guard that must stay: the fix does not weaken the
`build-inputs` head check. The second row is the blocker Compute 221 reproduced
on unfixed `main`; it now passes.

### Hashes

| Item | SHA-256 |
|---|---|
| Fix commit (Local branch tip) | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| Base `origin/main` | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` |
| `r1/c3/a4_run.py` at the fix | `8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332` |
| `r1/c3/a4_run.py` on `main` | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/tests/test_c3_a4_run.py` at the fix | `9c4f36800afeef8405d8974a0d7c4769416eb7e78e70ece93132339e5f756d2d` |
| `r1/tests/test_c3_a4_run.py` on `main` | `1d48e41bd0d979cc46a76f497908c413a94076a048043a00e3e254e14707acd9` |
| `r1/c3/release.py` (unchanged) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| `r1/c3/a4_freeze.py` (unchanged) | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/a4_contract.py` (unchanged) | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| `scenario.py` | `a55cb92e89842020b9d47f286d3513741b81588117d09d0ef0b26d29438d0949` |
| `fix.patch` (full diff, 166 lines) | `5e66a593f96c138650e2b3ecd58ab7da6746f2f2b2f3158096440d3c5693b490` |

`fix.patch` is the complete `8ca9f302c..265d16162` diff for the reviewer. The
changed paths are exactly `r1/c3/a4_run.py` and `r1/tests/test_c3_a4_run.py`
(+60/−12).

### D.3c prerequisite re-read (origin/main `8ca9f302c`)

Still **BLOCKED**; no job, no lease:

- C4/fixture/sidecar/seed-namespace commits `6210b29a`, `b8081b6a`,
  `2fc387b0`, `d514a625`, `546ae9bf`, `7cfb99b4`, `c9d26a8d` are **not** on
  `origin/main`.
- `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261130.md` is still
  `approved: false`, `frozen: false`, with `arms_frozen_record_sha256`,
  `analysis_sha256`, `smoke_receipt_sha256` and `signed_by` pending.
- No reviewed D.3c engineering-scope authorization file exists on `main`.
- The Compute-owned C5/C6/C8 interfaces therefore still do not exist; no
  Paper B process or lease was observed on TASL-2/TASL-7, and GPU memory was
  not re-measured or reserved this round.

### Host state (read-only, 14:52Z)

- HTCondor: `1 idle` for `dwong` — `760354.0`, command
  `/home/dwong/paper-a-route-smokes/pa-19-ft-20261207-r45/run.sh`, submitted
  15:50 local. This is a **Paper A** smoke, not a Paper B job.
- deepthought: no `paperb`/`a4`/`hpo` tmux session.
- Ada (`ucrtasl`): only the `hfup`, `perm`, `perm2` sessions; no A4 or Paper B
  process.
- TASL-2: no tmux server; no Paper B process. TASL-7: no tmux server; no Paper B
  process.

## What happens next

1. **Coordinator:** route `265d16162` to `a4-root-reviewer`; after acceptance
   merge it (R1-AUTONOMY), then have the Writer/coordinator re-bind the A4
   authorization draft to a published execution commit containing the fix and a
   new later review-only descendant. The current `faaf7cc4`/`e5d17740` pair is
   stale for the executing checkout.
2. **Compute:** once the new `code_commit`/`code_review_commit` pair is on
   `main` and the signed note exists, run from a fresh full detached checkout:
   `build-inputs --roster-sha256 9ebc6139…` (dropped fields must stay
   `sweep1.metric 4,999` / `sweep2.metric 5,012` / `g5 {}`) → `measure` →
   `admit` → `preflight` → train/dev dry-run. Report the new manifest, receipt
   and runtime hashes; no prediction run.
3. **D.3c:** stays pending on the Local units, the pre-declaration pins and the
   engineering-scope authorization. No Compute action until those exist.

**Decided alone:** ran the focused suite and a read-only two-root scenario on
the fix branch, and re-read the D.3c prerequisites and host state; no code,
signed file, host or lease was changed, and no job was submitted. The
published COORDINATOR queue and `main` were not modified.

**No STOP of a signed note and no resource charge.** This is a finished
execution check, not a report of a D.3c or A4 run.
