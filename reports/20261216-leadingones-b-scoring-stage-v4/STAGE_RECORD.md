# Stage record · LeadingOnes B · one formal validation scoring (v4, 16 Dec 2026)

Case 20261216-b-leadingones-scoring-v4, Paper B only. Supersedes v3 (request digest 262cf4f3…, REVISE, manifest c3d5b7f7…, never started). Scorer, forecasts, statistics, criteria and zero retries are unchanged. Nothing has been scored.

## 1. Operation

`manifest.json`, SHA-256 `4bd4a7fcb8ff0b6208137500f78309e0b0c33c7b61ad953951b4702bf8a9bdb3`; its field `operation` is the operation text of this case. The operation ends with the sealed result and a metadata record.

## 2. Your four points

**1. Receipt and ledger.**
- The decision is no longer a file handed to the operator. It reads your supervisor's own files (`card.json`, `verdict.json`, `sha256`) and the output of the supervisor's `check` command from a commit on the published branch coord/coordinator, which only the Coordinator writes. Branch tips are compared with the remote. Receipt digest and request digest are recomputed; the checked ruling must equal the verdict. The PLAN row carries the receipt digest and that commit. The operator builds the decision and clearance records itself; their digests must equal those in the PLAN row.
- The first act of a formal start is an exclusive, synced start record in a fixed directory, before the manifest is opened. That record is the ledger. A parse error, a missing manifest, a refusal, a failure before the private directory exists, or an interruption all leave it behind, and a second start stops at it. Tested for each.

**2. Limits from the formal start.** The core is bound and the kernel limits are set directly after the start record, before any git call.

| Part | CPU | Enforced by |
|---|---:|---|
| Admission with git, development checks, scorer and its children | 1,400 s | admission 60 s, checked after each git call; then the sum every 0.2 s; kernel limit per process |
| Sealing process, own work | 180 s | kernel limit |
| Admission and custody process, own work, custody note included | 60 s | kernel limit |
| Grace | 30 s | |
| **Sum** | **1,670 s of 1,800 s** | constants in the operator, equal to the manifest |

Bytes: the unchanged scorer runs under a Python audit hook that is installed before it is loaded and cannot be removed. It can open for writing only its four files, create only its directory, and start only `git rev-parse` and `git merge-base`, which write nothing. So five scorer files of at most 180 MiB and twelve side files of at most 8 MiB are the whole set: 996 MiB of 1,024 MiB, as per-file kernel limits. The file watch stays as a second line. The custody note counts itself in the bytes; for CPU it states the use before the note and the bound after it.

**3. Interruption.** The attempt process opens its own session before anything else, and the scorer and all its children stay in it. The custody process stops every process of that session after the attempt process has ended, without needing a reported process id. Tested by SIGKILL of the attempt process directly after the spawn, with and without a delay: quarantine, no process left. The custody note is written to a side name, synced, set read-only and renamed, so it is complete or absent. `--verify` accepts only a complete note that agrees with the start record and the sealed directory. Tested: killed while writing the note, side name only, truncated note.

**4. Wording and forecast test.** Operation, clearance and STOP rules now permit the automated inspections in `internal_inspections` and nothing else; equality of squared errors is named. The operator holds the same list and refuses if the two differ. The forecast-digest test now marks each price with its tag, so duplicate prices stay apart (2 of 60 test cells have them), and separates the parts: learned 40,320 comparisons, exactly one for each of 5,760 forecasts at each of 7 tags; replay 1,075,200. Every digest equals the published string's.

## 3. Command

Fresh clone, detached at `910f19f98abf7804943dbc82645086e3f1794ef3`, clean, both branches fetched. Manifest and operator outside the clone. Thread variables 1, `CUDA_VISIBLE_DEVICES` empty, `PYTHONDONTWRITEBYTECODE=1`.

    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_score.py.txt <dir>/manifest.json 4bd4a7fcb8ff0b6208137500f78309e0b0c33c7b61ad953951b4702bf8a9bdb3 <receipt commit> <PLAN commit>

Once with `PAPERB_ADMISSION_ONLY=1` (writes nothing), then the start. Before both, the Coordinator checks owner status, pause, remaining attempt and quota again. No wall-clock limit.

Expected use: 332 CPU seconds and 230 MiB memory at a larger development size on this host; output about 50 MB.

## 4. Operator tests

`operator_test.py.txt` runs the real scorer end to end at lengths 10 and 20 with random forecasts: 74 of 74 on the Mac, 77 of 77 on deepthought2 with the pinned interpreter (`TEST_RECEIPT.txt`).

## 5. What is computed (frozen, unchanged)

Primary at the exact mean price on strict straddles, scores equal within a configuration, four configurations equal: context minus informed squared error, and informed minus context net payoff. 32 refit values, 10,000 paired resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. The joint claim needs both lower endpoints above 0. Both components are kept separately; an empty configuration makes the test unavailable. The interval measures training variation over 32 refits; joint power is unknown; replay is a path check only.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.
