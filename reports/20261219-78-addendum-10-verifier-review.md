# local/20261219-78 add. 10 — SGD-DL pilot verifier/wrapper and four kill receipts: ACCEPT WITH MINORS

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-78` addendum 10 (tier 2; CPU synthetic only; no CIFAR data, GPU, pilot run, submission or launch), per card addendum 10 on `origin/coord/coordinator` `1db1c58d5` / `8cc6111ed`. Reviewer of Compute `compute-20261219-77-verifier` @ **`84054a395c8197a4ce66140346d2673f018f9cf8`** (report `coord/compute` `854283ae1`, `reports/20261219-77-addendum-8-verifier.md`), against stage amendment 4 item 2 (`origin/coord/coordinator:reports/20261219-c-sgddl-pilot-stage/STAGE_REQUEST.md` §9) and Science `C_SGDDL_PILOT_STAGE_R3_SCIENCE_RULING.md`. Pilot code unchanged at `395783f8d` / main `8c6c59df7`.
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; queue RUNNING. No blocker.
- **Base SHAs / slot.** Review commit `84054a395`; `origin/main` `8c6c59df7`; `origin/coord/coordinator` `8cc6111ed`; `origin/coord/local` `0fafe1800` (my -79 add. 3 report). Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `--check-reuse` passed, switched from `0c551a7c0` to `84054a395`. Zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none).
- **Changed inputs only.** Card -78 addenda 8–10; amendment 4 and r3 ruling; Compute verifier/wrapper/tests and the four kill + normal receipts; pilot code/tests unchanged. No Compute file changed.
- **Next action stated before the work.** Review validated completion, interrupted-unscored, unstarted IDs, empty-root exemption and the four kill receipts; add an adversarial verifier case if a kill case is missing; run affected tests; report verdict with file:line. Done; the `-74` matched full suite was still running in `.scratch/gate-wrapper-base-20261213` (job `bash-bcf09f0743be4f4b`) and was not touched.

## Verdict

**ACCEPT WITH MINORS** — no blocking finding. All four required kill cases are present, independently reproduced from the raw synthetic outputs, and pass; the verifier catches reordered/duplicated epoch files and mismatched checkpoint digests (tests added). Three non-blocking hardening minors listed below.

### Validated completion, interrupted/unstarted, empty-root exemption (file:line)

- **Complete only after validated `root_record.json` + matching `complete.json`:** `r1/c3/sgd_dl_pilot_verify.py:142-189` parses `root_record.json`, checks schema/split/root/parity/prefix/device/elapsed, requires `complete.json`, compares its bytes to `root_record.json` (`:164-180`), and only returns complete when no reason was recorded (`:535-546`).
- **Traces and record agreement:** prefix traces 1–5 exist/parse, epoch and failure flags match, eligible requires clean prefix and `features.z == prefix-5 val` (`:191-215,293-301`); action `action.json` equals the root record entry, index/rate/status/losses/divergence epoch rules checked (`:341-436`); every listed action trace exists, parses, has matching epoch/failed/failure/order/elapsed, and its epoch order fingerprint equals the listed suffix fingerprint (`:436-495`); extra action files are rejected (`:487-495`).
- **Checkpoint + cross-action consistency:** manifest.json parses, `checkpoint.pt` blob SHA-256 equals manifest `sha256`, record `checkpoint.manifest_sha` equals canonical manifest digest, `state_fingerprint` equals manifest `state`, manifest root/prefix/seeds equal expected (`:303-340`); checkpoint sha/state and suffix fingerprints are identical across all three actions (`:345-390,496-501`); `actual_epoch_units == 5 + total action epochs` (`:502-505`); timings and unexpected root entries are checked (`:506-533`).
- **Empty-root exemption:** `_check_empty` (`:217-280`) requires `eligible=false`, `actions={}`, `checkpoint=null`, a valid prefix-failure record at the final prefix epoch with a v1.1 trigger/rate/epoch, matching final trace failure, no earlier failure, no action directories, and consistent prefix timings; otherwise interrupted/unscored. (Minor 2 below.)
- **Interrupted vs unstarted:** any directory failing a check is `status="interrupted"`, `scored=False` (`:535-546`); more than one interrupted root makes `classification_ok=false` (`:637-638`); roots with no directory are `unstarted` (`:619-629`); a non-directory path is interrupted (`:624-630`). `interrupted_scored` is always false in the classification (`:679`).
- **Wrapper:** refuses unless D.3c state is freshly checked with both `d3c_stage_accept=false` and `d3c_plan_row=false`, deployed `git rev-parse HEAD == --commit`, fresh `--out`, even roots and valid timeout bounds (`r1/c3/sgd_dl_pilot_wrapper.py:54-79,169-193`); launches in its own process group (`:219-220`), enforces task timeout SIGTERM/grace/SIGKILL, outer watchdog kill and stop-request-file kill (`:247-283`), and on any signal-induced death writes `STOP_WRAPPER.json` with signal, UTC time, trigger and last root directory (`:300-340`); normal exit and pilot-written `STOP.json` exit paths do not rely on `STOP_WRAPPER` (`:310-345`).

### Four kill receipts + normal, independently reclassified

Published bundle `reports/20261219-77-addendum-8/` on `coord/compute`: `shasum -a 256 -c SHA256SUMS` **all 52 entries OK**. I re-ran `V.classify` from `84054a395` directly on the retained raw outputs (`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/tmp-77-add8-20261219/raw/<case>/out`, `--roots 6`):

| Case | complete | interrupted | unstarted | STOP_WRAPPER / STOP | manifest SHA-256 |
|---|---|---|---|---|---|
| mid-root epoch | `[]` | `[0]` | `[1,2,3,4,5]` | wrapper SIGKILL, no `STOP.json` | `4e1db540e0c8186d…` |
| truncated completion | `[]` | `[0]` (`root_record:json_parse_error`, 2,929/5,863 B) | `[1,2,3,4,5]` | wrapper SIGKILL, no `STOP.json` | `cb470a9acc5aeb53…` |
| between roots | `[0]` eligible | `[]` | `[1,2,3,4,5]` | wrapper SIGKILL, last root `root-0` | `33ec46ca2a5a32fc…` |
| wrapper/watchdog-only | `[]` | `[0]` (`root_record:unreadable`) | `[1,2,3,4,5]` | wrapper SIGKILL via stop-request, no `STOP.json` | `403a59dbf002fac4…` |
| normal (2 planned) | `[0,1]` eligible | `[]` | `[]` | none | `38feaa926c8109ae…` |

All classifications match the published `classification.json`/`kill_cases_summary.json` field for field (`classification_ok=true`, `interrupted_scored=false`), with the published normal run at planned roots 2.

### Adversarial cases added (all pass)

Remote branch `local-20261219-78-addendum-10-verifier-review` @ **`df4663bbeb0799efd907067ed1ee6444b95023a0`** (parent `84054a395`), new `r1/tests/test_sgd_dl_pilot_verify_attack.py`: reordered epoch files (`epoch-6.json` ↔ `epoch-7.json`) → root interrupted with `action_trace_epoch_mismatch`; duplicated extra epoch file (`epoch-12.json`) → interrupted with `action_unexpected_files`; mismatched checkpoint blob digest → interrupted with `checkpoint_blob_sha256_mismatch`. All interrupted roots `scored=false`. Pushed detached without force; advertised SHA verified.

## Minors (non-blocking)

1. **Manifest raw-byte tamper is not rejected.** `sgd_dl_pilot_verify.py:325` compares `checkpoint.manifest_sha` with `_sha(_encode(receipt))` (re-serialized parsed JSON), not `manifest.json` raw bytes. Probe: reformatting `root-0/manifest.json` with whitespace changes its raw SHA-256 (`a3f9df9f…` → `c005936f…`) yet `V.classify` still returns complete `[0,1]`. A kill mid-write gives invalid/missing JSON (already caught), and the writer stores canonical bytes, so this is hardening: compare `_sha(manifest_path.read_bytes())` with `checkpoint.manifest_sha`. Repro log: `reports/20261219-78-addendum-10-verifier-review/manifest-byte-tamper-probe.log`.
2. **Empty-root unexpected files not checked.** `sgd_dl_pilot_verify.py:217-280` rejects action directories in an empty root but not other unexpected files (e.g. leftover `manifest.json`/`checkpoint.pt`). Optional hardening.
3. **D.3c admission state freshness.** `sgd_dl_pilot_wrapper.py:54-79` requires non-empty `checked_utc` but has no age bound or source-ref/digest binding; the amendment-4 procedure requires Compute to regenerate the state immediately before real submission. Keep that as a launch condition (and optionally add a freshness bound).

## Tests and artifacts

- **Command/result:** `PYTHONDONTWRITEBYTECODE=1 TMPDIR=<fresh> /Users/wongdowling/anaconda3/envs/hupdate/bin/python -B -m pytest -q -p no:cacheprovider r1/tests/test_sgd_dl_pilot.py r1/tests/test_sgd_dl_restore.py r1/tests/test_sgd_dl_pilot_verify.py r1/tests/test_sgd_dl_pilot_verify_attack.py` at `84054a395` + Local test commit `df4663bbe` → **30 passed in 14.25 s** (Python 3.12.8, torch 2.11.0, pytest 9.0.3; synthetic CPU only; the 27 Compute tests also pass). Log: `reports/20261219-78-addendum-10-verifier-review/affected-tests.log` (SHA-256 in `SHA256SUMS`); code hashes: `code-SHA256SUMS` (`sgd_dl_pilot_verify.py` `ab99002b…`, `sgd_dl_pilot_wrapper.py` `d9d860fa…`, `test_sgd_dl_pilot_verify.py` `a9deec6b…`, new attack test).
- **No Compute file changed, no CIFAR/GPU/pilot/official-test read, no launch.** Pilot code remains `395783f8d` / main `8c6c59df7`; `-77` restoration receipt not repeated; §4A/-63, §4F, D.3c and all pins/STOPs untouched.

## Delivery, slots, jobs and next

- **Report push:** this report and artifacts are committed from detached report-slot HEAD (`0fafe1800`) and pushed to `HEAD:refs/heads/coord/local` without force.
- **Slots:** `.scratch/gate-wrapper-recovery-20261213` clean/detached at `df4663bbeb0799efd907067ed1ee6444b95023a0`; remaining dependencies: Coordinator/Science uses the adversarial verifier tests; slot is released for the next Local task. Report slot carries this report; Coordinator collection after acceptance. `.scratch/gate-wrapper-base-20261213` remains occupied by the `-74` addendum-4 full suite job `bash-bcf09f0743be4f4b`.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved; Coordinator collection after acceptance.
- **Next:** Coordinator/Science proceeds with the C pilot stage (verifier accepted with minors); Local finishes the `-74` addendum-4 matched suite/report and then refetches the queue. No run authorized by this report.
