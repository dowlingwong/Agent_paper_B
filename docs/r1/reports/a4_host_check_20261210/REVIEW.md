# Independent review — A4 host check, item 10 (final tip)

**Reviewer independence.** I am an independent tier-E reviewer (`a4review2`). I did not
write `RECORD.md`, the five capture files, or any of the reviewed commits. I worked
read-only in a fresh worktree
(`.worktrees/a4-host-check-review-final-20261210`, created from `git fetch origin` and
`origin/compute-20261210-a4-host-check`); I used no SSH, contacted no host, and started no
job. The only file I added is this `REVIEW.md`. The earlier untracked review in the
author's worktree was not used as evidence: every check below was run independently.

**Reviewed tip.** `b298f7ea8faec50893fe335e5ce4c38cd48beabb` on
`compute-20261210-a4-host-check` (three commits: `fd7a80d4d`, `8bd527cfa`, `b298f7ea8`).
**Base.** `346562a0ab2d632ec1134f906b848732b2ada9e6` (= `origin/main` at branch creation;
`origin/main` has since advanced to `f09d73f19`, which changes only `docs/r1/PLAN.md` and
`docs/r1/authorizations/hpo_ref_20261210.md`, so the authorities used below are unchanged).
**Date.** 2026-12-10 (UTC). **Scope.** `git diff --name-status 346562a..HEAD` adds exactly
the record and its five captures; the reviewed tree was clean apart from this new file.
**Recheck tip (2026-12-10).** `c52e5c609f20ec61d981054cbc6907613200a28a`; see
"Recheck after M1–M4" below.

## Checks performed

| # | Check | Evidence | Result |
|---|---|---|---|
| 1 | Tip, base, branch and added-file scope | `git rev-parse HEAD` = `b298f7ea8…`; `git rev-list --count 346562a..HEAD` = 3; `git diff --name-status 346562a..HEAD` = six added files only. | PASS |
| 2 | Five capture hashes vs the record's table | Recomputed `shasum -a 256`: COMMANDS `086833b4…9e1c`, `gguf_meta.py` `ac850327…a264`, `gguf_metadata.json` `4c82c4ab…f5aa`, `pins.txt` `4000cfcd…5c76`, `receipts.txt` `f4dfee29…7839e`; all equal `RECORD.md:127-131`. | PASS |
| 3 | GGUF and server pins | `pins.txt:10-11` = `2959c1b0…01b75` and `1d01aca7…56609`; match `RECORD.md:36-37`. The GGUF hash is at `origin/main:r1/exam/registry.yaml:178` and `D3_PREDECLARATION_DRAFT_20261129_R7.md:101`; the server hash is at `D3_PREDECLARATION_DRAFT_20261129_R7.md:101`; both are also in the A4 draft's `## Draft launch bindings` (see finding M2). | PASS |
| 4 | Server version | `pins.txt:14` = `0.7.0-dev (build 11669, commit 620d2225c)`; matches `RECORD.md:38` and `D3_PREDECLARATION_DRAFT_20261129_R7.md:101`. | PASS |
| 5 | Template SHA-256 and GGUF header facts | `gguf_metadata.json:5,7,9,12,14` = 51 metadata entries, 833 tensors, 18,683 template bytes, SHA-256 `ae53464b…c6d4`, version 3; matches `RECORD.md:39,48-51` and `registry.yaml:146-147`. | PASS |
| 6 | Six feature/train-dev digests | `pins.txt:18-20,23-25` = g5 `e00dcaaa…4e88` / `08db6e05…99f2`; sweep1 `d0048567…cd1d5` / `6a6327a3…7b2a`; sweep2 `379b17ca…197d9` / `7487b627…fe82`; all equal `C3_ARMS_FROZEN_20261208.md:34-46` and `RECORD.md:59-61,75-77`. The frozen record file hashes to its cited `4818c70b…d178`. | PASS |
| 7 | Three receipt hashes and outputs | `receipts.txt:2-4` = g5 `aa65bceb…8604`, sweep1 `f06e37a9…65c1`, sweep2 `de95b218…2d9c`, equal to `C3_ARMS_FROZEN_20261208.md:34,39,44` and `RECORD.md:91-93`; `receipts.txt:8,10,12` `outputs["label_block.traindev.jsonl"]` equal the observed partition hashes at `pins.txt:23-25`. | PASS |
| 8 | Feature-table paths are the A3 env-lock copies | The paths at `RECORD.md:66-68` are exactly `env-lock-20261208b/a3_tables/{g5,sweep1,sweep2}` from `docs/r1/reports/d3b_env_lock_20261208/a3_reproduce_traindev.py:16-20`; that script records "no labels read" (`:1-7`). Their hashes match the P4 table pins at `docs/r1/proposals/trackp_p4_phase2_20261206/DATA_SPEC.json:11,21,33` (and `INPUTS.json:200,214` for g5/sweep2). | PASS |
| 9 | Label-block paths are the P4 phase-2 release blocks | `RECORD.md:82-84` sit under the `release_root` at `DATA_SPEC.json:7,16,28` (`/data1/zli538/paperb_p4_phase2_20261206/inputs/release`); the corresponding `receipt_sha256` values at `DATA_SPEC.json:6,15,27` equal `receipts.txt:2-4`. | PASS |
| 10 | `gguf_meta.py` is header/KV-only | The parser opens the GGUF `"rb"` (`:74`), reads magic/version/tensor-count/KV-count (`:75-80`), loops over `kv_count` metadata entries (`:83-90`), seeks over value bytes (`:52-70`), hashes only `tokenizer.chat_template` (`:98-105`), and prints JSON (`:108`). No tensor-info loop, tokenizer render, write, `subprocess`, or `os.system`. | PASS |
| 11 | No label row parsed/printed; no test/evaluation value read | `RECORD.md:95-97` states the label-block bytes were read only by `sha256sum` and "No label row was parsed, selected or printed"; `RECORD.md:137` states "No test label or evaluation value was read." `pins.txt`/`receipts.txt` contain hashes, stats and receipt digest fields only; no test/evaluation path appears in `COMMANDS.txt`. | PASS |
| 12 | No claim of run authorization | `RECORD.md:102-106` says it "does not authorize a run", does not validate the A4 executable/input manifest, and does not perform item 9 or item 12; `RECORD.md:143` says the A4 stage is unsigned and "no production or prediction run is authorized by this record." | PASS |
| 13 | F1–F4 status | F1 fixed at `RECORD.md:108-111` (feature tables = A3 env-lock; labels = P4 release). F2 fixed at `:21-24` (item-10 pins + six digests, not "every" pin). F3 addressed at `:28-32` but see M2/M3. F4 addressed by the qualified command-set wording at `:13-17`; residual M4. | PASS with residual minors |
| 14 | F5–F8 status | F5 fixed at `:22-24` (`--jinja` consumption left to item 9). F6 fixed at `:137`. F7 attempted at `captures/COMMANDS.txt:39-53`; see M1. F8 fixed at `:96-98` (proposal tables + `r1/c3/arms_freeze.py` repository fact). | PASS with M1 |
| 15 | A4 draft authority | The A4 draft on `origin/writer-20261210-04-a4-draft-recheck` (`..._20261210.md:49-51`) contains the same GGUF/server pins. The record's cited `..._20261208.md` is absent from the reviewed tip and `origin/main` (see M2). | MINOR |

## Findings

### M1 — `COMMANDS.txt` is not literally the exact command set it claims to be

`RECORD.md:121` calls `captures/COMMANDS.txt` "exact command lines (the receipt section
is the three-source loop actually run)". Two problems:

1. **The receipt snippet does not execute as written.** `COMMANDS.txt:50` embeds
   `(\"inputs\",\"outputs\",\"schema\")` inside a single-quoted Python `-c` string. The
   backslashes are literal there, so the snippet fails with
   `SyntaxError: unexpected character after line continuation character`. The actual
   command must have used unescaped quotes; as transcribed, it cannot have produced
   `receipts.txt`.
2. **The pins command is likewise not the capture command.** `COMMANDS.txt:10-31` has no
   redirection or `tee` to `captures/pins.txt`, and it omits the `echo "=== … ==="`
   section headers that appear in `pins.txt:5,8,13,17,22`; `COMMANDS.txt:34` only says
   "Output: `captures/pins.txt`". The shown command would print to stdout and would not
   reproduce the captured bytes.

This is a documentation/provenance error, not a data error: the raw captures are
internally consistent, and every captured value matches the repository authorities
(checks 2–9). It should be corrected before the record is used as a binding.

### M2 — The A4 draft citation is not present in the reviewed tree or on `origin/main`

`RECORD.md:28-29` cites
`docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261208.md`. That path is
not in the reviewed tip (`git ls-tree -r HEAD` returns no `A4_PREDICT` file) and is not on
`origin/main`. The current draft is
`..._20261210.md` on `origin/writer-20261210-04-a4-draft-recheck`, `## Draft launch
bindings` at line 51; the `_20261208` variant exists only on side branches
(`origin/review-20261210-a4-drafts-claude:28`,
`origin/local-20261208-03-a4-staged-drafts:28`). The GGUF/server hashes are identical in
both variants, so the PASS values are unaffected, but the citation is not traceable from
the reviewed tree. F3 is therefore only partially fixed.

### M3 — `gemma4_31b.runtime` is not the Ada host path

`RECORD.md:31` adds "also `gemma4_31b.runtime`: GGUF path" to the provenance sentence.
That registry field (`r1/exam/registry.yaml:186`) is
`/home/dowling/exam-x/models/gemma4_31b/google_gemma-4-31B-it-Q4_K_M.gguf`, not the Ada
path recorded at `RECORD.md:45`. The GGUF hash is the `quant_source.sha256` field at
`registry.yaml:178`. The parenthetical should cite the hash field, or say explicitly that
the runtime path is the registry path and the host path is the one captured.

### M4 — Negative host-state claims remain author-attested (F4 residual)

`RECORD.md:13-17` now describes what the command set does ("acquires no lease, submits no
job, signals no process and writes nothing") rather than asserting an unobserved host
state; that is the right qualification and is supported by `COMMANDS.txt`. The remaining
sentence "The host check needs no card and uses no GPU" is still an inference from the
command set, and there is no raw lease/process/GPU snapshot. Low risk, but not captured.

### Nits

- `RECORD.md:109` says the env-lock "script reads tables only". The script also reads the
  frozen A3 booster/calibration/predictions (`a3_reproduce_traindev.py:3-7`); the accurate
  claim is "no labels read".
- `RECORD.md:15` says the command set "writes nothing", while `COMMANDS.txt:39` redirects
  the remote output to a local `captures/receipts.txt`. The intended meaning is "no host
  writes"; the sentence is global.
- `RECORD.md:121` calls the receipt section "actually run" although its embedded Python is
  broken (M1).

## Non-findings checked

- The sweep1 receipt's `inputs.proposals_sha256` `b713c423…` differs from the feature-table
  pin `d0048567…` (`receipts.txt:10` vs `pins.txt:19`). This is expected: the receipt
  records the sealed v2 table, while `arms.A3.inputs.sweep1.table_proposals_sha256` is the
  arms v3 table; the record does not equate them.
- The receipts' `inputs.label_block_sha256` (full blocks `1e7b7b71…`, `cdae9c3f…`,
  `9ab3cb26…`) differ from the observed `traindev_partition_sha256` values; this is the
  expected full-block vs partition distinction. The record correctly cites the receipt
  `outputs` field.
- `-0800` in `pins.txt:6-7` is host-local Pacific time; it is not a CET inconsistency.
- `origin/main` has advanced past the base; the cited base `346562a` is the correct
  branch base, and `origin/coord/coordinator` `db36cd57a` exists and is an ancestor of
  the current coordinator tip.
- `RECORD.md:3-4` abbreviates the task heading ("item 9 when Local's runner exists" is
  omitted); the record immediately says item 9 is out of scope, so this is abbreviation,
  not a misstatement.

## Conclusion

The central PASS is independently supported. The GGUF, server binary, version, embedded
template, all six feature/train-dev digests and all three receipt hashes verify against
the frozen record, the registry, the rev 7 declaration and the captures; the five capture
hashes recompute exactly; the GGUF parser is header/KV-only and does not read tensor data,
render a prompt, write, or spawn a process; and the record contains the required
no-label-row/no-test-value wording and expressly disclaims run authorization. F1, F2, F5,
F6 and F8 are fixed; F3 is only partially fixed (M2/M3); F4 is qualified (M4); F7's
rewrite is present but not executable as written (M1). No blocking defect was found; the
remaining issues are provenance/documentation/wording minors.

Prior verdict at b298f7e: ACCEPTED WITH MINORS (superseded by the recheck below).

## Recheck after M1–M4

**Recheck tip.** `c52e5c609f20ec61d981054cbc6907613200a28a` on
`compute-20261210-a4-host-check`, one commit after
`b298f7ea8faec50893fe335e5ce4c38cd48beabb`; base unchanged
`346562a0ab2d632ec1134f906b848732b2ada9e6`. **Date.** 2026-12-10 (UTC). I used a
separate read-only worktree at `c52e5c609`; no SSH, no host access, no jobs. Only
`RECORD.md` and `captures/COMMANDS.txt` changed between the two tips
(`git diff --name-status b298f7e..c52e5c609`); the other four captures are byte-unchanged.

| Check | Evidence | Result |
|---|---|---|
| Diff scope and new COMMANDS hash | `git diff --stat b298f7e..c52e5c609` = `RECORD.md` 26 lines changed, `COMMANDS.txt` 35 lines; no other file. Recomputed `shasum -a 256 captures/COMMANDS.txt` = `87765488cef95fc3c832968689bf0751fccde7fd7af6165be45ae4d8d2bf7d49`, exactly `RECORD.md:131`; the other four capture hashes are unchanged and still match `RECORD.md:132-135`. | PASS |
| M1 — receipt section executable | `bash -n` passes for both the pins block (`COMMANDS.txt:16-48`) and the receipt block (`:56-78`). The receipt Python is now a real heredoc (`:67-76`), with no `\"` escapes; run against a mock receipt tree it printed `{"inputs": …, "outputs": …, "schema": …}` exactly in the sorted form used by `receipts.txt`. The committed `receipts.txt` hash is unchanged (`f4dfee29…`). The pins block now carries its own headings, `stat`/`sha256sum` commands and the note that re-running changes timestamps (`:6-9`); the record calls it a transcript, not "exact command lines" (`RECORD.md:125`). | PASS |
| M2 — A4 draft provenance | No `_20261208.md` citation remains in the directory. `RECORD.md:28-35` cites the published `origin/main` fields `gemma4_31b.quant_source.sha256` (`registry.yaml:178`), `gemma4_31b.chat_template_source.sha256` (`registry.yaml:146-147`) and `D3_PREDECLARATION_DRAFT_20261129_R7.md:101`; it cites the `_20261210.md` A4 draft on `origin/writer-20261210-04-a4-draft-recheck`, whose `## Draft launch bindings` (`:49-51`) restates the same GGUF/server pins. | PASS |
| M3 — registry path | `RECORD.md:28-35` names `quant_source.sha256` for the GGUF hash and explicitly says the registry's `gemma4_31b.runtime.model_path` (`registry.yaml:186`, `/home/dowling/exam-x/...`) is the Track X host path, not the captured Ada path (`RECORD.md:48`). | PASS |
| M4 — negative host claims | The old "needs no card / uses no GPU" assertion is gone. `RECORD.md:13-17` says the command set acquires no lease, submits no job, signals no process and writes nothing on the host, and that no command starts a server, takes a card or runs GPU work; no lease or GPU state is claimed. This is supported by `COMMANDS.txt`. | PASS |
| Nits 1–3 | `RECORD.md:111-113` now says the env-lock script reads tables and the frozen A3 booster/calibration/predictions and records no labels read; `:15` says "writes nothing on the host"; `:125` calls `COMMANDS.txt` a "read-only command transcript". | PASS |
| No new issue | The PASS values, the other four captures, `gguf_meta.py`, the label/test/evaluation wording and the no-run-authorization statement are unchanged from the previously reviewed tip. The only new text is the provenance/host-claim wording and the COMMANDS transcript; no new path, data claim or authorization claim was introduced. | PASS |

The M1–M4 findings and the three nits are closed. The receipt section is executable and
its output form matches the committed capture; the pins section is now honestly described
as a transcript with a timestamp caveat; the citations point at published `origin/main`
fields and the actual `_20261210` draft; and the host-state paragraph no longer asserts
unobserved card/GPU state. No remaining blocker was found.

FINAL VERDICT: ACCEPTED @ c52e5c609f20ec61d981054cbc6907613200a28a
