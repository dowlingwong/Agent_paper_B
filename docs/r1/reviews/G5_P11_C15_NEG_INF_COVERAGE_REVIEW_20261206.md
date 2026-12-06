# G.5 P11 C15 `neg_inf` synthetic re-coverage: independent tier-E coverage review

**Candidate.** Branch `compute-20261206-06-c15-neg-inf`, tip `91523c9471ee1f6003be2d375230d735f453eb69`. It has one
commit over published `main` `4921c787093b15c7d71f7942d995aeb95ee0f083`. That commit adds 15 files, all under
`docs/r1/reports/g5_p11_c15_neg_inf_20261206/`. No code, spec, PLAN or authorization file changes
(`git diff --name-status 4921c787 91523c94` outside the record directory is empty).

**Governing spec.** `docs/r1/proposals/g5_p11_c15_neg_inf_20261206/SPEC.md`, sha256
`ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203`. Its companions are `authority.py`, `synthetic.py`,
`candidate-code.sha256` and `RELEASE_DELTA.md`.

**Authority.** PLAN §10, table "6 December 2026 (b)" (PLAN.md:1892–1899 on `4921c787`):

- Row `R1-G5-S8-READINGS-AMENDMENT` binds the signed amendment
  `docs/r1/authorizations/T1_G5_READINGS_AMENDMENT_20261206.md`, sha256
  `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8`. I recomputed it at `4921c787` and at the
  candidate tip and it matches.
- Row `R1-G5-P11-C15-NEG-INF` binds the SPEC sha, ACCEPTED_TIP `16edac3650b379562ada02844f5d89e08bbe1a4f`, FIX_BASE
  `7adb9b4b0a4178486dbe833ee7b817ee0d94aa54`, candidate-code manifest
  `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` and RELEASE_DELTA
  `ab349a49695aea7deaee82a60882676635a0a75a7b102b2bf011ffb02a755031`. I recomputed every value at `4921c787` and
  each one matches.

**Method.** I worked only in a fresh scratch clone of `origin`. I checked the committed bytes and re-ran the whole SPEC
"Run after publication" block myself. The run used only generated fixtures and local CPU. I opened no real sealed
payload, credential, production seal or release storage.

## Verdict summary

The record matches the spec and the committed bytes. My independent rerun of the exact SPEC block exited `rc=0`. It
reproduces every verdict, roster, count and refusal in the committed `synthetic.json`, and every digest of a file whose
content does not depend on location:

- the amended-positive tables: primary `c6db331d…` with 96 divergent rows, and Forest Cover `da69dedd…` with 12;
- the label blocks and released train/dev label blocks;
- the prior-case `proposals.jsonl`;
- the refuse control: `STOP`, 70 generated-archive opens, 0 outputs;
- both raw-digest STOP messages.

The only digests that differ belong to files that embed absolute scratch paths, scratch Git commits or a UTC time
(see §5). I found no BLOCKING and no MAJOR issue. There are two MINOR issues:

1. The manifest lists `synthetic-lane.log`, which was not committed. This repeats the defect found in the previous C15
   record.
2. Some amended-positive claims in the record are not backed by any committed file. My rerun confirms them.

## 1. Procedure, publication and bindings

| Check | Result |
|---|---|
| `run-synthetic.sh` vs the SPEC fenced block | Same content, apart from two operator lines: `cd "$CHECKOUT"` (line 5) and the trailing `echo "C15_NEG_INF_DONE rc=0"`. Neither changes a SPEC step. See NIT-1 on "byte-for-byte" |
| `PUBLISHED` = `HEAD` = `origin/main` at run time | Recorded as `4921c787…` in `source-commits.txt` and `preflight-evidence.txt`. Published `main` later advanced to `90af5eba` (Paper C merge, 12:44:37Z). That merge touches none of PLAN.md, the package, `r1/`, `sweep2/` or `docs/r1/authorizations/` (checked with `git diff --stat 4921c787 90af5eba -- …`, empty). The SPEC fetches once, at its start, so the local `origin/main` ref that `authority.py` reads stayed `4921c787` |
| Ancestry (my run) | `7adb9b4b` and `16edac36` are ancestors of `4921c787` |
| `git diff --exit-code 16edac36 4921c787 -- <package>` | empty |
| `git diff --exit-code fa155bef 4921c787 -- <original>` / `0ab623f3 … -- <prior>` | empty / empty |
| `git diff --exit-code 7adb9b4b 4921c787 -- r1/c3 sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py <4 test paths>` | empty |
| `authority.py 7adb9b4b… 16edac36…` on published PLAN (my run, Python 3.11.5) | prints **`70bc8238be3bad3075cf48ab7f35dd80c6d0726c40b24778899b54091f865da4  R1-G5-P11-C15-NEG-INF`**, rc 0. My `author-decision.sha256` is byte-identical to the committed one (file sha `6cbecb72…c2cd`). The script also confirms the signed amendment binds (`campaign_divergent_delta_hat == "neg_inf"`, `amendment` present) and that the T1 test-release row is absent |
| Candidate-code manifest | `sha256sum -c` passes for all 9 files at `4921c787` and at the tip. The file sha is **`9566935e…bd5a34`**, equal to the PLAN row and the record |
| `package.sha256` (recomputed) | byte-identical to the committed file; file sha `e0d0f29a6f995887cbcdf04c437793e7af50c5bfbd7a4c4b0d02c3e28f71c472` |
| `published-PLAN.md` | byte-identical to `git show 4921c787:docs/r1/PLAN.md`, sha `55ab1d619e821372a89da3b8956286cb5b1c2e903c4ab8297e505af1a83c831c` |
| `source-commits.txt` | byte-identical to my run (`6cfbdb23…f8d56`) |
| `result.sha256` | `shasum -c` passes 10/10 from the tree; file sha **`c7f542fd03e4a173ab4050194feb64ca27d6ab8d1ab3a65f1dd116b6dc8f77e9`**, equal to the record and `MANIFEST.sha256` |
| Interpreter, dependencies, harness | `python.txt` CPython 3.12.8, `dependencies.sha256` `901b1379…35bc`, `harness.commit` `897d83c8…7274`. These attest Compute's environment, and the SPEC pins none of them. They equal the values in the previous C15 record |
| Task card | `compute/20261206-06` is issued in coordinator commit `eeffbe50f` |

## 2. Amended positive (`neg_inf`)

Evidence in `synthetic.py` (unchanged since `16edac36`):

- The generated world makes step 10 campaign-divergent on every instance (`divergent=(10,)`) and includes the Forest
  Cover sibling.
- The synthetic amendment and its matching `R1-G5-S8-READINGS-AMENDMENT` cell are committed to the private fixture repo,
  and its `origin/main` is updated to that commit (synthetic.py:45–57). Its wire line is exactly
  `A.READINGS_WIRE_LINE` = `proposal_json: delta_hat "-Infinity", missing_numeric_features null`, the same line as in
  the signed production amendment.
- For both the primary table and the sibling table, the script requires all of the following:
  - divergent rows only on the expected roster: the eight primary nodes, including `mlgym_titanic`, and Forest Cover
    for the sibling;
  - `delta_hat == "-Infinity"` as a JSON string, with a matching `audit` label;
  - strict JSON parsing that rejects any `NaN`/`Infinity` token;
  - `dataset.load_table` decoding the value to `float("-inf")`;
  - `build.readings.amendment.sha256` equal to the generated amendment.
- It then requires `R.release("test")` to raise `R1-T1-LABELS-TEST-RELEASE…absent`. The train/dev release must have
  `integrity.pass` and `evaluation_rows == 0`, must keep the divergent `:t010` labels for exactly the eight primary
  nodes, and must not admit the sibling.

Committed `synthetic.json` and my rerun agree on every one of these values:

| Item | Committed | My rerun |
|---|---|---|
| `neg_inf.verdict` | PASS | PASS |
| primary divergent / table sha | 96 / `c6db331ddb39…a347` | 96 / identical |
| Forest Cover divergent / table sha | 12 / `da69deddf910…9b7b` | 12 / identical |
| amendment sha | `df62ce23…7969` | `2babb000…45e2` (path-dependent; see §5) |

I inspected my rerun's generated outputs directly. They are scratch fixtures, not committed.

- `RECEIPT.json` has `integrity.pass: true`, check `g5_assemble.verify_evidence`, stage `traindev`.
- Counts are `label_rows` train 544, dev 272 (test 816 counted, not released), `released_label_rows` 816 and
  `evaluation_rows` 0.
- The released block has 816 rows. 48 of them are `:t010` divergent labels, half of the 96, because the test half is
  withheld.
- In `build.json` the readings amendment binds, and `campaign_divergent_delta_hat` is `neg_inf`.
- The eight-node primary build carries the two `student_t` tail-law bindings, at `mlab_*` and `mlgym_*`, with
  `t_scale: sd_matched`.
- Divergent rows are encoded as `"delta_hat": "-Infinity"`. Missing numeric features (`log_ratio`, `n_features`,
  `old_num`/`new_num`, …) are `null`. There are no bare non-finite tokens.

This satisfies SPEC "Amended positive" and checklist item 2.

## 3. Refuse control and raw-digest controls

- **Refuse control.** The same divergent world is used, with the original note and spec on `refuse` and no overlay
  published. `A.assemble` must raise `A.Stop` matching `signed refuse reading` (synthetic.py:34–36). The archive opens
  recorded by `P.recording()` (the audit-hook recorder) must be non-empty and must all lie under
  `scratch/synthetic-seals` (synthetic.py:37–40). `table`, `evidence` and `release` must not exist (synthetic.py:41–42).
  Committed: `STOP`, `generated_archive_opens: 70`, `outputs: 0`. My rerun gives the same values, and the `refuse/`
  scratch has no `table/`, `evidence/` or `release/` directory.
- **Raw-digest controls.** These are the carried-forward `prior.run_raw_digest_control`, unchanged since `0ab623f3` and
  accepted in `G5_P11_C15_RECOVERAGE_COVERAGE_REVIEW_20261205.md`. `mlab_cifar10` (main roster) and `mlgym_titanic`
  (addendum) each STOP with `STOP: <node>'s node spec at the G.5 commit is missing or differs from node_spec_sha256`,
  with `sealed_opens = access_logs = assembly_outputs = 0`. Committed and rerun agree.

## 4. Prior positive cases preserved

Both carried-forward cases (`primary`, `with_sibling`) give the same results, committed and rerun:

- the eight-node primary roster, including `mlgym_titanic`;
- refused nodes `autoresearch_fixedtokens`, `gc7rc_etth1` and `mlgym_metamaze`;
- test assembly and test release refused;
- label rows train 544, dev 272, test 816; released 816; evaluation rows 0;
- label kinds identical.

The content-addressed digests also match: `table/proposals.jsonl` `aab16419…fc75`, `evidence/label_block.jsonl`
`739dca71…eca` and `label_block.traindev.jsonl` `3bc81313…aa42`.

## 5. Rerun details and expected digest differences

The SPEC requires `origin/main == PUBLISHED`, but published `main` has since advanced, so I made a local bare mirror of
`origin` with `main` pinned to `4921c787` and cloned it. In that clone `HEAD == origin/main == 4921c787` and
`git status --porcelain --untracked-files=all` was empty. I then ran the extracted SPEC block unmodified. The settings
were:

- `PY=/Users/wongdowling/anaconda3/bin/python3.11` (3.11.5);
- `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b` @ `9bb416805175149eb87b71f28d77530572aa4bce`;
- a fresh absolute `OUT` in my session scratchpad, outside the checkout.

The run exited `rc=0` with empty `synthetic.stderr` and wall time about 18 minutes. My `result.sha256` verifies
internally (10/10). My files `synthetic.json` (`407f038d…d08a`) and `result.sha256` (`ee7d8751…1fa1`) differ from the
committed ones only where expected:

- `neg_inf.amendment_sha256` and `receipt_sha256` differ because the generated amendment binds the sha of the generated
  spec, and that spec embeds the absolute fixture `harness_dir` (`…/neg_inf/harness`). The receipt also carries the
  scratch commit `head`.
- The prior-case digests of `evidence_completion.json`, `build.json` and `RECEIPT.json` differ for the same reasons
  (paths, scratch commits, time). This is the same pattern as in the 5 Dec coverage review.
- `python.txt`, `dependencies.sha256` and `harness.commit` differ because they attest a different environment.

Every verdict, count, roster, refusal and content-addressed table and label digest is identical.

## 6. Manifests and tree hygiene

- `MANIFEST.sha256` lists 15 entries. 14 verify from the tree. **`synthetic-lane.log` (`a5687f6e…d4206`) is listed but
  not committed** (`git check-ignore -v` → `.gitignore:3:*.log`). See MINOR-1.
- `result.sha256` (10/10), `package.sha256` (6/6) and `candidate-code.sha256` (9/9) all verify from the tree.
- The commit touches only the 15 record files. `synthetic.json` holds only verdicts, counts and digests. No generated
  seal, label block, fixture repository or scratch path entered the tree. The merge with current `origin/main` is clean
  (`git merge-tree`).
- The record explicitly withholds release authority pending this review and says no rerun was started. I found no claim
  of production coverage.

## Findings

### BLOCKING
None.

### MAJOR
None.

### MINOR
- **MINOR-1: manifest-listed log not committed (a repeat).** `MANIFEST.sha256` line 13 lists `synthetic-lane.log`, but
  the file is not in the commit, so `shasum -c MANIFEST.sha256` fails on that line. The cause is the `*.log` ignore rule.
  The previous C15 record had the same defect (MINOR-1 of `G5_P11_C15_RECOVERAGE_COVERAGE_REVIEW_20261205.md`), fixed by
  force-add in `42ce4cf62`. The substance is unaffected: under `set -euo pipefail`, `result.sha256` exists only if every
  step succeeded, and my rerun reproduced `rc=0`. **Fix:** `git add -f synthetic-lane.log` in a follow-up commit (no
  amend, no force push), or drop it from the manifest.
- **MINOR-2: some amended-positive claims rest on no committed file.** EXECUTION_RECORD.md "Result" bullet 2 states that
  the amended train/dev release wrote 816 label rows (544/272) with zero evaluation rows, and that the eight-node build
  and both Student-t tail checks passed. The committed `synthetic.json` `neg_inf` block carries only the verdict,
  divergent counts, table digests and the receipt digest. The counts and tail laws come from scratch fixtures or the
  uncommitted log. `synthetic.py` does enforce `evaluation_rows == 0` and `integrity.pass` before it emits PASS, and my
  rerun's generated RECEIPT and build confirm every stated number. **Fix:** cite the source (for example, the log once
  committed), or note that these figures were read from the scratch RECEIPT.

### NIT
- **NIT-1.** EXECUTION_RECORD.md says the executed block is archived "byte-for-byte" as `run-synthetic.sh`. The archive
  adds `cd "$CHECKOUT"` and a final `echo` around the otherwise identical SPEC block. Say "the SPEC block plus an
  operator `cd` and completion echo".
- **NIT-2.** The record says divergent rows carry "`val_score` `-Infinity`". The table field is `delta_hat`, and
  `proposals.jsonl` has no `val_score` key.
- **NIT-3.** `preflight-evidence.txt` says "no later SPEC step reads origin/main". `authority.py` does read
  `origin/main:docs/r1/PLAN.md`, through `g1b_tasl._read_main`. It is harmless because the SPEC fetches once at the start,
  so the local ref stayed at `4921c787`, but the sentence should say "no later step fetches".
- **NIT-4.** The pins table gives the interpreter as `.venv/bin/python`. The SPEC asks for an absolute `PY`, so record the
  absolute path.

## Hashes recomputed by this review

| Item | SHA-256 |
|---|---|
| SPEC.md | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| candidate-code.sha256 (package) | `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` |
| RELEASE_DELTA.md | `ab349a49695aea7deaee82a60882676635a0a75a7b102b2bf011ffb02a755031` |
| T1_G5_READINGS_AMENDMENT_20261206.md | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| `authority.py` output (author-decision value) | `70bc8238be3bad3075cf48ab7f35dd80c6d0726c40b24778899b54091f865da4` |
| author-decision.sha256 (file) | `6cbecb72897f9fbae22aa277683c4abdce4d136855e81795116a09c52054c2cd` |
| package.sha256 (file) | `e0d0f29a6f995887cbcdf04c437793e7af50c5bfbd7a4c4b0d02c3e28f71c472` |
| published-PLAN.md | `55ab1d619e821372a89da3b8956286cb5b1c2e903c4ab8297e505af1a83c831c` |
| result.sha256 (committed file) | `c7f542fd03e4a173ab4050194feb64ca27d6ab8d1ab3a65f1dd116b6dc8f77e9` |
| synthetic.json (committed) | `0f44f3da8ee3138ab4e6cd782aa9ea2870bf3ea548ff37d5018f87ee038cfb20` |
| MANIFEST.sha256 (file) | `9a7c333c4e4e9fab91ce4ee90c45a43b8344e73b6a45e7fd8d02364f9f80468d` |
| run-synthetic.sh | `9dc266a88f49935f78f5c1b83c36d59f88e05bacfd7e91c202c0aad446d8535a` |
| EXECUTION_RECORD.md | `7e8251f494d852830706b9b45051cd6ed7209e32108d16366080e7526d17b97d` |

## Conclusion

The exact SPEC procedure ran at published `4921c787`, and every binding recomputes. The new results are:

- **amended positive (`neg_inf`): PASS**, 96 primary + 12 Forest Cover divergent rows, train/dev only, 0 evaluation
  rows, test release refused;
- **refuse control: STOP**, 0 outputs, reads confined to the generated seals.

The four carried-forward results also reproduce: both raw-digest controls STOP before any seal open, and both prior
positives PASS. My independent rerun reproduces every verdict and every location-independent digest. MINOR-1 and
MINOR-2 are record-hygiene fixes and do not affect coverage. Once accepted, the record supports the coordinator's next
step, the exact production package review, before any T1 train/dev rerun.

FINAL VERDICT: ACCEPTED WITH MINORS @ 91523c9471ee1f6003be2d375230d735f453eb69
