# REL-T1-G1B autoresearch copy — independent re-check

**Task.** `compute/20261201-06`.
**Base.** `origin/main` `b732de8f5d6d42761f663bc8dd03002b62141203`.
**First reviewed tip.** `3c30df92e9cca95c3b8bc1529dbf487d5c9b48f1` (verdict: NOT ACCEPTED; B1 missing
`ar/runs.jsonl`, minors m1/m2).
**Re-checked tip.** `origin/compute-20261201-06-ar-relcopy`
`a86c9aa9f5ef05b713704f8418cba545088b43ce` (three commits over the base: `3c30df92` →
`bf14004d` → `a86c9aa9`).
**Review worktree.** `.worktrees/review-20261201-06-r2`, created from the re-checked tip after
`git fetch origin`; branch `compute-20261201-06-ar-relcopy-review-r2`.

This re-check supersedes the earlier NOT ACCEPTED review at this path on branch
`compute-20261201-06-ar-relcopy-review`. The re-check is read-only apart from this review file; no
sealed source, copy, record, spec, pin or code was modified, and nothing was started, stopped, moved
or sealed.

## Method

1. `git fetch origin`; created the r2 worktree at `a86c9aa9`; confirmed the base and commit chain.
2. Ran `sha256sum -c SHA256SUMS` in the re-checked worktree and recomputed every copy hash.
3. Byte-compared `ar/summary.json`, `ar/ASSEMBLY.json` and the restored `ar/runs.jsonl` to the
   assembled source under `/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/`
   on TASL-2 (`cmp` against a read-only `ssh ... cat` stream).
4. Re-ran the D6 A binding check with `g5_tasl.run_copies` over the worktree, and recomputed the
   summary → `ASSEMBLY.json` → `runs.jsonl` hashes directly.
5. Parsed `runs.jsonl` for row count, node, success/failure, every `*_seed` value (including
   7001–7010) and label/evaluation/test fields; re-read the D21 block.
6. Diffed `3c30df92..a86c9aa9` and `HEAD^..HEAD` to confirm the fix scope and that the three copy
   files and the captures were not changed.
7. Re-read the updated `RECORD.md` sections against the files and the reviewed
   `sweep2/t1_tasl/g5_relcopy.py` / `g5_tasl.check_g1b_copy` / `run_copies` source.

## Fixes verified

### R1 — B1 resolved: `ar/runs.jsonl` is now committed

`git cat-file -e HEAD:docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl` succeeds;
`git ls-tree` shows the file at 320610 bytes. Its sha256 is
`e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b`, and `cmp` against the assembled
source `/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/runs.jsonl` reports no
difference. `sha256sum -c SHA256SUMS` in the re-checked worktree now reports **all 11 entries OK**
(exit 0), including `./ar/runs.jsonl` and `./RECORD.md`.

### R2 — m1 resolved: sealed `SHA256SUMS` count is 2/2

`RECORD.md` now says the sealed check passed `2/2: out.tar, job_record.json` and that the receipt is
checked separately. The sealed `SHA256SUMS` indeed has exactly those two entries, and
`sha256sum -c` checks 2/2; the receipt (sha256
`c76774c607b146ed49005e7f46111338c1b82d6fb7d4ce1e544faebe3fda56f8`) is bound by
`job_record_sha256` `d4d080185cb3608a457cf0ebd605c486880fb83446c851909fb85b01cbfca77c`.

### R3 — m2 resolved: copy stdout is byte-identical to `COPY_RECORD.json`

`RECORD.md` now says the step stdout is byte-identical to `COPY_RECORD.json`. `cmp` confirms it:
`ar/COPY_RECORD.json` and `captures/copy_stdout_json.txt` are the same 2794-byte file, both sha256
`643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92`.

### R4 — `SHA256SUMS` refresh is correct

`a86c9aa9` changes only the `./RECORD.md` line to the new record's sha256
`1d2cab29c06c05f0bc2dedd9d82586889fc09f71aa1b2178a7a121ae0f324dc7`. All 11 entries now match, so
the earlier dangling `./ar/runs.jsonl` line is resolved and the record hash is current.

### R5 — no new error; fix scope is exactly the intended three files

`git diff --name-status 3c30df92..a86c9aa9` lists only:
`M docs/r1/reports/g5_rel_t1_g1b_20261201/RECORD.md`,
`M docs/r1/reports/g5_rel_t1_g1b_20261201/SHA256SUMS`,
`A docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl`.
`ar/summary.json`, `ar/ASSEMBLY.json`, `ar/COPY_RECORD.json` and every `captures/*` file are unchanged
and retain their earlier hashes. The only edits to `RECORD.md` are the two minor corrections (2/2 and
byte-identical stdout); the copy evidence text is otherwise unchanged.

## Copy, binding, D21 and seeds (re-verified)

| Path | sha256 |
|---|---|
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/summary.json` | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/ASSEMBLY.json` | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl` | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/COPY_RECORD.json` | `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/RECORD.md` | `1d2cab29c06c05f0bc2dedd9d82586889fc09f71aa1b2178a7a121ae0f324dc7` |
| `docs/r1/reports/g5_rel_t1_g1b_20261201/SHA256SUMS` | `283fa3fd2c3691d4587733ab9cb5f04aa5202f77b103f4693e86ed864b7dd93a` |

The three copy files are byte-identical to the assembled source: `summary.json` (`186c51e1…`),
`ASSEMBLY.json` (`a2d26e1e…`), `runs.jsonl` (`e423c861…`). The binding is checkable and sound:
`summary.assembly_sha256` `a2d26e1e…` equals sha256(`ASSEMBLY.json`), whose `runs_sha256` `e423c861…`
equals sha256(`runs.jsonl`). `g5_tasl.run_copies` on the re-checked worktree returns the four D6 A
fields with no STOP. `COPY_RECORD.json` is unchanged: schema `g5_rel_t1_g1b_copy/1`, kind `ar`, run
`g1b-ar-tasl-20261122-a`, node `autoresearch_fixedtokens`, the correct sealed summary/assembly/runs
paths and the three copy paths/hashes, `qualifies_D21`/`d21_verdict` false/`does_not_qualify`, the
`noise_floor_copy`/`g1b_sealed_summary` completion lines and the `noise_floor.ar.*` fields.

`runs.jsonl` has 460 rows, all `node` = `autoresearch_fixedtokens`, 460 `success: true` with
`failure: null`; train seeds are 1001–1030 and 3001–3030, split seeds 2001–2030 and 3001–3030; no
`*_seed` lies in the audit block 7001–7010; and a scan for label/evaluation/test fields finds none.
The D21 verdict is unchanged and correct: `qualifies_D21: false`, `mean_p_wrong_material`
`0.05798512674928419` (`< 0.10`), with `seeds_per_condition_is_30`, `material_edits_ge_2` (`n_material`
4) and `sigma_joint_gt_0` true. This is a verdict, not a STOP.

## Sealed source and its seal

The original sealed attempt is
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/g1b-ar-tasl-20261122-a/autoresearch_fixedtokens/attempt-1`.
Its `SHA256SUMS` sha256 is
`5df2876e93337623b9768fd07abc6697e358b4bf329cc96832969e6df20c66e3` (two entries: `out.tar`
`3619361ed14ff86fe5a86436aeecfba4ec4f1820b77e3a020486a5c7457f4e7c` and `job_record.json`
`d4d080185cb3608a457cf0ebd605c486880fb83446c851909fb85b01cbfca77c`, both OK); its
`SEAL_RECEIPT.json` sha256 is
`c76774c607b146ed49005e7f46111338c1b82d6fb7d4ce1e544faebe3fda56f8` and names run
`g1b-ar-tasl-20261122-a`, node `autoresearch_fixedtokens`, host `TASL-2`, attempt 1, `stop: null`,
`stop_class: null`, `sealed_utc` `2026-11-24T04:56:35Z` and the matching `job_record_sha256`. The
assembled source under the G5-AR sealed root is
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/`: `summary.json`
`186c51e1…`, `ASSEMBLY.json` `a2d26e1e…`, `runs.jsonl` `e423c861…`, `edits.json` `79e4db39…`. The
sealed attempt retains its 23 November mtimes; the assembly did not modify it.

## Required naming paragraph

The AR summary copy is `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/summary.json`, sha256
`186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613`, byte-identical to the assembled
sealed-root source
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/summary.json` (same sha256),
which was assembled from the sealed attempt
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/g1b-ar-tasl-20261122-a/autoresearch_fixedtokens/attempt-1`
(`SHA256SUMS` `5df2876e…`, receipt `c76774c6…`, job record `d4d08018…`, `out.tar` `3619361e…`).
Beside it are the `ASSEMBLY.json` copy
`docs/r1/reports/g5_rel_t1_g1b_20261201/ar/ASSEMBLY.json` sha256
`a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3`, and the `runs.jsonl` copy
`docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl` sha256
`e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` (both byte-identical to the
assembled source). The record is `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/COPY_RECORD.json`, sha256
`643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92`.

## Findings

- **B1 — resolved.** The missing `ar/runs.jsonl` is now committed at the required path with the
  required sha256, and `SHA256SUMS` verifies 11/11.
- **m1, m2 — resolved.** The sealed-check count is 2/2 and the stdout is byte-identical to
  `COPY_RECORD.json`, as documented.
- **No blocking and no minor finding remains.** The copy, assembly, binding, D21 verdict, row count,
  audit-seed exclusion and label absence all verify.
- **n1 (note, unchanged).** The card's `crosscheck_gate.json` does not apply to `kind: ar`; the
  reviewed `g5_relcopy.py` requires/writes it only for `seven`, and the record's premise correction
  is correct.
- **n2 (note, unchanged).** Assembling and summarising the sealed attempt was necessary and is
  consistent with `g1b_tasl.py` and the seven-node staged-directory precedent; the sealed attempt was
  not modified.
- **n3 (note, documentation only).** `RECORD.md` §4 still says the review is on branch
  `compute-20261201-06-ar-relcopy-review`; this accepted re-check is on
  `compute-20261201-06-ar-relcopy-review-r2`. The canonical review file path is unchanged, so the
  G5-ARPEND A record should cite the review file path rather than the branch name. This is not a
  defect in the copy.

## Verdict

Verdict: ACCEPTED

FINAL VERDICT: ACCEPTED @ a86c9aa9f5ef05b713704f8418cba545088b43ce
