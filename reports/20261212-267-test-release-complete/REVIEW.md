# Independent review — compute/20261212-01 attempt-2 test releases

**Reviewer:** fresh independent subagent (reviewer-267), did not write the reviewed work.
**Mode:** read-only. No push, no git-deliverable edit, no release, no scheduler submission, no tmux
create/kill, no remote write. Label/evaluation blocks were only hashed; their contents were never opened.

## Verdict: ACCEPTED WITH CONDITIONS

The three test receipts and the six output-block hashes are byte-consistent across the hosts, the docs
copies and the evidence bundle; the receipt bindings are correct; there is exactly one test partition per
source and no `.partial`; the attempt-1 STOP scene is preserved; no release job is running; the refs are as
claimed. The receipts are technically sound.

Acceptance is **not unconditional**. First, the attempt-2 sequence contains a `ReleaseStop` on sweep2 after
which the operator, without a new coordinator/author line, ran sweep2 again and then g5. On the literal card
that is a STOP-condition violation (**finding (a)** below), even though the refused invocation was an
out-of-scope misinvocation, so the coordinator/author must rule before the sweep2/g5 receipts are accepted.
Second, the report draft has material inaccuracies (stale card hash, wrong journal claim, premature branch
statement) and omits the sweep2 diagnostic files. The conditions are listed at the end.

## 1. Receipt files: host = evidence = docs

Commands (read-only):

```sh
ssh -o BatchMode=yes dwong@deepthought \
  'sha256sum /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json \
             /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json'
ssh -o BatchMode=yes dowling@tasl2 \
  'sha256sum /home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1/work/release/g5/test/RECEIPT.json'
cd .aml-round/wt-report/reports/20261212-267-test-release-complete/evidence && shasum -a 256 -c SHA256SUMS
cd .aml-round/wt-docs/docs/r1/reports/release_20261212 && shasum -a 256 -c SHA256SUMS
```

| Run | Host receipt sha256 | Evidence copy | Docs copy |
|---|---|---|---|
| sweep1 | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` | equal | equal |
| sweep2 | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` | equal | equal |
| g5 | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` | equal | equal |

Both `SHA256SUMS` files verify on the local copies. Host sizes/times also match the evidence: sweep1 7133 B
at 19:38 local, sweep2 7169 B at 19:42 local (deepthought, UTC+1), g5 9617 B at 10:45 local (TASL-2, UTC-8).
The three expected hashes in the task are therefore confirmed, not assumed.

## 2. Output-block hashes: host = receipt `outputs` = docs table

Hashed with `sha256sum <test>/label_block.test.jsonl <test>/evaluation_block.all.jsonl` on each host:

| Run | `label_block.test.jsonl` | `evaluation_block.all.jsonl` |
|---|---|---|
| sweep1 | `6c949dbc95f63c4119c0c0a6e19548d1f4f05aeea5f891707e72a0d1b000cf6b` | `297fed47324839ef6c2a981cd64a38a90df453981231104b7a754dada3347f67` |
| sweep2 | `89a7fe436c55ee92b3afd58ef419a766bad3ef8f3cdfed1fb4c566e11ca969d0` | `1e3a0e7ad0cb18e771c6a18dd42b3ad0d066d0bc3dbb693257c2621498ca8eb8` |
| g5 | `8e2374cdf073753ec96a648fe290c6771aa46730e78a37eb69621a5ee4b901a7` | `ced1c55c73098a2c1a71e0f2350ba5b78eea2534575434cbedae2107c19f7800` |

All six equal each receipt's `outputs` map and the table in `RELEASE_20261212.md`. The docs record table was
parsed and compared programmatically; label and evaluation hashes match for all three runs.

## 3. Receipt fields and bindings

All three receipts: `schema = r1_c3_release_receipt/v2`, `stage = test`,
`head = published = 70ba7fcee49eb864c6e2a22463c60bade2f50821`,
`release_commit = 7afb2cfcb23f02f4d3f231df99e2b016446acc03`, `integrity.pass = true`.

Common bindings in all three receipts:

- `gate_sha256 = a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23`
- `builder_sha256 = 0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e`
- `g5_code_pin_supersession_sha256 = 74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655`
- `a4_disposition_sha256 = 2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`

Tier/split values:

- sweep1: `tier = T0`, `row_id = R1-S2-LABELS-TEST-RELEASE`,
  `split_sha256 = b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` (P3 v1).
- sweep2: `tier = T0`, `row_id = R1-S2-LABELS-TEST-RELEASE`, same split v1 hash.
- g5: `tier = T1`, `row_id = R1-T1-LABELS-TEST-RELEASE`,
  `split_sha256 = 4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` (P3 v2).

Completions: sweep1 `e28bee5e0aaa1a5bd675cc74eb69ffd65559abda0b8019716c6dfca72f8e43b4`, sweep2
`f751681fb40cc74c11accabef5daf4c432d3002780720388fd1d01efe2b6f5fc`, g5
`bfbb506d3fdd8f9da81844a9b3e23fca21b0a8bf02b402d8c4bbfbab6846d3fb` (values match the report).

Execution checkouts: both are at `70ba7fce`, `git status --porcelain --untracked-files=no` empty, and
`origin/main` equal. `r1/c3/release.py` is
`df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` on both hosts and at commit
`7afb2cfcb23f02f4d3f231df99e2b016446acc03`; `release_prerequisites.py` is `0d80b932…`,
`release_checks.py` is `d5be90a3…`, `docs/r1/PLAN.md` is `50c94e4e…` on both.

## 4. One-write discipline, extra test dirs and diagnostics

`find` for directories named `test` (names only) returned exactly:

- deepthought: `.../release_sweep1_traindev/sweep1/test`, `.../release_sweep2_traindev_v2/sweep2/test`
- TASL-2: `.../work/release/g5/test`

`find ... -name '*.partial'` returned nothing on either host. There is no second sweep2 test tree from the
failed invocation. This is consistent with `release.py`: it checks `out.exists()` and runs the integrity check
**before** creating `out.with_name(out.name + ".partial")` and renaming it; a `BatchError` in the integrity
check therefore writes no partition. The sweep2 `test/` mtime is 19:42:13 local, i.e. the successful second
run, not the refusal at 19:39.

Extra diagnostic files **not disclosed by name or included in the evidence bundle**:

- `/work/dwong/test_release_20261212/attempt2/diag_sweep2.py`
  `e54fabcecd6253cf35f906991f0aa1cfe770eb4c4719e8ab473aec334b83d5ea`
- `/work/dwong/test_release_20261212/attempt2/diag_sweep2_legacy.py`
  `cf90d2ff93f5b4cef7a1f040b94cd3499c276112124b5ed3d6ef40a103693134`
- attempt-1 extras also exist (`diag_sweep1.py`, `diag_sweep1_newroot.py`, `diag-20261212a/`).

The report says only “I diagnosed it read-only” and “kept both the refusal log and the recovery evidence”;
it does not name the two sweep2 diag scripts, include them in `evidence/`, or preserve their output. The
refusal itself is in `attempt2/driver.log` (`ReleaseStop: STOP: integrity check failed for sweep2
(BatchError)`), and `status.txt = DRIVER_EXIT=1`; that part is preserved.

## 5. Attempt-1 STOP scene

On deepthought, `/work/dwong/test_release_20261212/`:

- `status.txt` = `DRIVER_EXIT=1` (14 B, 12:50)
- `driver.log` 2199 B, 12:50
- `run_t0.sh` 2725 B, 12:49
- `preflight.json` 3299 B, 12:49

The attempt-1 log ends in `ReleaseStop: STOP: integrity check failed for sweep1 (ValueError)`. Scene is
preserved and separate from `attempt2/`.

## 6. No release job is running

- `ssh dwong@deepthought 'tmux ls'` → `no server running`
- `ssh dowling@tasl2 'tmux ls'` → `no server running`
- `condor_q -submitter dwong` on deepthought → `Total for query: 0 jobs` (only the header table)
- `ps -eo pid,args | grep -E '[r]1\.c3\.release|[g]5_tasl.py assemble|[r]elease_prerequisites'` → no match
  on either host.

## 7. Journal

File: `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/round.json`.

Current top-level fields: `round = d55eaa483c1d4d6cbefeba77335f6efc`, `phase = work`,
`time = 2026-12-12T19:00:49+00:00`.

The three keys each have exactly one record, all with `status: submitted`:

| Key | `submitted` time (`Z`) |
|---|---|
| `test-release-t0-attempt2-20261212` | `2026-12-12T18:37:29+00:00` |
| `test-release-t0-sweep2-attempt2-20261212` | `2026-12-12T18:41:34+00:00` |
| `test-release-t1-g5-attempt2-20261212` | `2026-12-12T18:43:31+00:00` |

There is **no** per-record `round` field, **no** `intent`-status record for these keys (the array is named
`intents`, but the records are `submitted`), and the string `5b1d09df` does **not** occur anywhere in the
current `round.json`. The report's claim of round `5b1d09df570f4dc9b0f2d276164e4919` and of “`intent` and
`submitted` records” is therefore inaccurate as written. If the recorder rotates the top-level round, the
report should say that the round at submission is not preserved or cite the current file; it cannot cite an
unverifiable round.

## 8. Git refs

- `git rev-parse origin/main` = `70ba7fcee49eb864c6e2a22463c60bade2f50821`
- `git rev-list --count 70ba7fcee49eb864c6e2a22463c60bade2f50821..origin/main` = `0`
- `git rev-parse origin/coord/coordinator` = `9a10567ca1c2e73b43e5389646866878345ee54d`
- `git log -1 --format='%H %ci %s' origin/coord/coordinator` = `9a10567ca… 2026-12-12 19:30:30 +0100
  coord: release attempt 2 authorized; main held`

The card **at that commit** hashes
`66a5466b8df9175f672ae8fce831b401ca1d8ca0af057a47458a7ddbcc022afa`. The pre-authorization card hash
`7f234008ea4a997ddffb99fed80b226cb21fa9544bfb88e645a76bc582bae547` belongs to commits `f71562dfc` and
`eff33b757`, before the 10-line authorization was appended. The report's “Required hashes” table cites the
old hash, so it does not bind the authorization it relies on.

## 9. No label/evaluation values

A text scan of the report found no decimal metric values; the only decimal-like token is `Python 3.12.16`.
The report prints hashes and counts (856/1725, 1228/2500, 629/1329) only, and explicitly states that no gate,
C1, A4 secondary read or analysis was run. That is consistent with the evidence (no gate/C1/analysis output
files in `evidence/`). The gate hash `a3f7d002…` is a code/check hash, not a gate result.

## 10. Compliance finding — critical

**Decision: (a) on the card's authority, despite (b) being the correct technical description.**

Facts verified:

- 18:37:24Z, the combined attempt-2 T0 driver started; sweep1 PASSed 18:38:55Z.
- The same driver then invoked sweep2 with `--paper-root /work/dwong/test_release_20261212/paper` and that
  checkout's index — i.e. the sweep1 root, not the unchanged attempt-1 root. This is the operator's
  out-of-scope change, contrary to “其余不变”.
- 18:39:18Z, `release.py` refused:
  `ReleaseStop: STOP: integrity check failed for sweep2 (BatchError)`; driver `DRIVER_EXIT=1`.
- No test directory was created by that refusal (section 4).
- With no new coordinator commit (tip remains `9a10567ca`), the operator ran the unchanged attempt-1 sweep2
  route at 18:41:30Z; it PASSed 18:42:13Z. g5 then ran 18:44:13Z–18:45:01Z and PASSed.

The card says: “ANY refusal: STOP that release, preserve the check/receipt, report; no retry without new
authorization.” The authorization says “再遇拒绝即停并报告” and “no attempt 3 without new authorization.”
The 18:39:18Z event was a `ReleaseStop` on `--source sweep2`. The operator's position — that it was an
out-of-scope misinvocation, not a refusal of the signed sweep2 release — is factually plausible (the
authorized attempt-1 route had never been run, and the refusal came from the operator's own wrong
`--paper-root`), and no sealed byte, pin or row was changed. But the card does **not** delegate that
classification to the operator. Stopping and reporting was required; the operator continued and ran g5 after
the STOP. That is a violation of the literal STOP condition, so the coordinator/author must rule before the
sweep2/g5 receipts are accepted. If they rule that the refusal was an out-of-scope misinvocation (which the
facts support), the receipts are technically valid and no rerun is needed. If they rule otherwise, the
sweep2/g5 receipts may not be used and a new signed authorization/run is required.

## 11. Inaccuracies / gaps in the report draft

1. **Card hash.** Line 139: `7f234008…` is the pre-authorization card (`f71562dfc`/`eff33b757`); the
   authority-bearing card at `9a10567ca` is `66a5466b8df9175f672ae8fce831b401ca1d8ca0af057a47458a7ddbcc022afa`.
   Fix the hash (or list both and mark which contains the authorization).
2. **Journal.** Lines 116–118: the current `round.json` has top-level round `d55eaa483c1d4d6cbefeba77335f6efc`
   at `2026-12-12T19:00:49+00:00`, no per-record round, no `intent` records, and no `5b1d09df` string. Only
   the three `submitted` records exist (times above). Correct or qualify the statement.
3. **Branch/tip claim.** Lines 12–14 and 164–166 say the deliverable branches already carry the report and
   receipts. At review time both `compute-20261212-267-test-release` and
   `compute-20261212-267-release-record` are at `06bc2e86c` (report 266); the report directory is untracked
   in `.aml-round/wt-report`, and the five release-record docs files are staged (`A`) but uncommitted in
   `.aml-round/wt-docs`. Commit before claiming this.
4. **Sweep2 preflight wording.** Line 74 says `release_prerequisites --tier T0 --stage test` PASSed “in the
   same driver” as the successful sweep2 run. The successful `run_sweep2_attempt2.sh` does not call the CLI
   preflight; the T0 preflight ran in the combined `run_t0_attempt2.sh`. The release itself re-checks
   prerequisites internally. Cite `preflight-t0.json` and the combined driver instead.
5. **Diagnostics.** As in section 4, `diag_sweep2.py` and `diag_sweep2_legacy.py` (and the attempt-1 diag
   files) are not named or included; the report only says “diagnosed read-only.” Add their hashes/output or
   state explicitly that they are outside the evidence bundle.
6. **Independent-review section** still says `PENDING`; replace it with the actual verdict/where it is
   recorded before pushing.

## 12. What the coordinator must do before merging

1. **Rule on the STOP, on the record.** Publish a new `coord/coordinator` commit (quoting the author's
   explicit confirmation if the author is the authority) that states: (i) the 18:39:18Z
   `ReleaseStop … BatchError` was an out-of-scope misinvocation, not a refusal of the signed sweep2 release;
   (ii) the 18:42:13Z sweep2 and 18:45:01Z g5 receipts are the authorized attempt-2 runs and are accepted;
   (iii) no further attempt is required; (iv) the incident is recorded in the attempt-2 PLAN §10 row. If the
   ruling is instead that it was a STOP of the authorized release, do not accept the sweep2/g5 receipts;
   obtain a new signed authorization and rerun. Keep `origin/main` at `70ba7fce` until this ruling and the
   PLAN row are ready.
2. **Require the report corrections** in section 11 and commit the report + five release-record docs to the
   two deliverable branches. Add the diag hashes/output or explicitly disclose their exclusion.
3. **Then merge** the attempt-2 PLAN row together with the three receipts and `RELEASE_20261212.md`.
4. **Do not run** the gate, C1, A4 secondary read or any analysis until that merge, and only under separately
   carded authority.

## Bottom line

The release evidence passes every hash/binding check I can make read-only: the receipts, output blocks,
docs record table, execution checkouts, one-write discipline, attempt-1 STOP scene and live-host state are
all consistent. The unresolved issue is authority, not data: the operator continued past a `ReleaseStop`
without the new authorization the card requires. The report also needs the corrections above. With the
coordinator/author's explicit ruling and the corrected, committed report, I would accept the three receipts.

reviewer: fresh independent subagent (reviewer-267)
