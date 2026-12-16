# Stage record · LeadingOnes B · one formal validation scoring (v6, 16 Dec 2026)

Case 20261216-b-leadingones-scoring-v6, Paper B only. Supersedes v5 (request digest 9dc576be…, REVISE, manifest 5a787232…, never started). Scorer, forecasts, statistics, criteria and zero retries are unchanged. Nothing has been scored.

## 1. Operation

`manifest.json`, SHA-256 `5fc15fedf2c4e2ab6d33368fde7e245895aa2c35d50f27d7d61ca652f8e47e2d`; its field `operation` is the operation text of this case. The operation ends with the sealed result and a metadata record.

## 2. Your three points

**1a. Writes: bounded by the kernel, no polling.** A rewrite is no longer possible, so bytes ever written equal the length of the files, and the kernel's file size limit bounds both.
- The scorer's four files are opened once, as new files, with `O_APPEND`. On Linux every write to such a file goes to its end, also after a seek and with `pwrite`. The guard supplies this for the scorer's only way of opening a file for writing (`Path.open("xb")`) and its audit hook refuses any other: truncating, changing the flags with `fcntl`, mapping the file, or opening it again by another path. `scorer.log` is append-only too.
- Admission helpers and the scorer's git calls run with a file size limit of 0. They can write no file; their output comes through a pipe, at most 8 MiB.
- The operator writes each of its own files once, at most 8 MiB each.
- Sum: five files of 120 MiB and twelve of 8 MiB, 696 MiB of 1,024 MiB, from the start record through the custody note.
- The custody note also records the kernel's write counter. It must lie between the bytes on disk and those bytes plus 8 MiB of text to pipes.

**New, found by our own tests: memory dumps.** This host hands the whole memory of a crashed process to the system's dump service. That would have been a write outside the allowance and a copy of scores outside the sealed directory. `RLIMIT_CORE` is now 1 for the operator and everything it starts; the kernel documents 1 as the value that also stops a dump into a pipe. Admission checks it. The first v6 test run exposed this through the write counter after a CPU limit; the dumps made then hold random test forecasts at lengths 10 and 20 only.

**1b. CPU: nothing is lost when a process dies.**
- The operator and the attempt process are child subreapers. An orphan of any depth comes to them, is killed, reaped and so charged. An ended but unreaped process is counted too.
- After the scorer or a helper has ended, all descendants are reaped first; then the final sum is compared with the limit again. A limit passed after the last reading ends the attempt as FAILED.
- A process that cannot be read although it exists is a STOP. Missing subreaper or counters refuse the start.

| Part | CPU | Enforced by |
|---|---:|---|
| Admission: operator, all helpers and their descendants | 60 s | sum at least every 0.05 s, final sum after reaping |
| Admission + development checks + scorer + descendants | 1,400 s | sum every 0.5 s, final sum after reaping; kernel limit per process |
| Sealing process, own work | 180 s | kernel limit |
| Admission and custody process, own work | 60 s | kernel limit |
| Grace | 30 s | |
| **Sum** | **1,670 s of 1,800 s** | all on one core, so between two readings the sum grows by at most the elapsed time |

**1c. Tests against independent measures.**

| Planted case | Independent measure | Result |
|---|---|---|
| 4,000 MiB rewritten at full speed on one open file, limit set to 32 MiB | file length, sum of bytes on disk | kernel stops at exactly 32 MiB; counter 33,972,987, all files on disk 33,606,949 |
| Scorer aborts | write counter, the host's dump service | FAILED; no memory dump |
| Endless output to the log | file length | stops at its limit |
| Truncate, `ftruncate`, `fcntl`, reopening through /proc | message in the sealed log | refused, FAILED |
| Scorer ends while a child that used 4 s (its own clock) is alive | the child's clock | 4.00 s arrive by reaping |
| Scorer killed, child ended and unreaped after 4 s | the child's clock | 4.00 s arrive by reaping |
| Helper in admission ends before its child that used 4 s | the child's clock | 4.10 s |
| Limit passed between the last reading and the end | children's clocks | FAILED, full amount in the record |
| Counters unreadable at the start, and during the scoring | | refused; FAILED |

**2. Verification.** One function holds the resource rules; the writer applies it before it writes the note, `--verify` applies it again. The CPU bound must follow from its parts, the retained bytes must equal the directory, the write counter must lie in the range above, the terminal record's bytes must equal its files. The digest of the custody note is now an argument of `--verify`. The operator prints it before the note is complete; the Coordinator commits it to git together with the terminal digest. If that digest is lost, the attempt counts as quarantined. Tested: same-length changes of the counter (your example), both CPU values, the custody CPU and the free space: all refused by the kept digest, and the impossible ones also when the changed note is given its own digest.

**3. FAILED attempts.** The note now carries the attempt's identity (manifest, case, operator, PLAN commit, request, receipt, decision and clearance digests), so verification needs no side file that an early failure may not have written. If the decision record exists, it must agree. The tests run `--verify` on every FAILED record, the failure before intent creation included; all pass. `clearance.custody` names the two permitted kinds of reading, as `reads` does.

## 3. Command

Fresh clone, detached at `910f19f98abf7804943dbc82645086e3f1794ef3`, clean, both branches fetched. Manifest and operator outside the clone. Thread variables 1, `CUDA_VISIBLE_DEVICES` empty.

    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -I -S -B <dir>/operator_score.py.txt <dir>/manifest.json 5fc15fedf2c4e2ab6d33368fde7e245895aa2c35d50f27d7d61ca652f8e47e2d <receipt commit> <PLAN commit>

Once with `PAPERB_ADMISSION_ONLY=1` (writes nothing), then the start. Before both, the Coordinator checks owner status, pause, remaining attempt and quota again. No wall-clock limit.

Expected use: 332 CPU seconds and 230 MiB memory at a larger development size on this host; output about 50 MB.

## 4. Operator tests

`operator_test.py.txt` runs the real scorer end to end at lengths 10 and 20 with random forecasts: 215 of 215 on deepthought2 with the pinned interpreter (`TEST_RECEIPT.txt`). The operator now needs Linux, so there is no Mac run. In the tests a local repository stands in for the remote address. In the CPU cases the audit hook is switched off, because it would already refuse the planted processes.

## 5. What is computed (frozen, unchanged)

Primary at the exact mean price on strict straddles, scores equal within a configuration, four configurations equal: context minus informed squared error, and informed minus context net payoff. 32 refit values, 10,000 paired resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. The joint claim needs both lower endpoints above 0. Both components are kept separately; an empty configuration makes the test unavailable. The interval measures training variation over 32 refits; joint power is unknown; replay is a path check only.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.
