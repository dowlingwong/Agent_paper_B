# HPO-REF audit completion, attempt 2 (after the compute 195 operator STOP): independent tier-E review (Claude)

**Reviewed.** `compute-20261210-hpo-completion2b` @ `39914c8f54992549d3c06a017c118c7c2a8e6782`.
- It descends from the accepted remedy-B tip `403bbe03`. The code tip is `199c79925`, and the later commits change
  docs only.
- Authority: PLAN §10 "11 December 2026 (a)" R1-HPO-REF-STAGE-COMPLETION-RETRY (main `420266e2`).
- Report 196 is on `coord/compute`.
- Compute's worker review: ACCEPTED WITH MINORS (M1 preserved-dir flag, m2 CRLF).

| File | SHA-256 |
| --- | --- |
| `r1/c3/d3/hpo_stage.py` | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| `r1/c3/audit.py` (unchanged since `403bbe03`) | `efab80b2…` |
| `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_ATTEMPT2_DRAFT_20261210.md` | `1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101` |
| captures `SHA256SUMS` | 6/6 verify |

**Method.** Fresh clone, committed bytes only. I read no campaign output, audit value or outcome.

## (1) The pre-lease path now exercises the inputs, read-only, and refuses an incomplete checkout

- **`complete_audits`** calls `_sigma_table()` **before** `_apply_cpu_block()` and the CPU lock, and passes the
  verified table into the audit loop. `_sigma_table()` reads the D28 summary, checks its hash (`3d12ce05…`), requires
  all seven nodes, and compares bit for bit against the G2 constants (`4f5f686b…`).
- **For an attempt-2 note**, `_verify_completion_note` also requires:
  - `checkout_mode: full`;
  - `_require_full_checkout`, meaning `core.sparseCheckout` is not true, `git sparse-checkout list` is empty, and
    both pinned input files are present;
  - the preserved-directory fields.

  It still requires `paper_commit == HEAD`, a clean `r1/` (untracked files included), and production code changed
  since `f2e134ce` only in ⊆ {`audit.py`, `hpo_stage.py`}. I checked `git diff f2e134ce 39914c8f5`: outside `docs/`
  and `r1/tests/` exactly those two files change.
- **`check-completion`** now calls `_sigma_table()` and hashes the four audit-phase code files (`hpo_stage.py`,
  `audit.py`, `hpo_audit_exec.py`, `hpo_runner.py`). With `--note` it also runs the full signed-note pre-lease check:
  pins, full checkout, preserved receipts, both interpreters re-probed, and the host state. It writes nothing.

**Assessment.** Attempt 1 failed because a sparse checkout lacked the two files `_sigma_table()` reads. That defect
class is now closed before the lease.

The other repository files the audit path can touch (`r1/c3/audit.py`'s `docs/` and `results/` reads) are present
in any full, non-sparse checkout of the commit. They could only go missing through a deleted tracked file, which the
current check does not detect. → **D2** (operator step).

## (2) Attempt-1 receipts, the exact manifest, and M1

- **`_preserved_attempt_files(dir)`** accepts exactly `COMPLETION-STOP.json` and `SHA256SUMS.completion`, with no
  symlink, no non-file entry and no third file, at the frozen hashes `2e1305fd…` and `f5c158bb…`.
- **`_completion_scene`** requires that directory to be inside the stage but **outside** `run/`. It refuses either
  receipt (or any prior completion output) inside `run/`, and it still verifies `run/SHA256SUMS` strictly: 29,937
  entries, no missing, changed or **extra** file. The remote-scene capture shows both receipts still in `run/` at the
  frozen hashes, the preserved directory not yet created, and the manifest verifying.
- **The operator move** in the note (`mkdir` a fresh `completion-attempt-20261210a`, check both hashes, `mv` both,
  `sha256sum -c SHA256SUMS`) is correct. Attempt 1 stopped inside `_sigma_table()`, before it moved the empty audit
  directory or created any cache, scratch or co-tenancy file, so these two files are its only writes.
- **In `complete-audits` the note's directory is authoritative.** `preserved_attempt =
  fields["completion_preserved_attempt_dir"]` is checked against the note's two hashes and the frozen constants, and
  then passed to both scene checks.
- **M1 is confirmed, but it can affect only the read-only pre-check.** `check-completion` uses its own
  `--preserved-attempt` for the scene check. If that flag is omitted, the scene check skips the preserved directory.
  If `--note` is given, the note's directory is still verified inside `_verify_completion_note`. The completion
  itself cannot be falsely green.
  - **D1 (required, procedural; no code change needed).** The final pre-check after signature must run with `--note`
    **and** `--preserved-attempt` equal to the note's `completion_preserved_attempt_dir`. A code fix that derives the
    directory from the note, and refuses a different flag, is recommended for any future reuse. It would change the
    launcher hash, so it is not required now.
- **m2 (CRLF).** The draft has no CR byte.

## (3) Everything else is identical to the completion I accepted (`0bfc264f`)

The diff against `403bbe03` is confined to the following:
- the preserved-receipt constants and checks;
- the full-checkout check;
- the pre-lease `_sigma_table()` call and passing its result into the loop;
- the extended `check-completion`;
- receipt fields (`completion_attempt`, `checkout_mode`, `preserved_attempt`, `sigma_node`).

The 36-only selection, the 216/36 scene rule, the move of the empty directory, the fresh completion
cache/scratch/co-tenancy, the plan-grid-order 252-row table, the before/after manifest re-verification, the §7.2
interpreter re-probe, seeds, K, cache and D28 sigma are **unchanged**.

## (4) The re-issued draft

**What it binds:**
- the sealed scene: seal `672ad65f…`, STOP `4062d1c3…`, plan `7d831adc…`, preflight `f3bc87c1…`;
- `completion_audits 36`, `completion_nodes tabular_mlp`;
- `completion_attempt: 2`, `checkout_mode: full`;
- the preserved directory `…/stage-20261210g/completion-attempt-20261210a`, with both attempt-1 hashes;
- launcher `5711c268…`;
- every unchanged pin;
- the compute-195 STOP disclosure;
- the operator move;
- signing to the new path `hpo_ref_20261210d.md`, without overwriting a/b/c;
- the accounting (about 1.5 CPU-h, no worker runs).

**Fill rules (C1/C2 carried over):**
- **paper_commit:** `39914c8f54992549d3c06a017c118c7c2a8e6782`, the reviewed tip. It may also be any later docs-only
  commit on this branch, but **never a main merge**, because main carries A4/C1 production code and the two-file
  check would refuse. Run from a **detached, full, non-sparse, clean** checkout of exactly that commit. At that
  commit `sha256sum r1/c3/d3/hpo_stage.py` gives `5711c268…`, matching the draft.
- **`--note`:** the signed `hpo_ref_20261210d.md` from main, copied **untracked** into the checkout's `docs/r1/...`
  and passed by absolute path, or passed by the absolute path of a separate main checkout. Never commit it into the
  completion checkout.
  - **n1.** The launch block says "published main copy" while checklist step 6 says "copied untracked into the
    checkout". Both satisfy the launcher; state one.
- **n2.** The draft calls `hpo_ref_20261210c.md` "remains valid for the sealed scene". It should say plainly that `c`
  is **superseded for any launch** by `d`. The new launcher would refuse `c` anyway (launcher hash, missing
  attempt-2 fields).
- **D2 (operator step, required).** Before the pre-check, run `git -C <checkout> status --porcelain` and require
  empty output, so that no tracked file is deleted anywhere in the checkout. Record the output with the pre-check
  receipt.

## (5) Tests and suite

- `test_d3_hpo_completion.py` passes 21. The 9 new tests cover the sparse-checkout refusal, a missing pinned input,
  a sigma refusal before the lease, the moved receipts PASSing, a third preserved file, a changed receipt, and a
  prior completion manifest in `run/`.
- Full suite, base `403bbe03` against code tip `199c79925`: an identical 266-ID FAILED/ERROR set, 0 new, and +9
  passes.

## Accepted draft, fill rules and the PLAN row

**Accepted:** `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_ATTEMPT2_DRAFT_20261210.md`, sha256
`1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101`. To sign:
- copy it to `docs/r1/authorizations/hpo_ref_20261210d.md`;
- `paper_commit: 39914c8f54992549d3c06a017c118c7c2a8e6782`;
- `launcher_sha256: 5711c268…`;
- `approved: true`, `signed_by: author`;
- the signed header;
- n1/n2 wording on the signed copy if desired.

**PLAN row for publication** (`<sha256>` = the sha256 of the published signed copy):

| R1-HPO-REF-STAGE-COMPLETION-B | **HPO-REF audit completion, attempt 2 (R1-HPO-REF-STAGE-COMPLETION-RETRY).** Attempt 1 under `hpo_ref_20261210c.md` stopped before any audit or worker run (operator error: a sparse checkout lacked the D28 noise summary and the G2 constants). Its two receipts (`COMPLETION-STOP.json` `2e1305fd…`, `SHA256SUMS.completion` `f5c158bb…`) are moved, hash-verified, to `stage-20261210g/completion-attempt-20261210a` and bound. `hpo_ref_20261210c.md` is superseded for any launch. Use the signed note `docs/r1/authorizations/hpo_ref_20261210d.md` (sha256 `<sha256>`), signed from the reviewed draft `HPO_REF_STAGE_COMPLETION_ATTEMPT2_DRAFT_20261210.md` (`1c212a3a…`), paper commit `39914c8f54992549d3c06a017c118c7c2a8e6782`, launcher `5711c268…`. The completion runs from a full, non-sparse, clean, detached checkout of that commit (production code changed since `f2e134ce` only in `r1/c3/audit.py` and `r1/c3/d3/hpo_stage.py`), with the note passed by absolute path and not committed into the checkout. The sigma table and every audit-phase input are exercised by the read-only pre-check (`check-completion --note --preserved-attempt`) and again before the CPU lease. It audits exactly the 36 unaudited `tabular_mlp` campaigns of the sealed `stage-20261210g` (manifest `672ad65f…` exact with no extra file, STOP `4062d1c3…`, plan `7d831adc…`, preflight `f3bc87c1…`), keeps the 252 campaigns and 216 audits byte-identical, and builds the 252-row table in plan order. Same §7.2 interpreter, seeds 6701–6880 (K = 10), cache and D28 sigma. About 1.5 CPU-h, no new worker runs, deepthought CPUs 0–23. A STOP preserves the scene; no further attempt without a new author row. Otherwise unchanged from R1-HPO-REF-STAGE-COMPLETION; descriptive reference rows only (R1-D3-HPO-REF). |

FINAL VERDICT: ACCEPTED WITH CONDITIONS D1–D2 (the pre-lease path runs _sigma_table() and the full-checkout check before the lease and in the read-only pre-check; the attempt-1 receipts must sit outside run/ at frozen hashes, the 29,937-entry manifest stays strict, and the note's directory is authoritative in complete-audits; everything else identical to 0bfc264f; D1 run the final check-completion with --note and --preserved-attempt equal to the note's dir (M1, procedural); D2 require an empty git status in the checkout; paper_commit 39914c8f… from a detached full checkout, never a main merge; --note by absolute path, untracked) @ 39914c8f54992549d3c06a017c118c7c2a8e6782
