# Stage record · LeadingOnes B · one formal validation scoring (v5, 16 Dec 2026)

Case 20261216-b-leadingones-scoring-v5, Paper B only. Supersedes v4 (request digest 096f1ff7…, REVISE, manifest 4bd4a7fc…, never started). Scorer, forecasts, statistics, criteria and zero retries are unchanged. Nothing has been scored.

## 1. Operation

`manifest.json`, SHA-256 `5a7872322564d7ed6fc482f3c2ace5ab111ba3912640b7b1d7132e0c8eedc857`; its field `operation` is the operation text of this case. The operation ends with the sealed result and a metadata record.

## 2. Your four points

**1. Consumption first, inherited limits, remote, interpreter.**
- The exclusive start record is now the first act, before any `setrlimit` call and before the manifest is opened. Tested: a failing limit call leaves the start consumed.
- A finite inherited hard CPU or file-size limit refuses the start, after the record. Tested with real `ulimit -t` and `ulimit -f`.
- The research remote is a constant in the operator and a field of the manifest. `ls-remote` goes to that address, not to the name `origin`. The clone may have only that remote address, and no `url.*`, `include`, `alias.*`, `http.*` or `core.sshCommand` setting. Git runs with an environment that inherits nothing: no global or system configuration, no replace objects.
- The interpreter must be the named path, with the pinned binary digest and the pinned digest of `pyvenv.cfg`, run with `-I -S -B`: no user or site packages, no PYTHON variables. The scorer runs with the same flags and the same empty environment. It needs the standard library only.

**2. CPU and writes in aggregate.**

| Part | CPU | Enforced by |
|---|---:|---|
| Admission: operator, every git helper, helpers' children | 60 s | one function starts all helpers, ancestry calls included, each in its own session; the sum of own, ended and live processes is read every 0.05 s while a helper runs; at the limit the session is killed |
| Admission + development checks + scorer + its children | 1,400 s | the same sum over the attempt session every 0.5 s; kernel limit per process |
| Sealing process, own work | 180 s | kernel limit |
| Admission and custody process, own work | 60 s | kernel limit |
| Grace | 30 s | |
| **Sum** | **1,670 s of 1,800 s** | constants in the operator, equal to the manifest |

All parts share one core, so between two readings the sum can grow by at most the elapsed time; the grace and the 130 s left over cover it. Tested: a git helper with three busy children is stopped at the limit and no child is left.

Writes: each of the scorer's four files can be opened for writing once, only as a new file. A second opening is refused and ends the attempt. In addition the bytes of all write calls of the attempt session are summed from the kernel's counters, rewriting included, and 256 MiB stop the attempt. Retained size: five scorer files of at most 120 MiB and twelve side files of at most 8 MiB, 696 MiB of 1,024 MiB. The custody note records the cumulative sum. Tested: second opening refused with the first content kept; 400 MiB rewritten into a 1 MiB file is stopped. The cumulative sum is read every 0.5 s, so a fast writer can pass 256 MiB by what it writes in half a second before it is stopped.

**3. Custody note.** `--verify` requires exactly thirteen fields with fixed types, among them CPU before the note and its bound, retained and cumulative bytes, free space and the full allowance. It checks the order of the CPU values, the limits, and the retained bytes against the directory. The start record must have exactly its five fields, `consumed` true, this manifest, and the same receipt and PLAN commits as the note; the receipt commit must equal the one in the sealed decision, and the PLAN commit and manifest the ones in the terminal record. Tested with 28 notes and start records that are valid JSON but incomplete or inconsistent; all refused, and the restored originals pass.

**4. Reading rules.** Field `reads`, the operation text and the STOP rules now name two kinds and nothing else: one parsed inspection of `scoring-result.json` after exit code 0, for `internal_inspections`; and hash-only reads of all sealed files, `scorer.log` included, in sealing, custody and `--verify`, for DONE and FAILED attempts. The sentence that forbade reading `scorer.log` at all is gone.

## 3. Command

Fresh clone, detached at `910f19f98abf7804943dbc82645086e3f1794ef3`, clean, both branches fetched. Manifest and operator outside the clone. Thread variables 1, `CUDA_VISIBLE_DEVICES` empty.

    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -I -S -B <dir>/operator_score.py.txt <dir>/manifest.json 5a7872322564d7ed6fc482f3c2ace5ab111ba3912640b7b1d7132e0c8eedc857 <receipt commit> <PLAN commit>

Once with `PAPERB_ADMISSION_ONLY=1` (writes nothing), then the start. Before both, the Coordinator checks owner status, pause, remaining attempt and quota again. No wall-clock limit.

Expected use: 332 CPU seconds and 230 MiB memory at a larger development size on this host; output about 50 MB.

## 4. Operator tests

`operator_test.py.txt` runs the real scorer end to end at lengths 10 and 20 with random forecasts: 112 of 112 on the Mac, 118 of 118 on deepthought2 with the pinned interpreter (`TEST_RECEIPT.txt`). In the tests a local repository stands in for the remote address; that one constant is replaced.

## 5. What is computed (frozen, unchanged)

Primary at the exact mean price on strict straddles, scores equal within a configuration, four configurations equal: context minus informed squared error, and informed minus context net payoff. 32 refit values, 10,000 paired resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. The joint claim needs both lower endpoints above 0. Both components are kept separately; an empty configuration makes the test unavailable. The interval measures training variation over 32 refits; joint power is unknown; replay is a path check only.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.
