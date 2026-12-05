# Independent review — Paper C digits E2 A/A restore launch + sealed result (`compute/20261205-02`)

**Reviewer.** Fresh independent reviewer (`aa-result-reviewer`). I did not author this
deliverable, did not take part in the run, and did not modify the target branch.

**Date.** 2026-12-05.

**Target branch.** `compute-20261205-02-paperc-aa-result`.

**Reviewed tip.** Initial review `446ccc709ae50763fe9a086b831b877bddc3aff4`;
delta re-check `269ef1be995c2f6df94cda4ff2cdfcb834c31836` (remote
`origin/compute-20261205-02-paperc-aa-result`).

**Verdict.** Initial review at `446ccc709`: `NOT ACCEPTED` (blocking evidence was
missing from the branch tree). Delta re-check at `269ef1be9`: `ACCEPTED`
(B1/B2/M1/M2/m1/m2/m3 closed; one residual non-blocking wording note).

Worktree: `.lead-r1/aa-result-review`. The initial target tip was `446ccc709…`; the
final target tip under review is `269ef1be9…`. I used only branch-tree bytes and
counts/hashes/verdicts. No SSH, no host access, no sealed-partition read.

The initial review below is retained as the audit trail; the delta re-check at the
end supersedes its verdict.

## Delta from the previous tip

`git diff 4f0bd56e4 446ccc709` touches only `SEALED_RESULT.md` (2 insertions, 1
deletion): §2 now separates "Last continuation `2026-12-05T18:59Z`
(`stage_summary.json` written)" from "Final seal `2026-12-05T19:03Z`
(`SEAL_RECEIPT.json` written)". No captured byte changed. The findings below therefore
hold at both tips; the initial reviewed tip is `446ccc709`, and the final delta
re-check is at `269ef1be9`.

## What I checked

### A. Authority — pass

- `git show origin/main:docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md
  | sha256sum` = `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2`.
- `sha256sum docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` =
  `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687`.
- The note's `paper_commit` `075af61f…`, `harness_commit` `a3fedbbd…`, `attempt_id`
  `20261204T0000Z-aa01` and `seed_manifest_sha256` `1a1ba7d4…` all match both records.
  The note's D26 vector `0be88c7e…` matches the records and the spec.
- `git grep R1-PAPERC-AA-RESTORE-LAUNCH origin/main` shows the PLAN row, binding the
  same note/spec/executable/harness hashes and the 1,920/492 aggregate ceilings.
- The branch base is `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` (parent of
  `6ae96e554`), matching `LAUNCH_RECORD.md`.

### B. Charges — arithmetic passes; ledger bytes missing

From `captures/sealed/stage_summary.json`:

- Reference: 12/12 roots complete; 240 manager calls; 252 CPU executions
  (12 measured starts + 240 candidate runs); 12 start runs; 240 candidate runs.
- Continuations: 12/12 complete; 110 manager calls; 110 CPU executions; 0 starts;
  110 candidate runs.
- Aggregate 350 manager calls / 362 CPU executions; headroom 1,570 / 130; signed
  ceilings 1,920 / 492. The reference phase is exactly at its own 252-CPU ceiling,
  not above it.
- Per-root: reference maxima 20 manager / 20 candidate; continuation maxima 15 / 15;
  all within the 80-call / 20-candidate per-phase caps.

However, the two `charges.jsonl` ledgers are **not in the tree** (see B1), so the
record's ledger-level statements (492 reference lines, 220 continuation lines, "every
line is one unit", "no uncertain charge appears in the ledger") cannot be parsed or
verified. The arithmetic is internally consistent; the ledger bytes are absent.

### C. Fidelity — pass

- `sealed/selection.json` points are `54060:6, 54061:15, 54062:7, 54063:15,
  54064:13, 54065:5, 54066:17, 54067:5, 54068:10, 54069:11, 54070:20, 54071:6`.
  Each equals the `trial` field in the corresponding
  `sealed/continuation/pc-*/parity.json`; all 12 verdicts are `PASS`, terminal reason
  `candidate_run_cap`. `PARITY_SUMMARY.json` reports n=12 / pass=12 and agrees.
- `selection.reference_seal_sha256` = `91366dc7…` = sha256 of
  `captures/sealed/sealed_reference/SEAL_RECEIPT.json`.
- `stage_summary.continuations_complete` equals the selection points;
  `references_complete` = 54060–54071. No root missing, no extra root.

### D. Seal — pass on the bytes that are present

- sha256(`captures/sealed/SEAL_RECEIPT.json`) =
  `a39abd4448267735ffa1afbaea3c78ab76da516ca705ec93cbf140698b827081`; it has
  **3,266** file entries.
- sha256(`captures/sealed/sealed_reference/SEAL_RECEIPT.json`) =
  `91366dc7724c48881c90d07901da74a16f43ee7900a597a1f80a665a96e3d84d`; it has
  **1,593** file entries.
- Section 5 hashes verify against captured bytes for the final seal, roster seal,
  `stage_summary.json` (`532337db…`), `selection.json` (`4146c880…`),
  `spec.json` (`b6985e0d…`) and `admission.json` (`1ca30906…`).
- The two ledger hashes in section 5 (`104537a6…`, `b7610bce…`) cannot be checked
  against bytes (missing); the reference-ledger hash matches the `charges.jsonl`
  entry in both receipts, and the continuation-ledger hash matches the final
  receipt.
- Captured `spec.json` is byte-identical to the signed spec (`b6985e0d…`).
- The 19 captured sealed metadata files (everything except the final receipt itself)
  are consistent with the final receipt's entries.
- Output-root vs sealed-root metadata agreement is **not independently evidenced**:
  `captures/final/post_run_inventory.txt` lists paths only, and there is no
  output-root copy of `stage_summary.json`, `selection.json`, `spec.json` or
  `admission.json` in the tree (M1).

### E. Captures — blocking failure

From `docs/r1/reports/paperc_aa_restore_20261205/captures/`:

- `sha256sum -c CAPTURES_SHA256SUMS` → **51 OK, 3 missing**, exit 1 (not 54/54):
  - `./final/driver.log` (line 7)
  - `./sealed/continuation/charges.jsonl` (line 30)
  - `./sealed/reference/charges.jsonl` (line 43)
- `sha256sum -c ../SHA256SUMS.launch` → **25/25 OK**, exit 0.
- `find . -type f | wc -l` = 52 (51 manifest-covered files + `CAPTURES_SHA256SUMS`);
  `comm` confirms the three manifest entries with no tree file.
- All three are covered by `.gitignore` (`*.log` line 3, `*.jsonl` line 49), so this
  is a missing force-add, not a host failure. `final/post_run_inventory.txt` shows
  both charge ledgers existed on the host at the output and sealed roots.

### F. Execution and cleanup — blocking gap

- `captures/final/driver.log` is **absent** from the tree. The only `driver.log` is
  the launch snapshot (`captures/driver.log`), 42 lines, ending
  `--- signed restore 2026-12-05T18:01:48Z ---`. It contains `AA_RESTORE_START` and
  `PREFLIGHT_OK dispatch=false`, but not `PASS`, `AA_RESTORE_DONE`, or
  `AA_RESTORE_EXIT`.
- A grep of the whole report tree finds `AA_RESTORE_DONE`, `AA_RESTORE_EXIT`,
  `PASS`, `STOP`, `DEFER` and `FIDELITY_STOP` only in the two Markdown records, not
  in any capture.
- Independently supported by the present final captures: `final/run_signed.rc` = `0`;
  `final/port_after.txt` = `PORT_CLOSED`; `final/gpu_apps_after.txt` lists only the
  foreign process `847292` (13,598 MiB, card 1); `final/attempt_roots_after.txt` =
  `PRESENT` for all three canonical roots.
- Not directly captured: "no `llama-server`, `e2_route_watch.py` or `e2_aa_run`
  process remains under `dwong`" (no post-run process/`ps` capture) and "`gpu0.lock`
  is not held" (no lock capture) (M2).
- No `STOP`/`DEFER`/`FIDELITY_STOP` marker is present in the captures.

## Findings

### B1 — BLOCKING: the branch omits both charge ledgers; the captures manifest fails 51/54

`captures/sealed/reference/charges.jsonl` and
`captures/sealed/continuation/charges.jsonl` are listed in `CAPTURES_SHA256SUMS`
(lines 43 and 30), in `SEALED_RESULT.md` §3/§5/§7, and in
`final/post_run_inventory.txt` (host paths), but neither file exists in the branch
tree at `446ccc709`. `sha256sum -c CAPTURES_SHA256SUMS` is therefore 51/54 (exit 1),
not the claimed 54/54; the tree has 52 files, 51 of them manifest-covered. The
record's §7 sentence "the two seal receipts, both charge ledgers … `CAPTURES_SHA256SUMS`
covers **54/54** files in the captures tree and verifies" is false at this tip. The
ledger-level charge claims (492 reference lines, 220 continuation lines, "every line
is one unit", "no uncertain charge") cannot be recomputed or verified from the
tree. This is the same `.gitignore`-excluded-evidence failure mode recorded in
`COMPUTE_20261204_02_AA_PREFLIGHT_REVIEW.md`; the files need to be force-added, not
re-run.

### B2 — BLOCKING: the final driver log is missing, so completion and exit are not evidenced

`captures/final/driver.log` is listed in `CAPTURES_SHA256SUMS` (line 7) but is not
in the tree, and no other captured byte contains `PASS`, `AA_RESTORE_DONE rc=0` or
`AA_RESTORE_EXIT rc=0`. The only `captures/driver.log` is the launch-time snapshot,
which ends at `18:01:48Z`, before any reference root completed. The `SEALED_RESULT.md`
§2 driver-end lines (`19:03:58Z AA_RESTORE_DONE rc=0`, `19:04:02Z AA_RESTORE_EXIT
rc=0`) are consequently unsupported by the branch tree. The `final/run_signed.rc` =
`0` and `PORT_CLOSED` captures support a successful *runner return*, but not the
driver's own completion/exit markers.

### M1 — MAJOR: output-root/sealed-root metadata hash agreement is not evidenced

`SEALED_RESULT.md` §5 says the sealed metadata "matches the output-root metadata (same
hashes for `stage_summary.json`, `selection.json`, `spec.json` and `admission.json`)".
The branch tree contains only the sealed copies; `final/post_run_inventory.txt` lists
output-root paths but no hashes, and there is no captured output-root copy of those
four files. The claim is plausible from the run but cannot be independently checked
from the deliverable.

### M2 — MAJOR: two cleanup statements lack a supporting capture

`SEALED_RESULT.md` §6 states that no `llama-server`, `e2_route_watch.py` or
`e2_aa_run` process remains under `dwong`, and that `gpu0.lock` is not held. The
final captures contain no post-run process listing and no lock-state capture. The
present files support port closure, the foreign GPU process remaining alone on card
1, `run_signed.rc` = `0`, and all three roots `PRESENT`, but not the process/lock
statements as written.

### m1 — MINOR: `root_charges.continuation` has 11 entries, not 12

`stage_summary.continuations_complete` has all twelve `(root, trial)` pairs, but
`root_charges.continuation` omits `…__s54070` (11 roots; all 110 continuation calls
and 110 CPU executions are accounted for by the other 11). A zero-charge replay for
`s54070` (selected trial 20) is consistent with the aggregate and the note's
"already-debited first action" rule, but the per-root continuation charge for
`s54070` is not shown. No aggregate inconsistency.

### m2 — MINOR: timeline times are not present in the captured metadata

The first-reference time (`18:02:52Z`), last-continuation time (`18:59Z`), final-seal
time (`19:03Z`), driver-end times (`19:03:58Z`/`19:04:02Z`) and elapsed `1 h 04 m
24 s` appear in the records but not in any captured file: `stage_summary.json`,
`selection.json` and the parity files carry no timestamps, and the launch snapshot
ends at `18:01:48Z`. These times may be in the missing `final/driver.log` (B2); they
are unverified here.

### m3 — MINOR: launch claims without a captured byte

`LAUNCH_RECORD.md` says the three canonical attempt roots were absent immediately
before launch, that the first reference root completed `trial-001` with
`success=True` at `18:02:52Z`, and records runner pid `3515121` and driver sha256
`01d441ba…`. None of these is in a captured byte (the launch snapshot ends at
`18:01:48Z`, and there is no pre-launch root listing, runner-pid capture, or driver
`sha256sum` output).

## What I actually ran

```sh
git fetch origin
git worktree add -b review-20261205-02-paperc-aa-result \
  .lead-r1/aa-result-review origin/compute-20261205-02-paperc-aa-result
git rev-parse HEAD                       # 4f0bd56e4, later fast-forwarded to 446ccc709
git reset --hard 446ccc709
git diff 4f0bd56e4 446ccc709 --stat      # SEALED_RESULT.md only
git show --name-only --format= 446ccc709 | grep -Ei 'charges|driver'   # no capture
git show origin/main:docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md | sha256sum
sha256sum docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json
git merge-base --is-ancestor 96c50f3c 446ccc709
git grep -n R1-PAPERC-AA-RESTORE-LAUNCH origin/main
cd docs/r1/reports/paperc_aa_restore_20261205/captures
sha256sum -c CAPTURES_SHA256SUMS         # 51 OK, 3 missing, exit 1
sha256sum -c ../SHA256SUMS.launch        # 25/25 OK, exit 0
find . -type f | wc -l                   # 52
comm -23/-13 <tree files> <manifest paths>
git check-ignore -v final/driver.log sealed/*/charges.jsonl
python3  # parse stage_summary/selection/parity/both SEAL_RECEIPT.json; recompute
         # charges, ceilings, per-root caps, 12 points, receipt counts, section-5 hashes
grep -rE 'AA_RESTORE_DONE|AA_RESTORE_EXIT|^PASS|STOP|DEFER|FIDELITY_STOP' .
```

No target branch, `main`, or host was modified.

## Delta re-check at `269ef1be995c2f6df94cda4ff2cdfcb834c31836`

The target moved twice after the initial review:

- `446ccc709` → `cc31d464b`: added the two charge ledgers, `final/driver.log`,
  `final/driver_sha256.txt`, `final/output_root_metadata.sha256` and
  `final/post_run_processes.txt`; regenerated `CAPTURES_SHA256SUMS`; edited
  `SEALED_RESULT.md` §1, §2, §3, §5, §6 and §7.
- `cc31d464b` → `269ef1be9`: only `SEALED_RESULT.md` §3 charge-ledger wording
  (5 insertions, 2 deletions); no capture changed.

`git diff --name-status 446ccc709 269ef1be9` is exactly: `M SEALED_RESULT.md`,
`M captures/CAPTURES_SHA256SUMS`, and `A` for the six new captures. No previously
reviewed capture byte was modified. `git diff --name-status cc31d464b 269ef1be9`
is only `M SEALED_RESULT.md`.

### Closure of the initial findings

| Finding | Status | Evidence at `269ef1be9` |
| --- | --- | --- |
| **B1** missing charge ledgers / 51-54 | **CLOSED** | Both ledgers are present and tracked: `sealed/reference/charges.jsonl` = 492 lines, sha256 `104537a6…`; `sealed/continuation/charges.jsonl` = 220 lines, sha256 `b7610bce…`. Both hashes equal the §5 values; the reference-ledger hash is also the roster receipt's `charges.jsonl` entry, and both are in the final receipt. `sha256sum -c CAPTURES_SHA256SUMS` = **57/57 OK**, exit 0; `sha256sum -c ../SHA256SUMS.launch` = **25/25 OK**, exit 0. The tree has 58 files (57 manifest-covered + the manifest). |
| **B2** missing final driver log / no completion markers | **CLOSED** | `captures/final/driver.log` is present: 1,517 lines, sha256 `8ba16c11…` (exactly the hash already listed for `final/driver.log` in the pre-fix manifest). It contains `AA_RESTORE_START 2026-12-05T17:59:38Z`, `PREFLIGHT_OK dispatch=false`, `PASS`, `AA_RESTORE_DONE 2026-12-05T19:03:58Z rc=0`, `AA_RESTORE_EXIT 2026-12-05T19:04:02Z rc=0`; no `STOP`/`DEFER`/`FIDELITY_STOP`. |
| **M1** output-root agreement unsupported | **CLOSED** | `captures/final/output_root_metadata.sha256` records output-root `stage_summary.json` `532337db…`, `selection.json` `4146c880…`, `spec.json` `b6985e0d…`, `admission.json` `1ca30906…`; each equals the captured sealed copy. §5 now cites this file. |
| **M2** cleanup process/lock claims uncaptured | **CLOSED** | `captures/final/post_run_processes.txt` (19:27:33Z) has an empty `pids` section, `gpu0 lock` = `not held`, card 0 = 0 MiB, card 1 = 13,607 MiB. §6 correctly labels it a post-run read-only check, not an exit-time capture. |
| **m1** 11 continuation root charges | **CLOSED** | `stage_summary.continuations_complete` = 12 pairs; `root_charges.continuation` = 11 nonzero entries; `s54070` has 0 lines in the continuation ledger. Its parity is `PASS` at trial 20, `candidate_run_cap`. §3 now explains the zero-charge replay. |
| **m2** timeline not captured | **CLOSED** | §2 cites the final driver log. The log's first reference line is `19:02:52` host-local (CET) = `18:02:52Z`; the last worker line is `19:59:02` local = `18:59Z`; the post-run inventory is `19:03:57Z`; `AA_RESTORE_DONE`/`AA_RESTORE_EXIT` are `19:03:58Z`/`19:04:02Z`; elapsed 17:59:38→19:04:02 = 1 h 04 m 24 s. |
| **m3** launch claims uncaptured | **CLOSED** | §1 adds `captures/final/driver_sha256.txt` = `01d441ba6a389b2e641f307fec21ccdea66ad5d8f951ac733845587556b9c94b`, matching `LAUNCH_RECORD.md`; the pre-launch root-absence and runner-pid lines are explicitly labelled contemporaneous launch observations. |

### Charge-ledger wording (new §3)

The corrected §3 wording matches the ledger bytes: the schema is exactly
`{charge, operation, root}`; reference has 12 `start_runs` + 240 `manager_calls` +
240 `candidate_runs` (492 lines); continuation has 110 `manager_calls` + 110
`candidate_runs` (220 lines). The `charge` values are running indices, not unit
counts: reference start/candidate values are exactly 1–252 (252 unique) and
manager values exactly 1–240 (240 unique); continuation manager and candidate
values are each exactly 1–110 (110 unique). Per-root counts equal
`stage_summary.root_charges`; `s54070` contributes zero continuation lines. No
`uncertain` key or marker appears.

### Reviewed hash claims unchanged

- §5 still verifies at 8/8: final seal `a39abd44…`, roster seal `91366dc7…`,
  `stage_summary.json` `532337db…`, `selection.json` `4146c880…`, `spec.json`
  `b6985e0d…`, `admission.json` `1ca30906…`, `reference/charges.jsonl`
  `104537a6…`, `continuation/charges.jsonl` `b7610bce…`.
- Seal counts remain 3,266 (final) and 1,593 (roster); `reference_seal_sha256`
  still equals the roster receipt hash.
- The new `final/driver.log` hash is exactly the hash previously claimed for that
  path, so B2 was closed with the intended bytes rather than a substituted file.
- No existing capture changed: the only `M` entries since `446ccc709` are
  `SEALED_RESULT.md` and `CAPTURES_SHA256SUMS`.

### Residual non-blocking wording note (not a finding)

`LAUNCH_RECORD.md` still says "The live driver log on the host is not copied
again", while `captures/final/driver.log` is now that live log; read strictly the
sentence is stale (it is true of the launch manifest). Similarly,
`SEALED_RESULT.md` §9's "copied metadata-only captures" and the intro's "byte
copies of the frozen metadata" are imprecise now that a full worker log is
included. The "did not read or print any campaign metric, edited configuration or
label value" clause is about the author's own actions, not the runner's log; I do
not treat it as false. These are wording-only observations and do not require a
new run, new capture or a further review round.

### Delta commands run

```sh
git fetch origin
git rebase --onto 269ef1be9 cc31d464b          # replay the review commit on the final tip
git diff --stat 446ccc709 269ef1be9
git diff --name-status 446ccc709 269ef1be9     # M SEALED_RESULT.md, M CAPTURES_SHA256SUMS, A×6
git diff --name-status cc31d464b 269ef1be9     # M SEALED_RESULT.md only
sha256sum -c CAPTURES_SHA256SUMS               # 57/57 OK, exit 0
sha256sum -c ../SHA256SUMS.launch              # 25/25 OK, exit 0
sha256sum sealed/reference/charges.jsonl sealed/continuation/charges.jsonl \
  sealed/SEAL_RECEIPT.json sealed/sealed_reference/SEAL_RECEIPT.json \
  final/driver.log final/output_root_metadata.sha256
python3  # ledger schema/counter checks, per-root counts, output-root vs sealed copies,
         # section-5 hashes, seal receipt counts (3,266 / 1,593)
grep -nE 'AA_RESTORE_|^PASS|STOP|DEFER|FIDELITY' final/driver.log
```

FINAL VERDICT: ACCEPTED @ 269ef1be995c2f6df94cda4ff2cdfcb834c31836
