# compute/20261206-07 — T1 train/dev release rerun under neg_inf on TASL-2 (Paper B; short; TASL-2 only, does not compete with the Qwen4 GPU work)

**PUBLISHED = `83803af7b8ffd3bf6954673251f4e695ccb39e85`.** **Main is FROZEN at this commit until this run ends** — the coordinator merges nothing
to `main` meanwhile (review M1: any move of main, any change under `r1/c3/**`, `sweep2`, the guarded tests or the Qwen4/Kev modules makes the driver
refuse and consumes the only reviewed attempt). Authority: 4 Dec signed T1 cells + R1-G5-S8-READINGS-AMENDMENT + R1-G5-P11-C15-NEG-INF; driver
`docs/r1/proposals/t1_traindev_neg_inf_production_20261206/` (independent review ACCEPTED WITH MINORS @ 57f763eb).

Steps (review minors as conditions):
1. On TASL-2 as `dowling`, clone published main to a scratch path and run **`run.sh --preflight "$checkout" "$PY" ""` first** (creates no attempt dir,
   reads no seal). If it refuses, diagnose with `bash -x … --preflight` (M4) and run `check.py readers` (M2); report and STOP — do not start `--run`.
   An unused clone left by a failed pin check may be removed.
2. Only after preflight PASS: follow the README handoff exactly with `PUBLISHED` above (fresh `…-20261206-neg-inf-a1` paths, `T1_RELEASE_WORK` exported).
3. Success requires all of: `status.txt` exit 0, a non-empty `summary.json`, an empty `receipt.stderr` (M3 — never infer success from status.txt alone).
4. Publish set (M5): `status.txt`, `readers-before.json`, `readers-after.json` (both reader logs, absolute paths named — M2), `summary.json`, and the
   sha256 of each private file; keep raw `preflight.log`, reader logs, receipt, label blocks and STOP text private. `git add -f` every manifest entry and
   verify the manifest in a fresh clone of the pushed commit. Record the Qwen4/Kev module carve-out (pinned to 03f9b247) as a procedural adaptation (N5).
Deliver on `compute-20261206-07-t1-neg-inf-rerun`; tell the coordinator as soon as the run ends so main can be unfrozen.

## Addendum (6 Dec 16:30; receipt review `review-20261206-07-t1-receipt` @ f04f43a9: ACCEPTED WITH MINORS @ e0d49ad8; merged `26fc5cca`)
Add a sanitized addendum (new file, no rerun): m1 name both reader-log absolute paths (`/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` and `…/c3_t1_labels_20261128_addendum_1/ACCESS_LOG.jsonl`); m2 describe the appended entries (86 and 18) by purpose, lock row and UTC window (label-free, as on 5 Dec); m3 the step-1 inert preflight evidence (output hash, timestamp, clone path); n1/n2 wording. `git add -f` every manifest entry.
