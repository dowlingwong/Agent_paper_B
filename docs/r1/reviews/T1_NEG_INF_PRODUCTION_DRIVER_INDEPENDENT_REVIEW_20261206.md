# Independent tier-E review: T1 train/dev production driver under the signed `neg_inf` reading

Task: `local/20261206-08` (card `tasks/local/20261206-08-t1-neg-inf-production-package.md` on `coord/coordinator`)
Candidate: branch `local-20261206-08-t1-neg-inf-production-package`, tip `57f763ebcca681d9d0606d64a8daf3d42d5eab7f`
(package bytes from `54fb1058c`; the tip only adds the first review and its verification logs)
Candidate base: `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`. Published `main` at review time: `f43b8e6b7a11` (one PLAN-only commit ahead; merge is clean).
Reviewer: independent Claude tier-E session, scratch clone only. No host access, no seal or release storage, no production paths.

## Reviewed bytes

| File | SHA-256 |
|---|---|
| `docs/r1/proposals/t1_traindev_neg_inf_production_20261206/run.sh` | `733c7e088e63e07bd0c69a3b9ceb705971df71d117baaac839fa6e622d2dc5c8` |
| `.../check.py` | `671448ede187cb9980c1105273f6133f804d3a552658353f24cfd5aec212cfc4` |
| `.../inputs.sha256` | `f3c3777153552cc369e7f40db4f4a4582dcf7de54094bb075df9ffcfaa89c5e1` |
| `.../README.md` | `bab91ce0a20086241a6a7db022d36997c1d550aa0d1960e1cf1231104ac8e4ed` |

These bytes match the first review's table. `verification/MANIFEST.sha256` checks clean (11/11). The `*.log` captures are ignored by `.gitignore:3` and were committed with a force-add.

## What I checked and how

1. **Static review.** I read `run.sh`, `check.py`, `README.md` and `inputs.sha256` against these sources:
   - the signed package `T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md`, which still has sha256 `13badbba…` on the candidate and on the simulated merge;
   - the node-spec fix delta and the neg_inf `RELEASE_DELTA.md`, `SPEC.md` and `authority.py`;
   - the accepted coverage record `docs/r1/reports/g5_p11_c15_neg_inf_20261206/`, whose `candidate-code.sha256` is `9566935e…bd5a34` and byte-equal to the proposal copy;
   - the signed amendment (`6c7c2156…`);
   - PLAN §10 "4 December 2026 (a)" and "6 December 2026 (b)";
   - both earlier STOP records, and the code paths the driver reaches: `g5_seal.sealed_run`/`SealedTree.log`, `g5_assemble.node_spec_preflight`/`_readings_amendment`/`_combine_runs`/`verify_evidence`, `release.release`/`release_row`, and `release_checks.g5_integrity`.
2. **`bash -n`.** Passes. shellcheck is not installed on this Mac.
3. **Inert `--preflight`, exactly as written.** I ran it on fresh clones of a local mirror whose `main` was (a) the candidate tip and (b) a simulated merge of the candidate into current `main` `f43b8e6b` (`e0c983dd`, the realistic production shape).
   - Interpreter: Anaconda Python 3.11.5.
   - Node-spec blobs came from a scratch object store with the two signed G.5 commits `cbf7a003` (main) and `d2ce4701` (Titanic). I built it from `~/.paperb-coordinator/harness9b` (read-only) and the public harness remote.
   - Both runs gave `METADATA_PREFLIGHT=PASS`: authority cell `70bc8238…`, reader cell `bf62e64d…`, train/dev row `554cb59a…`, 8/8 canonical node-spec PASS. Log sha256 for (b): `5b0f3bfa40bef214bc7d212cb2ce839299cffe0b90786f218800f3d0e6ed496c`.
   - The tree stayed clean after each run, with no `__pycache__`.
4. **Inert end-to-end `--run` with stubs.** On top of (b), one simulation commit changed only two lines: `BASE_DIR` became a scratch path, and the preflight call got the local harness. Everything else ran unchanged:
   - the README's handoff block, with only the clone URL pointed at the mirror;
   - `hostname`/`id` stubs returning `TASL-2`/`dowling`;
   - an interpreter wrapper. It reports `Python 3.12.16` for `-V`, sends `check.py readers` to a scratch seal root (by patching `g5_seal.sealed_run`), and replaces only the `assemble` and `r1.c3.release` bodies. Those stubs append access-log lines and write receipt and build files shaped like `release.py`'s and `g5_assemble`'s output.

   Results:
   - **ok**: `DRIVER_EXIT=0`. Main-log readers went before 2 lines → after 4. Titanic log absent, so `exists:false` was recorded. `summary.json` has binding metadata, split totals `{train,dev,test}`, and no `label_kinds` or values. The checkout stayed clean.
   - **assembly fails**: rc and status 2, `readers-after` captured, no summary.
   - **release fails**: rc 3, `readers-after` captured.
   - **receipt claims 1 evaluation row**: rc 1, `STOP: unexpected released label or evaluation counts`, empty summary.
   - **readers-before fails**: exit 1 before assembly, with no after-capture. My first stub had a bug, and it exercised this path.
   - **Existing attempt directory**: `STOP: attempt directory already exists or could not be created`. The README's own `test ! -e "$driver"` refuses even earlier.
   - **Wrong `PUBLISHED`**: the README's HEAD test refuses before `run.sh`.
5. **Negative preflight probes.** Each one is a commit on the simulated published `main`, run through `--preflight`. All refuse:
   - new file under `r1/c3/train/`;
   - edit to `qwen4_pilot.py` (REVIEW_BASE diff);
   - one byte appended to the signed package (`inputs.sha256` FAILED);
   - reader cell reworded (`STOP: exact sealed-reader authority required`);
   - S8 amendment row deleted (`STOP: G.5 readings amendment requires one author row…`, raised from `authority.py`);
   - `R1-T1-LABELS-TEST-RELEASE` row inside §10 (`STOP: … T1 test-release row to be absent`);
   - C15 `RELEASE_DELTA.md` changed (ACCEPTED_TIP diff);
   - `g5_seal.py` changed (candidate manifest FAILED);
   - `main` advanced after clone (`HEAD ≠ origin/main` after `git fetch origin main`);
   - untracked canary (porcelain non-empty).

   A test-release row appended *after* §10 is not an author row and correctly does not trigger.

## Findings against the six review points

1. **Preflight order and fail-closed behaviour: PASS.** The order is:
   1. `git fetch`; HEAD = origin/main = card pin; clean tree including untracked files.
   2. Ancestry of REVIEW_BASE, FIX_BASE `7adb9b4b0a41…` and ACCEPTED_TIP `16edac36…`.
   3. C15 directory byte-equal to ACCEPTED_TIP; accepted record manifest digest `9566935e…`; `cmp` with the proposal copy; all nine candidate hashes. The old `8f36c16d`/`ba44d787` manifests are not referenced anywhere.
   4. `inputs.sha256` (21 inputs, including `13badbba…`, `6c7c2156…`, tails `edcd696a…`, split, notes and specs).
   5. Qwen4/Kev modules equal to REVIEW_BASE; executable diff against FIX_BASE over the C15 SPEC path set with the five spec exclusions.
   6. `authority.py FIX_BASE ACCEPTED_TIP`.
   7. `check.py preflight`: D8 → reader cell `bf62e64d…` → `release_row("T1","traindev",writing=True)` with `554cb59a…`, split v2, no test release, tail amendment, closed 8-node roster → seven-copy → `bind_readings` = `neg_inf` with amendment `6c7c2156…` → Titanic addendum binding and noise → 8/8 canonical node-spec → import sources.
   8. CLI `--help`.

   All of this runs before any reader-log capture or assembly. The REVIEW_BASE carve-out narrows `SPEC.md:34-36`, and I find it justified: only their own tests import the two modules (grep), and the exact bytes are still pinned (see N5).
2. **Fresh private paths, no resume: PASS.** The checkout and attempt directory are both new (`…-20261206-neg-inf-a1`) and distinct from the 4 Dec and 5 Dec attempts. Both use `umask 077` and `mkdir -m 700`. `mkdir` refuses an existing attempt, `release` refuses an existing `out` or `.partial`, and `T1_RELEASE_WORK` is set and exported before use (`run.sh:85`). This is the 5 Dec a1 lesson.
3. **Real reader log: PASS.** `check.py readers` fingerprints `Path(worker.sealed_root)/run_id/ACCESS_LOG.jsonl`, the same file `SealedTree.log` appends to. With the published spec, that resolves to `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` and `…/sealed_g5/c3_t1_labels_20261128_addendum_1/ACCESS_LOG.jsonl`. It records sha256, bytes and line count, or `exists:false`. It does not use `runs/…/_access_log.jsonl`. The after-capture runs from the EXIT trap on success and on failure (see M2 and M3).
4. **Sanitized outputs: PASS.** Only `DRIVER_EXIT` reaches stdout. Assembly, release and receipt output stays under the private attempt directory. `release.py` prints `label_kinds` with test kinds, but only into the private `release.log`. `summary.json` contains:
   - binding metadata;
   - the receipt, build and completion hashes;
   - the output label-block hash;
   - aggregate split sizes, which the reader cell permits.

   It contains no test labels, evaluation values, per-split label-kind counts or STOP text. `check.py receipt` requires 0 evaluation rows, exactly `{RECEIPT.json, label_block.traindev.jsonl}`, released rows = train + dev, a verified completion and build, the 8-node roster, a Titanic-only addendum, `neg_inf` with amendment `6c7c2156…`, and no `extra_tasks`. I checked these field shapes against `release.py:760-770`, `release_checks.py:154` and `g5_assemble.py:803-829`.
5. **Force-add: PARTIAL.** The package's own ignored logs are force-added and the manifest verifies. The production record's publish list is generic in the README (M5).
6. **Shell: PASS with minors.** It has `set -euo pipefail`, no unset-variable path (the full `--run` path executed under `set -u`), consistent quoting, and an EXIT trap that records `rc`. M3 and M4 are minor.

## BLOCKING

None.

## MAJOR

None.

## MINOR

- **M1. Any trivial preflight refusal uses up the only reviewed attempt** (`run.sh:82-89` with `run.sh:110`; `README.md:48-58`). The attempt directory is created before the preflight, and the `a1` paths are hard-coded in the reviewed bytes. So *any* preflight refusal needs a new package revision and review. These all refuse in my probes:
  - `main` moves between the card's pin and the run;
  - a merge touches `r1/c3/**`, `sweep2/{t1_tasl,g1b,g4}`, `s2_c2_lib.py` or the four guarded tests (for example ongoing Qwen4/Kev/Exp3 work);
  - a later edit to `qwen4_pilot.py` or `kev_distill_pilot.py`.

  None of these reads the seal, but each wastes the attempt. Separately, a failed README `test HEAD = PUBLISHED` leaves the clone at the fixed checkout path.

  Conditions for the Compute card, which need no change to the package bytes:
  - (a) Freeze merges to `main` from the card's `PUBLISHED` pin until the run ends.
  - (b) In the fresh checkout, first run `bash docs/r1/proposals/t1_traindev_neg_inf_production_20261206/run.sh --preflight "$checkout" "$PY" ""`. The empty harness argument selects the production harness paths. I verified it has no side effects: no attempt directory, no seal access, and the tree stays clean. Run `--run` only after it prints `METADATA_PREFLIGHT=PASS`.
  - (c) State that a clean, unused clone left by a failed README pin check may be removed and re-cloned.
- **M2. No reader-log snapshot on a preflight STOP, and the snapshot does not name its file** (`run.sh:113-115`; `check.py:82-93`; `README.md:63-66`). `readers-before.json` is captured only after the preflight. On a preflight STOP there is no snapshot, yet the README asks to "Confirm readers-before.json and readers-after.json". The JSON is keyed by `run_id` and leaves out the file path. Records have cited the wrong log twice already. The card should require the record to name both absolute paths listed above. On a preflight STOP, it should require `"$PY" -B …/check.py readers` (metadata only) run from the checkout and reported as the post-STOP state.
- **M3. Exit trap on a signal** (`run.sh:92-102`). On SIGHUP or SIGTERM, the Mac's bash 3.2 ran `finish` with `$?` = 0, so it would write `DRIVER_EXIT=0`. A foreground Python child can also keep running orphaned while `readers-after` is taken. I did not verify the behaviour of bash 5 on TASL-2. In addition, `run.sh:96` replaces the original non-zero rc with 1 if the after-capture fails. On the card:
  - Never infer success from `status.txt` alone. Success needs a non-empty `summary.json`, an empty `receipt.stderr`, and `DRIVER_EXIT=0`.
  - Run the driver detached with `nohup`/`tmux`.
  - If the session is killed, wait for all child processes to finish, then take a fresh `check.py readers` snapshot.

  A future revision should add `trap 'exit 129' HUP; trap 'exit 130' INT; trap 'exit 143' TERM`.
- **M4. Silent preflight refusals** (`run.sh:26-44`). Failing `test` and `git diff --exit-code` lines exit under `set -e` without a STOP message. `preflight.log` simply ends, so a STOP record would have to infer which check failed. The moved-main and dirty-tree probes confirm this. If a refusal happens, Compute can rerun `bash -x run.sh --preflight "$checkout" "$PY" ""` in the same checkout, which has no side effects, to name the check. A future revision should add `|| stop '…'` to each check.
- **M5. Production publish set not listed** (`README.md:67-73`). The README says to force-add ignored captures, but it does not list them. Given the history, the card should list them:
  - publish `status.txt`, `readers-before.json`, `readers-after.json`, `summary.json`, and the sha256 of each private file (`preflight.log`, `assembly.log`, `release.log`, `RECEIPT.json`, `label_block.traindev.jsonl`) plus the sanitized record;
  - keep raw `preflight.log` private unless reviewed;
  - `git add -f` every manifest entry;
  - verify `sha256sum -c MANIFEST.sha256` in a fresh clone of the pushed commit.

## NIT

- **N1** (`run.sh:44-52`). `r1/__init__.py` and `r1/harness.py` are imported on the release path (measured during preflight) but sit outside the FIX_BASE diff guard. This path set comes unchanged from the signed C15 SPEC and the 4 Dec package, so changing it needs the author.
- **N2** (`run.sh:105-111`). Unlike the 5 Dec a2 driver, the preflight log records neither `hostname`, `id -un` nor `nproc`. The host check is enforced but not logged. Compute should record them on the card.
- **N3** (`run.sh:5-7`). `PYTHONNOUSERSITE` is not set, so a user-site `.pth` could load code that `check_import_sources` does not cover. `CDPATH` is not unset. If it were set, `run.sh:62` could fail, but closed, at `run.sh:88` before the attempt directory exists.
- **N4** (`verification/reviewer-preflight.log`). It is byte-identical to `local-preflight.log` (same Mac environment, Python 3.12.8). That is consistent with deterministic output but shows little independence of environment.
- **N5** (`run.sh:40-52`, `README.md:22-25`). The REVIEW_BASE carve-out for the two development modules adapts the C15 SPEC command. It is not a pin change. The card should note it as a procedural adaptation, so the dispatch record lists it.

## Conclusion

Run as written on TASL-2 from a fresh clean clone of published `main`, the driver does these things:
- performs every required preflight in an order that is safe for the seal, and fails closed;
- binds the accepted `neg_inf` coverage manifest, the authority cell and the readings amendment;
- runs the canonical node-spec preflight before any seal read;
- uses fresh private paths;
- captures the real reader logs before and after;
- exposes only sanitized train/dev metadata.

I found nothing that would make it pass wrongly. The remaining risks are operational: a trivial refusal that uses up the hard-coded attempt, signal handling, diagnosability and the publish list. The Compute card conditions in M1–M5 cover them without changing the package bytes. The signed package stays byte-identical (`13badbba…`).

FINAL VERDICT: ACCEPTED WITH MINORS @ 57f763ebcca681d9d0606d64a8daf3d42d5eab7f
