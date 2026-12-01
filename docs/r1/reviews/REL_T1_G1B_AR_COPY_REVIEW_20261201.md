# REL-T1-G1B autoresearch copy — independent review

**Task.** `compute/20261201-06`.
**Base.** `origin/main` `b732de8f5d6d42761f663bc8dd03002b62141203`.
**Reviewed tip.** `origin/compute-20261201-06-ar-relcopy`
`3c30df92e9cca95c3b8bc1529dbf487d5c9b48f1` (one commit over the base).
**Review worktree.** `.worktrees/review-20261201-06`, created from the reviewed tip after
`git fetch origin`; branch `compute-20261201-06-ar-relcopy-review`.

## Reviewer statement

I am a fresh, independent reviewer. I did not write the unit, the assembly, the spec or the sealed data.
The only write in this review was this review file. I did not modify the copies, the record, the specs,
the code, the pins or any sealed source, and I did not start, stop, move or seal anything. The remote
commands were read-only `ssh tasl2` reads (`cat`, `ls`, `stat`, `sha256sum`, and a Python read of the
source files).

## Method

1. `git fetch origin`; created the review worktree at the reviewed tip; confirmed
   `git merge-base origin/main HEAD` = `b732de8f5d6d42761f663bc8dd03002b62141203` and
   `git rev-list --count origin/main..HEAD` = 1. The branch diff adds 11 files, all under
   `docs/r1/reports/g5_rel_t1_g1b_20261201/`; no code, spec or pin changes.
2. Recomputed every sha256 in the branch directory and ran `sha256sum -c SHA256SUMS` in the review
   worktree; recomputed the sealed attempt's `SHA256SUMS` and receipt hashes on TASL-2; recomputed the
   assembled source hashes on TASL-2.
3. Checked the binding chain from the files themselves: summary `assembly_sha256` → `ASSEMBLY.json`;
   `ASSEMBLY.runs_sha256` → `runs.jsonl`; `COPY_RECORD` paths and hashes; `ASSEMBLY.spec_json_sha256`
   against `sha256(json.dumps(spec, sort_keys=True))`.
4. Parsed the assembled `runs.jsonl` on TASL-2: row count, node, success/failure, every `*_seed` value
   (including a raw scan for 7001–7010), and a scan for label/evaluation/test fields.
5. Read the reviewed `sweep2/t1_tasl/g5_relcopy.py` docstring and source, the `g1b_tasl.py`
   `assemble`/`summarise` source and CLI, `g5_tasl.check_g1b_copy`/`run_copies`, and the seven-node
   precedent (`docs/r1/reports/g5_rel_t1_g1b_20261126/` and `REL_T1_G1B_COPY_REVIEW_20261126.md`).
6. Tested the branch's D6 A copy binding with `g5_tasl.run_copies` and `read_main` over the checked-out
   worktree (no writes).
7. Read the task card and every statement in `RECORD.md` against the files, the tool and the remote
   source.

## Copy unit under review

| Path | sha256 | Status on the reviewed tip |
|---|---|---|
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/summary.json` | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` | present; matches source |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/ASSEMBLY.json` | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` | present; matches source |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl` | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` | **absent from the commit** (B1) |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/COPY_RECORD.json` | `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92` | present; correct except for the dangling `runs_copy` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/RECORD.md` | `45636e100935a8d05baef716331602571476860dc32e6b64abe2fdd0f047b907` | present |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/SHA256SUMS` | `538965099f4a24b7ab73bf2312a2917c9766de84d8b51d882fec53b0d4026988` | present; 11 entries, one dangling |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/captures/assemble_json.txt` | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` | present |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/captures/copy_stdout_json.txt` | `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92` | present; byte-identical to `COPY_RECORD.json` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/captures/summary_stdout_json.txt` | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` | present |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/captures/{assemble_err,copy_err,summary_err}.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | present, empty |

The `sha256sum -c` result in the review worktree is 10/11 entries OK and one error:
`sha256sum: ./ar/runs.jsonl: No such file or directory` (exit 1).

## Sealed source and its seal

The original sealed AR attempt is
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/g1b-ar-tasl-20261122-a/autoresearch_fixedtokens/attempt-1`.
On TASL-2 (read-only):

- `SHA256SUMS` sha256 `5df2876e93337623b9768fd07abc6697e358b4bf329cc96832969e6df20c66e3`;
  it has **two** entries (`out.tar`, `job_record.json`), and `sha256sum -c SHA256SUMS` passes 2/2.
- `SEAL_RECEIPT.json` sha256 `c76774c607b146ed49005e7f46111338c1b82d6fb7d4ce1e544faebe3fda56f8`;
  schema `g1b_tasl_seal_receipt/1`, run `g1b-ar-tasl-20261122-a`, node `autoresearch_fixedtokens`,
  host `TASL-2`, attempt 1, `stop: null`, `stop_class: null`, `sealed_utc` `2026-11-24T04:56:35Z`,
  `job_record_sha256` `d4d080185cb3608a457cf0ebd605c486880fb83446c851909fb85b01cbfca77c`, which
  matches the file on disk.
- `job_record.json` sha256 `d4d080185cb3608a457cf0ebd605c486880fb83446c851909fb85b01cbfca77c`;
  `spec_sha256` `65da95db375505506e65abac32eaa99f21be914d5a638870f4a03c5b5173f345`, matching
  `sweep2/t1_tasl/g1b_tasl_ar_spec.json` in the checkout.
- `out.tar` sha256 `3619361ed14ff86fe5a86436aeecfba4ec4f1820b77e3a020486a5c7457f4e7c`.

`g1b_tasl.py assemble` itself verifies `SHA256SUMS` and the receipt's run/node/host/attempt and
`job_record_sha256` before unpacking, so the seal was checked before the bytes were read. The sealed
attempt's files retain their 23 November mtimes; the assembly did not modify the attempt.

The assembled source the copy step actually read is
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/` (under the G5-AR sealed root):

| Source file | sha256 |
|---|---|
| `summary.json` | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| `ASSEMBLY.json` | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` |
| `runs.jsonl` | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` |
| `edits.json` | `79e4db3996ccd9fb05c5bb113bce5acfd6b87321d5f77880267a537a8be58e53` |

## Findings

### B1 — BLOCKING: `ar/runs.jsonl` is missing from the reviewed commit

The copy step did write it on TASL-2, and it is correct there: the assembly worktree
`/home/dowling/r1_tracks/work/paperB_relcopy_ar_20261201/docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl`
is 320610 bytes with sha256
`e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b`, byte-identical to the assembled
source. But it is not in the commit:

- `git ls-tree HEAD docs/r1/reports/g5_rel_t1_g1b_20261201/ar/` lists only `ASSEMBLY.json`,
  `COPY_RECORD.json` and `summary.json`;
  `git cat-file -e HEAD:docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl` exits 128 with
  `path ... does not exist in 'HEAD'`.
- `SHA256SUMS` line 3 names `./ar/runs.jsonl` with that sha256, so `sha256sum -c SHA256SUMS` fails in a
  fresh checkout (10/11 entries OK, one missing file).
- `COPY_RECORD.json`'s `runs_copy` / `runs_sha256` and `review_must_name` name the missing file. The
  D6 A binding therefore cannot be checked on published main: running `g5_tasl.run_copies` on the
  checked-out branch returns
  `STOP: the copies of the G.1b run's ASSEMBLY.json and runs.jsonl must be on published main beside docs/r1/reports/g5_rel_t1_g1b_20261201/ar/summary.json (D6 A of R1-T1-FEAT-DECISIONS amends REL-T1-G1B's copy list)`.
- This is not a git restriction: the seven-node precedent commits
  `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/runs.jsonl` (2206955 bytes) in `2a9a3800`. The repo's
  `.gitignore:49` (`*.jsonl`) ignored the AR file, so it needed `git add -f`; the reviewed commit did
  not force-add it. The fix is to force-add the existing 320610-byte file and amend/add a commit (which
  also makes `SHA256SUMS` verify). This review does not make that fix because it commits only its
  review file.

### m1 — MINOR: the sealed `SHA256SUMS` check is 2/2, not 3/3

`RECORD.md:26` says `sha256sum -c SHA256SUMS` passed "(3/3)". The sealed `SHA256SUMS` has two entries
(`out.tar`, `job_record.json`), and `sha256sum -c` checks two; the receipt is checked separately by
`assemble`. The count is a minor factual error; the two checks and the receipt binding are correct.

### m2 — MINOR: the copy stdout is byte-identical, not merely JSON-equal

`RECORD.md:102` says the step stdout is "JSON-equal to `COPY_RECORD.json`, insertion order differs".
`cmp docs/r1/reports/g5_rel_t1_g1b_20261201/ar/COPY_RECORD.json docs/r1/reports/g5_rel_t1_g1b_20261201/captures/copy_stdout_json.txt`
reports no difference; both are the same 2794-byte blob (`5394f395…`) with sha256
`643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92`. The claim is harmless but
inaccurate.

### n1 — NOTE: no `crosscheck_gate.json` for `kind: ar`; the card text is stale

The card lists `crosscheck_gate.json`, but the reviewed `g5_relcopy.py` requires/writes the gate only for
`kind == "seven"` (`check_source` and `_write_copies`); its `ar` branch writes the summary, `ASSEMBLY.json`,
`runs.jsonl` and `COPY_RECORD.json` with the `noise_floor.ar.*` and completion-record fields. The
record's premise correction ("the `ar` kind has no such copy") is correct per the tool. This is a
task-card/card-text mismatch, not a unit defect.

### n2 — NOTE: assembling and summarising the sealed attempt is supported and precedented

The sealed attempt has only `job_record.json`, `node.log`, `out.tar`, `SEAL_RECEIPT.json` and
`SHA256SUMS`; there is no pre-existing assembled run directory, while `g5_relcopy.check_source` requires
`ASSEMBLY.json` and `runs.jsonl` beside the summary. `g1b_tasl.py assemble` verifies the seal and writes
`runs.jsonl`/`edits.json`/`ASSEMBLY.json`; `summarise` writes the `g1b_tasl_ar_summary/1` summary. The
destination `sealed_g1b/joined_ar_official_20261201` mirrors the seven-node staged
`sealed_g1b/joined_seven_official_20261125` precedent, and the sealed attempt is untouched. The
assembly's `spec_json_sha256` `52b7e99d52e30aac43364dbfad9aa0bc8a2336ccee98a95b8fb6720364a940a1` equals
`sha256(json.dumps(spec, sort_keys=True))` for the spec whose file sha256 is
`65da95db375505506e65abac32eaa99f21be914d5a638870f4a03c5b5173f345`. The assembly premise is sound.

### n3 — NOTE: the remaining content verifies

- `ar/summary.json` and `ar/ASSEMBLY.json` are byte-identical to the assembled source (hashes above);
  `ar/runs.jsonl` at the source has the sha256 named in `COPY_RECORD.json`.
- Binding: `summary.assembly_sha256` `a2d26e1e…` = sha256(`ASSEMBLY.json`);
  `ASSEMBLY.runs_sha256` `e423c861…` = sha256(`runs.jsonl`). `ASSEMBLY.json` is
  `g1b_tasl_ar_assembly/1`, run `g1b-ar-tasl-20261122-a`, one job
  (`autoresearch_fixedtokens`, TASL-2, attempt 1); `summary.json` is `g1b_tasl_ar_summary/1`,
  `ENGINEERING_ONLY`, same run, exactly that node.
- D21: `qualifies_D21: false` is correct. The checks are `seeds_per_condition_is_30: true`,
  `material_edits_ge_2: true` (`n_material` 4), `sigma_joint_gt_0: true`,
  `mean_p_wrong_ge_0.10: false`; `mean_p_wrong_material` is `0.05798512674928419`, which is
  `< 0.10`, so the verdict does not qualify. This is a D21 verdict, not a STOP.
- The source `runs.jsonl` has 460 rows, all `node` = `autoresearch_fixedtokens`, all 460 `success:
  true` with `failure: null`; train seeds are 1001–1030 and 3001–3030, split seeds 2001–2030 and
  3001–3030; no `*_seed` value is in the audit block 7001–7010. A scan for label/test/evaluation
  fields found none; the only metric is the noise-floor `metric` and the only `label` is the governance
  `ENGINEERING_ONLY` in the summary. `COPY_RECORD.json` has schema `g5_rel_t1_g1b_copy/1`, kind `ar`,
  the correct run/node, the sealed summary/assembly/runs paths, the three copy paths and hashes,
  `qualifies_D21`/`d21_verdict` false/does-not-qualify, the `noise_floor_copy`/`g1b_sealed_summary`
  completion lines and the `noise_floor.ar.*` fields. Apart from the absent file in B1, these are
  correct.

## Required naming paragraph

The AR summary copy is `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/summary.json`, sha256
`186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613`, taken byte-identically from the
assembled sealed-root source
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/summary.json` (same sha256),
which was assembled from the sealed attempt
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/g1b-ar-tasl-20261122-a/autoresearch_fixedtokens/attempt-1`
(`SHA256SUMS` sha256 `5df2876e93337623b9768fd07abc6697e358b4bf329cc96832969e6df20c66e3`, receipt sha256
`c76774c607b146ed49005e7f46111338c1b82d6fb7d4ce1e544faebe3fda56f8`, job record sha256
`d4d080185cb3608a457cf0ebd605c486880fb83446c851909fb85b01cbfca77c`, `out.tar` sha256
`3619361ed14ff86fe5a86436aeecfba4ec4f1820b77e3a020486a5c7457f4e7c`). Beside it are the `ASSEMBLY.json`
copy `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/ASSEMBLY.json` sha256
`a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3`, and the `runs.jsonl` copy
`docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl` whose required sha256 is
`e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` but which is absent from the
reviewed tip (B1). The `COPY_RECORD.json` is `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/COPY_RECORD.json`,
sha256 `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92`.

FINAL VERDICT: NOT ACCEPTED @ 3c30df92e9cca95c3b8bc1529dbf487d5c9b48f1
